#!/usr/bin/env python3
"""Turn run directories into the dataset the website reads (stdlib only).

    publish.py DIR RUN_DIR [RUN_DIR ...]
        Write DIR/<scenario>/<profile>.json for every run, plus DIR/index.json.

The site never parses k6 output itself: it reads this one JSON file per
(scenario, profile) cell, so what the page shows is exactly what the harness
measured, and the raw run directories stay the source of truth.

A run is included only if it is publishable under METHODOLOGY.md: every
repetition has a summary, meta.json and a recorded git commit, the run is
complete (report.md + figures.json), it was not built locally (a version line
containing "local build" or "built from this checkout" is refused even when
Docker recorded a digest), and every repetition ran the same image digest and
version line. Anything else is skipped with a reason, never silently averaged
in.
"""

import csv
import json
import os
import shutil
import re
import statistics
import subprocess
import sys

import report

# Metrics the site compares across every scenario.
METRICS = [
    ("achieved_rps", "Achieved rate", "req/s", "higher"),
    ("p50_ms", "p50 latency", "ms", "lower"),
    ("p95_ms", "p95 latency", "ms", "lower"),
    ("p99_ms", "p99 latency", "ms", "lower"),
    ("error_rate", "Error rate", "%", "lower"),
    ("gw_cpu_avg_pct", "Gateway CPU", "%", "lower"),
    ("gw_mem_max_mib", "Gateway memory", "MiB", "lower"),
    ("stack_cpu_avg_pct", "Stack CPU", "%", "lower"),
    ("stack_mem_max_mib", "Stack memory", "MiB", "lower"),
    ("rps_per_stack_cpu_pct", "CPU efficiency", "req/s/%", "higher"),
    ("dropped_iterations", "Dropped iterations", "", "lower"),
]

# Optional scenario-specific or operational footprint metrics carried in
# `rec["extended"]` whenever a run measured them.
EXTENDED_KEYS = [
    "net_p50_ms",
    "net_p99_ms",
    "stream_ttft_p50_ms",
    "stream_ttft_p99_ms",
    "stream_tpot_p50_ms",
    "stream_tpot_p99_ms",
    "stream_clumped_responses",
    "best_step_target",
    "cold_start_ms",
    "gw_idle_mem_mib",
    "stack_idle_mem_mib",
    "gw_image_mib",
    "stack_image_mib",
    "accounting_loss_rate",
    "quota_overshoot_pct",
    "upstream_amplification",
    "budget_429",
    "ratelimit_429",
    "budget_eur",
    "budget_spend_eur",
    "budget_overspend_eur",
    "budget_overspend_pct",
    "sink_queue_depth",
    "sink_dropped_delta",
    "sink_stranded_spend",
]

DEFAULT_TIER = {
    "agentgateway": "relay",
    "einfachllm": "governance",
    "litellm": "governance",
    "new-api": "governance",
    "bifrost": "relay",
    "kong": "relay",
    "portkey": "relay",
    "gomodel": "governance",
}

DATASET_NOTE = (
    "Performance figures for the measured build of each target. A metric the "
    "build does not expose is recorded as 'not available', never as zero."
)


def load_json(path, default=None):
    try:
        with open(path) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


def rep_dirs(run_dir):
    out = []
    for name in sorted(os.listdir(run_dir)):
        path = os.path.join(run_dir, name)
        if name.startswith("r") and name[1:].isdigit() and os.path.isdir(path):
            out.append(path)
    return out


def is_baseline_run(meta):
    return (meta.get("target") == "baseline"
            or (meta.get("scenario") or "").startswith("00-"))


