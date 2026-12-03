#!/usr/bin/env python3
"""Turn run directories into the dataset the website reads (stdlib only).

    publish.py DIR RUN_DIR [RUN_DIR ...]
        Write DIR/<scenario>/<profile>.json for every run, plus DIR/index.json.

The site never parses k6 output itself: it reads this one JSON file per
(scenario, profile) cell, so what the page shows is exactly what the harness
measured, and the raw run directories stay the source of truth.

A run is included only if it is publishable under METHODOLOGY.md: every
repetition has a summary, meta.json and a recorded git commit, and the run is
complete (report.md + figures.json). Anything else is skipped with a reason,
never silently averaged in.
"""

import json
import os
import shutil
import sys

# Metrics the site compares. The key is what the page shows; the value is the
# column in figures.json (written by tools/report.py).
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
    ("dropped_iterations", "Dropped iterations", "", "lower"),
]

# Provenance a published number must carry (METHODOLOGY.md): the image as the
# run recorded it, and the harness commit that produced it. The site renders a
# performance comparison only, so this note describes the metric table, not a
# feature matrix.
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


def why_not_publishable(run_dir):
    """The reason a run cannot be published, or None if it can."""
    reps = rep_dirs(run_dir)
    if not reps:
        return "no repetitions"
    if not (os.path.exists(os.path.join(run_dir, "figures.json"))
            and os.path.exists(os.path.join(run_dir, "report.md"))):
        return "run has no report.md/figures.json (interrupted or still running)"
    for rep in reps:
        for name in ("summary.json", "meta.json"):
            if not os.path.exists(os.path.join(rep, name)):
                return "%s has no %s (interrupted repetition)" % (os.path.basename(rep), name)
        meta = load_json(os.path.join(rep, "meta.json"), {}) or {}
        git = meta.get("git") or {}
        if not git.get("commit"):
            return ("%s records no git commit: the result cannot be traced to a "
                    "harness revision" % os.path.basename(rep))
        if target_provenance(meta)["built_from_source"]:
            return ("%s measured a build from source, not a published image "
                    "pinned by digest (METHODOLOGY.md rule 1)" % os.path.basename(rep))
    return None


def gateway_container(meta):
    for c in meta.get("containers") or []:
        if c.get("service") == "gateway":
            return c
    return {}


def target_provenance(meta):
    """What the target actually was: image, digest, version line."""
    gw = gateway_container(meta)
    image = gw.get("image") or ""
    digest = ""
    if "@sha256:" in image:
        digest = "sha256:" + image.split("@sha256:", 1)[1]
    return {
        "image": image,
        "digest": digest,
        "pinned": bool(digest),
        "version": meta.get("target_version") or "",
        # A result is only comparable across targets when the artifact is a
        # published image; a build from source describes a checkout instead.
        "built_from_source": "built from this checkout" in (meta.get("target_version") or "")
                              or not digest,
    }


def run_record(run_dir):
    reps = rep_dirs(run_dir)
    metas = [load_json(os.path.join(r, "meta.json"), {}) or {} for r in reps]
    figures = load_json(os.path.join(run_dir, "figures.json"), {}) or {}
    first = metas[0]
    host = first.get("host") or {}
    git = first.get("git") or {}
    profile_values = first.get("profile_values") or {}
    gw = gateway_container(first)

    rep_values = []
    for fig in figures.get("repetitions") or []:
        rep_values.append({k: fig.get(k) for k, _, _, _ in METRICS})
    median = {k: (figures.get("median") or {}).get(k) for k, _, _, _ in METRICS}

    # The per-repetition spread is what makes a median honest: the page shows
    # it so a single lucky or unlucky run cannot look like a stable number.
    spread = {}
    for key, _, _, _ in METRICS:
        vals = [v.get(key) for v in rep_values if isinstance(v.get(key), (int, float))]
        if len(vals) > 1:
            spread[key] = {"min": min(vals), "max": max(vals), "n": len(vals)}

    started = first.get("started_utc") or ""
    finished = metas[-1].get("finished_utc") or first.get("finished_utc") or ""
    # An SLO claim belongs to the whole run, not its first repetition: one
    # passing repetition must not hide a miss in r2/r3.
    slo_passed = all(bool(m.get("thresholds_passed")) for m in metas)
    exit_codes = [m.get("k6_exit_code") for m in metas]
    k6_exit_code = next((c for c in exit_codes if c not in (0, None)), 0)
    scenario_name = first.get("scenario") or ""
    target_name = first.get("target") or ""
    mode = ingress_mode(target_name, scenario_name)
    rec = {
        "run": os.path.basename(run_dir),
        "scenario": scenario_name,
        "profile": first.get("profile") or "",
        "target": target_name,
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
        "params": first.get("params") or {},
        "median": median,
        "spread": spread,
        "per_repetition": rep_values,
        "overhead_source": overhead_source(target_name),
        "methodology_note": methodology_note(metas),
    }
    if mode is not None:
        rec["ingress_mode"] = mode
    return rec