def why_not_publishable(run_dir):
    """The reason a run cannot be published, or None if it can."""
    reps = rep_dirs(run_dir)
    if not reps:
        return "no repetitions"
    if not (os.path.exists(os.path.join(run_dir, "figures.json"))
            and os.path.exists(os.path.join(run_dir, "report.md"))):
        return "run has no report.md/figures.json (interrupted or still running)"
    metas = []
    for rep in reps:
        for name in ("summary.json", "meta.json"):
            if not os.path.exists(os.path.join(rep, name)):
                return "%s has no %s (interrupted repetition)" % (os.path.basename(rep), name)
        meta = load_json(os.path.join(rep, "meta.json"), {}) or {}
        metas.append(meta)
        git = meta.get("git") or {}
        if not git.get("commit"):
            return ("%s records no git commit: the result cannot be traced to a "
                    "harness revision" % os.path.basename(rep))
        if not is_baseline_run(meta) and target_provenance(meta)["built_from_source"]:
            return ("%s measured a build from source or a local build, not a "
                    "published image pinned by digest (METHODOLOGY.md rule 1)"
                    % os.path.basename(rep))
    # A run is one measurement of one artifact: every repetition must have run
    # the same image digest and the same version line, or the median mixes
    # builds. `is_baseline_run` stands before any target, so it has no pin.
    if metas and not is_baseline_run(metas[0]):
        before = target_provenance(metas[0])
        for rep, meta in zip(reps[1:], metas[1:]):
            prov = target_provenance(meta)
            if prov["digest"] != before["digest"]:
                return ("%s ran a different image digest than r1 (%s vs %s): a "
                        "repetition set must describe one artifact"
                        % (os.path.basename(rep), prov["digest"] or "none",
                           before["digest"] or "none"))
            if prov["version"] != before["version"]:
                return ("%s recorded a different target_version than r1 (%r vs %r)"
                        % (os.path.basename(rep), prov["version"], before["version"]))
    return None


def gateway_container(meta):
    for c in meta.get("containers") or []:
        if c.get("service") == "gateway":
            return c
    return {}


# A version line that says the image was built on this machine means the
# measurement does not describe the pinned release, even when Docker tagged the
# local build with a content digest (`@sha256:...` is always present for both
# pulled and locally built images, so a digest alone proves nothing).
LOCAL_BUILD_MARKERS = ("built from this checkout", "local build")


def pinned_image(meta):
    """The gateway image pinned in the harness commit that ran.

    A gateway that crashed under load is no longer listed when the harness
    records the containers. The crash is a result, so read the pin from git
    instead, and only trust it if it matches the digest in the version line.
    """
    git = meta.get("git") or {}
    if git.get("dirty") or not git.get("commit"):
        return ""
    show = subprocess.run(
        ["git", "show", "%s:targets/%s/compose.yaml" % (git["commit"], meta.get("target"))],
        cwd=os.path.dirname(os.path.abspath(__file__)), capture_output=True, text=True)
    m = re.search(r"^\s+image:\s*(\S+@sha256:([0-9a-f]{64}))", show.stdout, re.M)
    short = re.search(r"@sha256:([0-9a-f]{8})", meta.get("target_version") or "")
    return m.group(1) if m and short and m.group(2).startswith(short.group(1)) else ""


def target_provenance(meta):
    """What the target actually was: image, digest, version line."""
    gw = gateway_container(meta)
    image = gw.get("image") or pinned_image(meta)
    digest = ""
    if "@sha256:" in image:
        digest = "sha256:" + image.split("@sha256:", 1)[1]
    version = meta.get("target_version") or ""
    local_build = any(marker in version for marker in LOCAL_BUILD_MARKERS)
    return {
        "image": image,
        "digest": digest,
        "pinned": bool(digest),
        "version": version,
        "local_build": local_build,
        "built_from_source": local_build or not digest,
    }


def _with_derived(fig):
    out = dict(fig or {})
    if out.get("rps_per_stack_cpu_pct") is None:
        rps = out.get("achieved_rps")
        scpu = out.get("stack_cpu_avg_pct")
        if isinstance(rps, (int, float)) and isinstance(scpu, (int, float)) and scpu > 0:
            out["rps_per_stack_cpu_pct"] = rps / scpu
    return out


def resolve_tier(base_target, meta):
    raw = meta.get("tier")
    if raw and raw not in ("unknown", "default"):
        return raw
    return DEFAULT_TIER.get(base_target, "relay")


def is_stepped(rep_dir):
    """True when the repetition ran a step plan (a ramp), per its k6 summary."""
    summary = load_json(os.path.join(rep_dir, "summary.json"), {}) or {}
    return (summary.get("loadtest_plan") or {}).get("kind") == "stepped"


# CPU and RAM are compared at one load, not averaged over a ramp: ramps stop at
# different levels, so a ramp average would compare different loads. 1,000 req/s
# is the highest tested level that every gateway except litellm passes.
RESOURCE_SCENARIO = "03-ramp-to-break.js"
RESOURCE_LEVEL = 1000


def resources_at_level(reps):
    """Per repetition: mean CPU % and peak MiB while RESOURCE_LEVEL was held."""
    out = {"level": RESOURCE_LEVEL, "gateway_cpu_pct": [], "gateway_mem_mib": [],
           "postgres_cpu_pct": []}
    for rep in reps:
        plan = (load_json(os.path.join(rep, "summary.json"), {}) or {}).get("loadtest_plan") or {}
        steps = plan.get("steps") or []
        idx = next((i for i, s in enumerate(steps) if s.get("target") == RESOURCE_LEVEL), None)
        path = os.path.join(rep, "stats.csv")
        if idx is None or not os.path.exists(path):
            return None
        period = plan["main_seconds"] / len(steps)
        # The hold window, minus a second for the sampler to catch up.
        lo = plan["started_epoch_ms"] / 1000 + (idx + 1) * period - steps[idx]["hold_seconds"] + 1
        hi = plan["started_epoch_ms"] / 1000 + (idx + 1) * period
        cpu, mem = {}, {}
        with open(path) as fh:
            for row in csv.DictReader(fh):
                if lo <= float(row["ts"]) < hi:
                    cpu.setdefault(row["service"], []).append(float(row["cpu_pct"]))
                    mem.setdefault(row["service"], []).append(float(row["mem_mib"] or 0))
        if not cpu.get("gateway"):
            return None
        out["gateway_cpu_pct"].append(round(statistics.mean(cpu["gateway"]), 1))
        out["gateway_mem_mib"].append(round(max(mem["gateway"]), 1))
        if cpu.get("postgres"):
            out["postgres_cpu_pct"].append(round(statistics.mean(cpu["postgres"]), 1))
    return out


def slo_outcome(reps, metas):
    """Whether every repetition met the SLO, or None for a stepped ramp.

    A ramp's k6 thresholds only collect metrics and always pass, so they say
    nothing about the SLO. Its result is `best_step_target`.
    """
    if any(is_stepped(r) for r in reps):
        return None
    return all(bool(m.get("thresholds_passed")) for m in metas)