# On Anthropic Messages scenarios, some gateways translate `/v1/messages` to the
# OpenAI `/chat/completions` upstream while others relay the Anthropic body
# unchanged (see each target's NOTES.md). Record which path ran so the table can
# label rows directly instead of leaving the distinction in prose alone.
MESSAGES_MODE = {
    "einfachllm": "translated",
    "litellm": "translated",
    "new-api": "translated",
    "bifrost": "passthrough",
    "kong": "passthrough",
    "portkey": "passthrough",
}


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
    return "Server-Timing: gateway (arrival until the upstream request is sent)"


def methodology_note(metas):
    notes = []
    if any(target_provenance(m)["built_from_source"] for m in metas):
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

# A published run must carry its raw data, but a 43 MB gateway log does not
# belong in a git repository. These are the files a reader needs to check a
# number; logs are truncated at the tail (the run window end), and the
# truncation is stated in a README next to them rather than hidden.
RAW_KEEP = ["report.md", "figures.json"]
RAW_KEEP_REP = ["summary.json", "meta.json", "stats.csv", "k6.log", "gateway.log"]
LOG_TAIL_LINES = 400


def copy_raw(run_dir, raw_root):
    """Copy the curated raw artifacts of one run under raw_root/<run>."""
    dest = os.path.join(raw_root, os.path.basename(run_dir))
    # Replace the destination rather than merging into it: an older export may
    # contain r2 or a log that the retained source no longer has.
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
        out_dir = os.path.join(raw_root, "..", "data")
        out_dir = os.path.normpath(out_dir)
    else:
        out_dir, runs = argv[0], argv[1:]
    cells = {}
    skipped = []
    # Remember the exact source directory that supplied each retained record.
    # Basenames are not identities: two inputs can share one, and only the
    # selected source may write that run's public artifacts.
    retained_paths = {}
    for run in runs:
        reason = why_not_publishable(run)
        if reason:
            skipped.append({"run": run, "reason": reason})
            continue
        rec = run_record(run)
        key = (rec["scenario"], rec["profile"])
        by_target = cells.setdefault(key, {})
        previous = by_target.get(rec["target"])
        # A leaderboard row is the latest measurement of one target, not an
        # archive of every time it was ever run.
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

    # A run basename is the public artifact id, so it must identify exactly one
    # retained source directory.
    by_id = {}
    for path in retained_paths.values():
        run_id = os.path.basename(path)
        real = os.path.realpath(path)
        if run_id in by_id and by_id[run_id] != real:
            raise SystemExit("duplicate run id %r from %s and %s" %
                             (run_id, by_id[run_id], real))
        by_id[run_id] = real

    os.makedirs(out_dir, exist_ok=True)
    index = {"generated_from": "tools/publish.py",
             "metrics": [{"key": k, "label": l, "unit": u, "better": b} for k, l, u, b in METRICS],
             "metrics_note": DATASET_NOTE,
             "cells": [], "skipped": skipped}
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

    # A new dataset must not sit next to cell files from an older run set.
    current_cells = set(cells)
    for scenario_name in os.listdir(out_dir):
        scenario_dir = os.path.join(out_dir, scenario_name)
        if not os.path.isdir(scenario_dir):
            continue
        for name in os.listdir(scenario_dir):
            if not name.endswith(".json"):
                continue
            if (scenario_name, name[:-5]) not in current_cells:
                os.remove(os.path.join(scenario_dir, name))

    # One file the site imports at build time, so every page is statically
    # rendered: a reader without JavaScript still sees the numbers, and a
    # missing dataset fails the site build instead of rendering an empty page.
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
        # Copy only the exact sources that won selection, never another input
        # that happens to share the run's basename.
        for run in retained_paths.values():
            copy_raw(run, raw_root)
        retained_ids = set(by_id)
        # Republishing into an existing tree must withdraw evidence for runs
        # that are no longer in the dataset, or the site can serve stale raw
        # files that no published record points at.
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