def run_record(run_dir):
    reps = rep_dirs(run_dir)
    metas = [load_json(os.path.join(r, "meta.json"), {}) or {} for r in reps]
    figures = load_json(os.path.join(run_dir, "figures.json"), {}) or {}
    first = metas[0]
    host = first.get("host") or {}
    git = first.get("git") or {}
    profile_values = first.get("profile_values") or {}
    gw = gateway_container(first)

    # The offered load is a request rate for the constant/stepped rate
    # scenarios and a stream count for the closed-loop concurrency scenario.
    # The site must not read "achieved req/s" against a VU target, so the unit
    # travels with the record.
    plan = (load_json(os.path.join(reps[0], "summary.json"), {}) or {}).get("loadtest_plan") or {}
    steps = plan.get("steps") or []
    load_unit = plan.get("unit") or "req/s"
    load_target = plan.get("target") if plan.get("kind") == "constant" else None
    if load_unit == "VUs" and steps:
        load_target = (steps[-1] or {}).get("target")

    enriched_reps = [_with_derived(fig) for fig in (figures.get("repetitions") or [])]
    enriched_med = _with_derived(figures.get("median") or {})
    # Recompute median for backfilled derived keys (such as rps_per_stack_cpu_pct
    # on multi-rep runs recorded before report.py wrote it directly).
    for k, _, _, _ in METRICS:
        if enriched_med.get(k) is None and enriched_reps:
            vals = [r.get(k) for r in enriched_reps if isinstance(r.get(k), (int, float))]
            if vals:
                enriched_med[k] = statistics.median(vals)

    rep_values = [{k: fig.get(k) for k, _, _, _ in METRICS} for fig in enriched_reps]
    median = {k: enriched_med.get(k) for k, _, _, _ in METRICS}
    extended = {k: enriched_med[k] for k in EXTENDED_KEYS if enriched_med.get(k) is not None}

    spread = {}
    for key, _, _, _ in METRICS:
        vals = [v.get(key) for v in rep_values if isinstance(v.get(key), (int, float))]
        if len(vals) > 1:
            spread[key] = {"min": min(vals), "max": max(vals), "n": len(vals)}

    started = first.get("started_utc") or ""
    finished = metas[-1].get("finished_utc") or first.get("finished_utc") or ""
    slo_passed = slo_outcome(reps, metas)
    exit_codes = [m.get("k6_exit_code") for m in metas]
    k6_exit_code = next((c for c in exit_codes if c not in (0, None)), 0)
    scenario_name = first.get("scenario") or ""
    base_target = first.get("target") or ""
    tier = resolve_tier(base_target, first)
    display_target = base_target
    if base_target in DEFAULT_TIER and tier != DEFAULT_TIER[base_target]:
        display_target = f"{base_target} ({tier})"

    mode = ingress_mode(base_target, scenario_name)
    rec = {
        "run": os.path.basename(run_dir),
        "scenario": scenario_name,
        "profile": first.get("profile") or "",
        "target": display_target,
        "base_target": base_target,
        "tier": tier,
        "target_provenance": target_provenance(first),
        "repetitions": len(reps),
        "started_utc": started,
        "finished_utc": finished,
        "slo_passed": slo_passed,
        "k6_exit_code": k6_exit_code,
        "k6_exit_codes": exit_codes,
        "harness": {"commit": git.get("commit") or "", "branch": git.get("branch") or "",
                    "dirty": any(bool((m.get("git") or {}).get("dirty")) for m in metas)},
        "host": {
            "hostname": host.get("hostname") or "",
            "cpu_model": host.get("cpu_model") or "",
            "logical_cpus": host.get("logical_cpus"),
            "mem_total_mib": host.get("mem_total_mib"),
            "kernel": host.get("kernel") or "",
            "docker": host.get("docker") or "",
        },
        "limits": {
            "replicas": first.get("replicas") or 1,
            "gateway_cpus": (gw.get("nano_cpus") or 0) / 1e9,
            "gateway_mem_mib": (gw.get("memory") or 0) // (1024 ** 2),
            "gateway_cpuset": gw.get("cpuset") or "",
        },
        "profile_values": profile_values,
        # Where this cell was measured. A cell that does not sit on the same
        # host/profile as the rest of its scenario is flagged so the page can
        # say so instead of implying a like-for-like comparison.
        "measured_on": {
            "profile": first.get("profile") or "",
            "hostname": host.get("hostname") or "",
            "cpu_model": host.get("cpu_model") or "",
        },
        "params": first.get("params") or {},
        "load_unit": load_unit,
        "load_target": load_target,
        "median": median,
        "spread": spread,
        "per_repetition": rep_values,
        "overhead_source": overhead_source(base_target),
        "methodology_note": methodology_note(metas),
    }
    if not is_baseline_run(first) and any(not gateway_container(m) for m in metas):
        rec["gateway_crashed"] = True
        rec["methodology_note"].append("The gateway container exited during the run.")
        image = rec["target_provenance"]["image"]
        assert image, "crashed gateway without a verified pin"
    if extended:
        rec["extended"] = extended
    if plan.get("kind") == "stepped" and steps:
        # Per repetition, never averaged: the mean of 2,000 and 3,000 streams is
        # a level nobody tested. A null best means the first level already failed.
        rec["ramp"] = {
            "levels": [s.get("target") for s in steps],
            "best": [r.get("best_step_target") for r in enriched_reps],
            "p99_ms": [answered_p99(enriched_reps, i) for i in range(len(steps))],
            "error_rate": [step_error_rates(reps, i) for i in range(len(steps))],
        }
        if base_target == "baseline":
            # Kept per repetition: where these disagree, the rig itself is not
            # steady and the site must not call a difference "added latency".
            rec["ramp"]["p99_ms_reps"] = [[r.get("step%d_p99_ms" % i) for r in enriched_reps]
                                          for i in range(len(steps))]
    if scenario_name == RESOURCE_SCENARIO:
        resources = resources_at_level(reps)
        if resources:
            rec["resources"] = resources
    if mode is not None:
        rec["ingress_mode"] = mode
    # Governance only: share of answers the upstream completed that have no usage
    # row, over the whole run (levels above the limit included), per repetition.
    if tier == "governance" and not is_baseline_run(first):
        lost = [report.usage_audit(d, report.fake_delta(d), scan_log=False).get("row_loss_rate") for d in reps]
        if all(v is not None for v in lost):
            rec["lost_records"] = lost
    return rec


# Scenarios that only ever ran on one gateway and are deliberately not
# published: a single-column comparison is not a comparison, and putting them
# next to the cross-target cells invites a ranking that means nothing. They are
# still measured and stay under results/; this only keeps them off the site.
# Remove an id here once it has runs on more than one gateway.
SINGLE_TARGET_SCENARIOS = {
    "14-budget-limits.js",
    "15-team-budget.js",
    "16-sink-capacity.js",
}

# The published set (METHODOLOGY.md). Every other scenario stays runnable and its
# runs stay under results/, but it is not part of the comparison.
PUBLISHED_SCENARIOS = {
    "00-baseline-fake.js",
    "03-ramp-to-break.js",
    "04-agentic-payloads.js",
    "12-failover-chaos.js",
    "13-chat-stream-concurrency.js",
    "17-messages-stream-concurrency.js",
}

# A cell whose step plan ends below every gateway's limit is not a ramp
# measurement: best_step_target is just the last configured step. Exclude these
# by (scenario, profile) until re-run with a plan that reaches a real knee.
NON_RAMP_CELLS = {
    # 03 on large used the default 100..1,000 req/s, so the fast gateways all
    # "meet the SLO" at 1,000 simply because that was the last step. The
    # capacity cell uses 500..7,500 and is the published ramp instead.
    ("03-ramp-to-break.js", "large"),
}


# How a target accepts an Anthropic Messages request at the edge it exposes.
# litellm is "rust" because with LITELLM_RUST_FIRST (v1.112.0) the messages
# route is served natively by the Rust gateway for a Claude deployment; the
# header `x-litellm-gateway` in a run's raw data confirms which server answered.
MESSAGES_MODE = {
    "agentgateway": "translated",
    "einfachllm": "translated",
    "gomodel": "translated",
    "litellm": "rust",
    "new-api": "translated",
    "bifrost": "passthrough",
    "kong": "passthrough",
    "portkey": "passthrough",
}


def answered_p99(reps, step):
    """Mean p99 of one level over the repetitions that got answers there.

    k6 reports 0 when no request succeeded; averaging that in would make a
    crashed gateway look fast. None when no repetition got an answer.
    """
    values = [v for v in (r.get("step%d_p99_ms" % step) for r in reps) if v]
    return sum(values) / len(values) if values else None


def step_error_rates(rep_dirs_, step):
    """Failed share of requests at one level, per repetition; None if none were sent."""
    out = []
    for rep in rep_dirs_:
        metrics = (load_json(os.path.join(rep, "summary.json"), {}) or {}).get("metrics") or {}
        v = (metrics.get("http_req_failed{step:%d,stage:hold}" % step) or {}).get("values") or {}
        sent = (v.get("passes") or 0) + (v.get("fails") or 0)
        out.append(v["rate"] if sent else None)
    return out


def ingress_mode(target, scenario):
    if "messages" not in (scenario or ""):
        return None
    return MESSAGES_MODE.get(target)


def overhead_source(target):
    if target == "litellm":
        return "x-litellm-overhead-duration-ms (all processing outside the provider call)"
    if target == "kong":
        return "not available (Kong OSS exposes no timing header)"
    if target == "new-api":
        return "not available (New API exposes no timing header)"
    if target == "portkey":
        return "not available (Portkey OSS exposes no timing header)"
    if target == "bifrost":
        return "not available (Bifrost OSS exposes no timing header)"
    if target == "gomodel":
        return "not available (GoModel exposes Prometheus metrics, no timing header)"
    return "Server-Timing: gateway (arrival until the upstream request is sent)"


def methodology_note(metas):
    notes = []
    if any(not is_baseline_run(m) and target_provenance(m)["built_from_source"] for m in metas):
        notes.append(
            "This run measured a build from source, not a published image pinned "
            "by digest. Keep it as a reference, but it is not comparable across "
            "targets under METHODOLOGY.md."
        )
    if any((m.get("git") or {}).get("dirty") for m in metas):
        notes.append("The harness tree was dirty; the recorded commit does not "
                     "describe the exact code that ran.")
    if any(m.get("k6_exit_code") == 99 for m in metas):
        notes.append("k6 thresholds were crossed (exit 99): an SLO miss, which is "
                     "a result, not a failed run.")
    return notes


# --- raw artifact publishing ------------------------------------------------

RAW_KEEP = ["report.md", "figures.json"]
RAW_KEEP_REP = [
    "summary.json", "meta.json", "stats.csv", "idle_stats.jsonl",
    "fake-stats-before.json", "fake-stats-after.json",
    "usage-before.json", "usage-after.json",
    "k6.log", "gateway.log",
]
LOG_TAIL_LINES = 400


def copy_raw(run_dir, raw_root):
    """Copy the curated raw artifacts of one run under raw_root/<run>."""
    dest = os.path.join(raw_root, os.path.basename(run_dir))
    # Publishing the already-published tree back into itself (re-running with
    # site/public/raw/... as an input, which is how a raw-only scenario is
    # kept) makes dest the source. Deleting it first would destroy the only
    # copy, so skip the copy entirely in that case.
    if os.path.isdir(dest) and os.path.realpath(dest) == os.path.realpath(run_dir):
        return dest
    if os.path.isdir(dest):
        shutil.rmtree(dest)
    os.makedirs(dest, exist_ok=True)
    notes = []
    for name in RAW_KEEP:
        src = os.path.join(run_dir, name)
        if os.path.exists(src):
            shutil.copyfile(src, os.path.join(dest, name))
    for rep in rep_dirs(run_dir):
        rdest = os.path.join(dest, os.path.basename(rep))
        os.makedirs(rdest, exist_ok=True)
        for name in RAW_KEEP_REP:
            src = os.path.join(rep, name)
            if not os.path.exists(src):
                continue
            if name.endswith(".log"):
                with open(src, errors="replace") as fh:
                    lines = fh.readlines()
                if len(lines) > LOG_TAIL_LINES:
                    notes.append("%s/%s truncated to its last %d lines (of %d)"
                                 % (os.path.basename(rep), name, LOG_TAIL_LINES, len(lines)))
                    lines = lines[-LOG_TAIL_LINES:]
                with open(os.path.join(rdest, name), "w") as fh:
                    fh.writelines(lines)
            else:
                shutil.copyfile(src, os.path.join(rdest, name))
    if notes:
        with open(os.path.join(dest, "TRUNCATED.txt"), "w") as fh:
            fh.write("\n".join(notes) + "\n")
    return dest


def write_raw_index(raw_root, published):
    """A README in the raw tree that says what it is and what was trimmed."""
    lines = [
        "# Raw run artifacts",
        "",
        "The raw data behind the numbers on the site, copied unmodified from each",
        "run directory except for one thing: container and gateway logs are",
        "truncated to their last %d lines, because a single run can write tens of" % LOG_TAIL_LINES,
        "megabytes of log lines. Every truncation is recorded in that run's",
        "`TRUNCATED.txt`. The summaries, `meta.json` files and stats are complete.",
        "",
        "Each run directory is exactly the layout the harness produces:",
        "",
        "```",
        "<run>/report.md            the run's report (median + per repetition)",
        "<run>/figures.json         the same numbers, machine-readable",
        "<run>/rN/summary.json      k6's full summary + the scenario plan",
        "<run>/rN/meta.json         image + digest, commit, host, limits, params",
        "<run>/rN/stats.csv         per-container CPU/memory samples",
        "<run>/rN/k6.log            the generator's output",
        "<run>/rN/gateway.log       the target's own log (tail)",
        "```",
        "",
        "## Published runs",
        "",
    ]
    for rec in published:
        rel = os.path.basename(rec["run"])
        lines.append("- `%s` — %s, %s profile, %d repetitions, %s"
                     % (rel, rec["target"], rec["profile"], rec["repetitions"],
                        rec["started_utc"][:10]))
    with open(os.path.join(raw_root, "README.md"), "w") as fh:
        fh.write("\n".join(lines) + "\n")


def main(argv):
    if len(argv) < 2:
        raise SystemExit(__doc__)
    raw_root = None
    if argv and argv[0] == "--raw":
        raw_root = argv[1]
        runs = argv[2:]
        out_dir = os.path.normpath(os.path.join(raw_root, "..", "data"))
    else:
        out_dir, runs = argv[0], argv[1:]
    cells = {}
    baselines = {}
    ramp_baselines = {}
    skipped = []
    retained_paths = {}

    for run in runs:
        reason = why_not_publishable(run)
        if reason:
            skipped.append({"run": run, "reason": reason})
            continue
        rec = run_record(run)
        if rec["scenario"] not in PUBLISHED_SCENARIOS | SINGLE_TARGET_SCENARIOS:
            skipped.append({"run": run, "reason": "not in the published set "
                                                  "(PUBLISHED_SCENARIOS)"})
            continue
        if rec["scenario"] in SINGLE_TARGET_SCENARIOS:
            skipped.append({"run": run, "reason": "single-target scenario, not published "
                                                  "(SINGLE_TARGET_SCENARIOS)"})
            continue
        if (rec["scenario"], rec["profile"]) in NON_RAMP_CELLS:
            skipped.append({"run": run, "reason": "ramp never reached the gateway's limit, "
                                                  "best_step_target is the last configured "
                                                  "step (NON_RAMP_CELLS)"})
            continue
        if rec["base_target"] == "baseline" and rec.get("ramp"):
            # A ramp straight at fake-llm: the reference for the same levels
            # through a gateway. Never the fixed-rate baseline of scenario 00.
            rkey = (rec["scenario"], rec["profile"])
            prev_r = ramp_baselines.get(rkey)
            if prev_r is None or rec["started_utc"] > prev_r["started_utc"]:
                ramp_baselines[rkey] = rec
                retained_paths[("baseline", rkey)] = run
            continue
        if rec["base_target"] == "baseline" or rec["scenario"].startswith("00-"):
            bkey = rec["profile"]
            prev_b = baselines.get(bkey)
            if prev_b is None or rec["started_utc"] > prev_b["started_utc"]:
                baselines[bkey] = rec
                retained_paths[("baseline", bkey)] = run
            continue
        key = (rec["scenario"], rec["profile"])
        by_target = cells.setdefault(key, {})
        previous = by_target.get(rec["target"])
        if previous is not None:
            newer, older = ((rec, previous) if rec["started_utc"] > previous["started_utc"]
                            else (previous, rec))
            skipped.append({"run": older["run"],
                            "reason": "superseded by newer run %s" % newer["run"]})
            by_target[rec["target"]] = newer
            if newer is rec:
                retained_paths[(key, rec["target"])] = run
        else:
            by_target[rec["target"]] = rec
            retained_paths[(key, rec["target"])] = run

    # Backfill net_p50_ms / net_p99_ms from published baseline runs when not
    # already recorded in figures.json.
    for (scenario, profile), by_target in cells.items():
        base_rec = baselines.get(profile)
        if not base_rec:
            continue
        bp50 = base_rec["median"].get("p50_ms")
        bp99 = base_rec["median"].get("p99_ms")
        for rec in by_target.values():
            ext = rec.setdefault("extended", {})
            if ext.get("net_p50_ms") is None and bp50 is not None and rec["median"].get("p50_ms") is not None:
                ext["net_p50_ms"] = max(0.0, rec["median"]["p50_ms"] - bp50)
            if ext.get("net_p99_ms") is None and bp99 is not None and rec["median"].get("p99_ms") is not None:
                ext["net_p99_ms"] = max(0.0, rec["median"]["p99_ms"] - bp99)

    by_id = {}
    for path in retained_paths.values():
        run_id = os.path.basename(path)
        real = os.path.realpath(path)
        if run_id in by_id and by_id[run_id] != real:
            raise SystemExit("duplicate run id %r from %s and %s" %
                             (run_id, by_id[run_id], real))
        by_id[run_id] = real

    os.makedirs(out_dir, exist_ok=True)
    index = {
        "generated_from": "tools/publish.py",
        "metrics": [{"key": k, "label": l, "unit": u, "better": b} for k, l, u, b in METRICS],
        "metrics_note": DATASET_NOTE,
        "cells": [],
        "skipped": skipped,
    }
    if baselines:
        index["baselines"] = {
            prof: {
                "run": r["run"],
                "p50_ms": r["median"].get("p50_ms"),
                "p99_ms": r["median"].get("p99_ms"),
            }
            for prof, r in sorted(baselines.items())
        }

    if ramp_baselines:
        index["ramp_baselines"] = {
            "%s|%s" % key: {"run": r["run"], **r["ramp"]}
            for key, r in sorted(ramp_baselines.items())
        }

    for (scenario, profile), by_target in sorted(cells.items()):
        records = sorted(by_target.values(), key=lambda r: r["target"])
        doc = {"scenario": scenario, "profile": profile, "runs": records}
        os.makedirs(os.path.join(out_dir, scenario), exist_ok=True)
        path = os.path.join(out_dir, scenario, profile + ".json")
        json.dump(doc, open(path, "w"), indent=2, sort_keys=True)
        index["cells"].append({
            "scenario": scenario, "profile": profile,
            "targets": [r["target"] for r in records],
            "runs": len(records),
            "path": "%s/%s.json" % (scenario, profile),
        })
        print("wrote %s (%d target(s))" % (path, len(records)))

    current_cells = set(cells)
    # A publish invocation replaces the whole published set: a cell that is not
    # in this call is deleted, which is how a single-scenario re-run silently
    # removes every other scenario from the site. Refuse that unless the caller
    # says it is intended, so the delete is a decision, not an accident.
    old_index_path = os.path.join(out_dir, "index.json")
    previously_published = set()
    if os.path.exists(old_index_path):
        try:
            old_index = json.load(open(old_index_path))
            previously_published = {(c["scenario"], c["profile"])
                                    for c in old_index.get("cells") or []}
        except (ValueError, KeyError, TypeError):
            previously_published = set()
    dropping = previously_published - current_cells
    if dropping and os.environ.get("OGB_PUBLISH_ALLOW_PRUNE") != "1":
        lines = "\n".join("  - %s (%s)" % (scenario, profile)
                          for scenario, profile in sorted(dropping))
        raise SystemExit(
            "refusing to prune %d published cell(s) that are not part of this "
            "invocation:\n%s\n\nPass every scenario that should stay, or set "
            "OGB_PUBLISH_ALLOW_PRUNE=1 if removing them is intended."
            % (len(dropping), lines))
    for scenario_name in os.listdir(out_dir):
        scenario_dir = os.path.join(out_dir, scenario_name)
        if not os.path.isdir(scenario_dir):
            continue
        for name in os.listdir(scenario_dir):
            if not name.endswith(".json"):
                continue
            if (scenario_name, name[:-5]) not in current_cells:
                os.remove(os.path.join(scenario_dir, name))
        # A scenario that no longer publishes any cell keeps its directory;
        # remove it so the tree matches the index.
        if not os.listdir(scenario_dir):
            os.rmdir(scenario_dir)

    combined = dict(index)
    combined["datasets"] = {}
    for (scenario, profile) in cells:
        combined["datasets"]["%s|%s" % (scenario, profile)] = json.load(
            open(os.path.join(out_dir, scenario, profile + ".json")))
    json.dump(combined, open(os.path.join(out_dir, "dataset.json"), "w"), indent=2, sort_keys=True)
    json.dump(index, open(os.path.join(out_dir, "index.json"), "w"), indent=2, sort_keys=True)
    if raw_root:
        published = []
        for by_target in cells.values():
            published.extend(by_target.values())
        published.extend(baselines.values())
        published.extend(ramp_baselines.values())
        for run in retained_paths.values():
            copy_raw(run, raw_root)
        retained_ids = set(by_id)
        for name in os.listdir(raw_root):
            path = os.path.join(raw_root, name)
            if os.path.isdir(path) and name not in retained_ids:
                shutil.rmtree(path)
        write_raw_index(raw_root, published)
        print("wrote raw tree %s" % raw_root)
    for s in skipped:
        print("skipped %s: %s" % (s["run"], s["reason"]), file=sys.stderr)
    print("wrote %s" % os.path.join(out_dir, "index.json"))


if __name__ == "__main__":
    main(sys.argv[1:])
