#!/usr/bin/env python3
"""Render and compare load-test results (stdlib only).

    report.py rep DIR        one repetition (results/<run>/rN): writes
                             DIR/report.md and DIR/stats.csv
    report.py run DIR        a run (results/<run>): renders every rN, writes
                             DIR/report.md with the median over repetitions
    report.py compare A B    two runs, A = baseline, B = candidate: medians
                             side by side with the change in percent

Inputs per repetition (written by run.sh): summary.json (k6 handleSummary
data plus the scenario's resolved `loadtest_plan`), meta.json, stats.jsonl
(docker stats samples), optional idle_stats.jsonl, fake-stats-{before,after}.json,
and optional usage-{before,after}.json.
"""

import json
import os
import re
import statistics
import sys

# --- k6 summary access ------------------------------------------------------

_SUB = re.compile(r"^([^{]+)\{(.*)\}$")


def _parse_name(name):
    m = _SUB.match(name)
    if not m:
        return name, {}
    tags = {}
    for part in m.group(2).split(","):
        k, _, v = part.partition(":")
        tags[k.strip()] = v.strip()
    return m.group(1), tags


def metric(summary, base, **tags):
    """The `values` of metric `base` restricted to exactly `tags`, or None."""
    for name, m in summary.get("metrics", {}).items():
        b, t = _parse_name(name)
        if b == base and t == tags:
            return m.get("values", {})
    return None


def val(summary, base, key, **tags):
    v = metric(summary, base, **tags)
    if v is None:
        return None
    # A trend without samples (e.g. Server-Timing on the baseline, which
    # bypasses the gateway) reports zeros; that is "no data", not 0 ms.
    if "count" in v and key != "count" and v.get("count") == 0 and "med" in v:
        return None
    return v.get(key)


def window_stats(summary, seconds, **tags):
    """Key figures of one measured window (phase:main, or one step)."""
    count = val(summary, "http_reqs", "count", **tags) or 0
    ok = val(summary, "status_2xx", "count", **tags) or 0
    s = {
        "requests": count,
        "achieved_rps": count / seconds if seconds else None,
        "ok_rps": ok / seconds if seconds else None,
        "error_rate": val(summary, "http_req_failed", "rate", **tags),
        "p50_ms": val(summary, "http_req_duration", "med", **tags),
        "p95_ms": val(summary, "http_req_duration", "p(95)", **tags),
        "p99_ms": val(summary, "http_req_duration", "p(99)", **tags),
        "p999_ms": val(summary, "http_req_duration", "p(99.9)", **tags),
        "max_ms": val(summary, "http_req_duration", "max", **tags),
        "ttfb_p50_ms": val(summary, "http_req_waiting", "med", **tags),
        "ttfb_p99_ms": val(summary, "http_req_waiting", "p(99)", **tags),
        "gw_overhead_p50_ms": val(summary, "gateway_overhead_ms", "med", **tags),
        "gw_overhead_p99_ms": val(summary, "gateway_overhead_ms", "p(99)", **tags),
        "upstream_ttfb_p50_ms": val(summary, "upstream_ttfb_ms", "med", **tags),
        "stream_ttft_p50_ms": val(summary, "stream_ttft_ms", "med", **tags),
        "stream_ttft_p99_ms": val(summary, "stream_ttft_ms", "p(99)", **tags),
        "stream_tpot_p50_ms": val(summary, "stream_tpot_ms", "med", **tags),
        "stream_tpot_p99_ms": val(summary, "stream_tpot_ms", "p(99)", **tags),
        "stream_delivery_p50_ms": val(summary, "stream_delivery_ms", "med", **tags),
        "stream_clumped_responses": val(summary, "stream_clumped_responses", "count", **tags),
        "status_2xx": ok,
        "status_429": val(summary, "status_429", "count", **tags) or 0,
        "status_4xx_other": val(summary, "status_4xx_other", "count", **tags) or 0,
        "status_5xx": val(summary, "status_5xx", "count", **tags) or 0,
        "status_network_error": val(summary, "status_network_error", "count", **tags) or 0,
    }
    return s


# --- docker stats -------------------------------------------------------------

_UNITS = {"b": 1, "kb": 1e3, "kib": 1024, "mb": 1e6, "mib": 1024**2, "gb": 1e9, "gib": 1024**3, "tb": 1e12, "tib": 1024**4}


def _bytes(text):
    m = re.match(r"^\s*([0-9.]+)\s*([A-Za-z]+)\s*$", text)
    if not m:
        return None
    return float(m.group(1)) * _UNITS.get(m.group(2).lower(), 1)


def _service(name):
    # einfachllm-loadtest-gateway-1 -> gateway
    m = re.match(r"^einfachllm-loadtest-(.+)-\d+$", name)
    if m:
        return m.group(1)
    # `compose run --rm k6|gen` is named einfachllm-loadtest-<svc>-run-<hash>.
    m = re.match(r"^einfachllm-loadtest-(k6|gen)-run-[0-9a-f]+$", name)
    return m.group(1) if m else name


def load_stats_file(path):
    rows = []
    if not os.path.exists(path):
        return rows
    for line in open(path):
        line = line.strip()
        if not line:
            continue
        try:
            j = json.loads(line)
        except json.JSONDecodeError:
            continue
        used, _, limit = j.get("MemUsage", "").partition("/")
        rows.append({
            "ts": j.get("ts"),
            "name": j.get("Name", ""),
            "service": _service(j.get("Name", "")),
            "cpu_pct": float(j.get("CPUPerc", "0").rstrip("%") or 0),
            "mem_mib": (_bytes(used) or 0) / 1024**2,
            "mem_limit_mib": (_bytes(limit) or 0) / 1024**2,
            "pids": int(j.get("PIDs", "0") or 0),
        })
    return rows


def load_stats(d):
    return load_stats_file(os.path.join(d, "stats.jsonl"))


def write_stats_csv(d, rows):
    with open(os.path.join(d, "stats.csv"), "w") as f:
        f.write("ts,name,service,cpu_pct,mem_mib,mem_limit_mib,pids\n")
        for r in rows:
            f.write(f"{r['ts']:.3f},{r['name']},{r['service']},{r['cpu_pct']:.2f},"
                    f"{r['mem_mib']:.1f},{r['mem_limit_mib']:.1f},{r['pids']}\n")


def _aggregate_stats(rows):
    """CPU/memory of one group of containers, aggregated per timestamp."""
    per_ts = {}
    for r in rows:
        per_ts.setdefault(r["ts"], []).append(r)
    cpu = [sum(x["cpu_pct"] for x in xs) for xs in per_ts.values()]
    mem = [sum(x["mem_mib"] for x in xs) for xs in per_ts.values()]
    return {
        "cpu_avg_pct": statistics.mean(cpu),
        "cpu_max_pct": max(cpu),
        "mem_first_mib": mem[0],
        "mem_last_mib": mem[-1],
        "mem_max_mib": max(mem),
        "mem_limit_mib": max(sum(x["mem_limit_mib"] for x in xs)
                             for xs in per_ts.values()) if per_ts else 0,
        "instances": max(len(xs) for xs in per_ts.values()),
        "samples": len(per_ts),
    }


def stats_summary(rows):
    out = {}
    for svc in sorted({r["service"] for r in rows}):
        out[svc] = _aggregate_stats([r for r in rows if r["service"] == svc])
    stack_rows = [r for r in rows if r["service"] not in ("k6", "gen", "fake-llm")]
    if stack_rows:
        out["_stack"] = _aggregate_stats(stack_rows)
    return out


def image_footprint(meta):
    """Uncompressed Docker image sizes (MiB) deduplicated by image_id."""
    gw_bytes = None
    seen = {}
    for c in meta.get("containers") or []:
        svc = c.get("service")
        if svc in ("k6", "gen", "fake-llm"):
            continue
        sz = c.get("image_size_bytes")
        if not isinstance(sz, (int, float)) or sz <= 0:
            continue
        if svc == "gateway" and gw_bytes is None:
            gw_bytes = sz
        img_key = c.get("image_id") or c.get("image") or svc
        seen[img_key] = sz
    return {
        "gw_image_mib": gw_bytes / (1024 ** 2) if gw_bytes is not None else None,
        "stack_image_mib": sum(seen.values()) / (1024 ** 2) if seen else None,
    }


def measured_bounds(meta, plan):
    """Epoch bounds of the measured phase, or None when not recorded."""
    try:
        started = float(plan["started_epoch_ms"]) / 1000.0
        warmup = float(plan["warmup_seconds"])
        duration = float(plan["main_seconds"])
    except (KeyError, TypeError, ValueError):
        return None
    return started + warmup, started + warmup + duration


def stats_in_window(rows, meta, plan):
    """Keep docker stats sampled during the measured window only."""
    bounds = measured_bounds(meta, plan)
    if bounds is None:
        return []
    start, end = bounds
    return [r for r in rows if isinstance(r.get("ts"), (int, float))
            and start <= r["ts"] <= end + 1.0]


# --- one repetition -------------------------------------------------------------


def _load_json(path, default=None):
    try:
        return json.load(open(path))
    except (OSError, json.JSONDecodeError):
        return default


def fake_delta(d):
    before = _load_json(os.path.join(d, "fake-stats-before.json"), {}) or {}
    after = _load_json(os.path.join(d, "fake-stats-after.json"), {}) or {}
    out = {}
    for name, a in (after.get("profiles") or {}).items():
        b = (before.get("profiles") or {}).get(name, {})
        req = a.get("requests", 0) - b.get("requests", 0)
        err = a.get("errors", 0) - b.get("errors", 0)
        succ = a.get("succeeded", 0) - b.get("succeeded", 0)
        ptok = a.get("prompt_tokens", 0) - b.get("prompt_tokens", 0)
        ctok = a.get("completion_tokens", 0) - b.get("completion_tokens", 0)
        ttok = a.get("total_tokens", 0) - b.get("total_tokens", 0)
        brec = a.get("bytes_received", 0) - b.get("bytes_received", 0)
        if req or err:
            out[name] = {
                "requests": req,
                "errors": err,
                "succeeded": succ,
                "prompt_tokens": ptok,
                "completion_tokens": ctok,
                "total_tokens": ttok,
                "bytes_received": brec,
            }
    return out


_DROP_RE = re.compile(
    r"(queue is full|dropping.*log|failed to log spend|spend_logs.*error|deadlock detected|SQLITE_BUSY)",
    re.IGNORECASE,
)


def usage_audit(d, fake):
    before = _load_json(os.path.join(d, "usage-before.json"), {}) or {}
    after = _load_json(os.path.join(d, "usage-after.json"), {}) or {}
    drop_warnings = 0
    log_path = os.path.join(d, "gateway.log")
    if os.path.exists(log_path):
        try:
            with open(log_path, errors="replace") as fh:
                for line in fh:
                    if _DROP_RE.search(line):
                        drop_warnings += 1
        except OSError:
            pass
    if not after.get("supported"):
        return {"supported": False, "log_drop_warnings": drop_warnings}

    rows = max(0, int(after.get("rows", 0)) - int(before.get("rows", 0)))
    ptok = max(0, int(after.get("prompt_tokens", 0)) - int(before.get("prompt_tokens", 0)))
    ctok = max(0, int(after.get("completion_tokens", 0)) - int(before.get("completion_tokens", 0)))
    ttok = max(0, int(after.get("total_tokens", 0)) - int(before.get("total_tokens", 0)))

    exp_rows = sum(v.get("succeeded", 0) for v in fake.values())
    exp_ttok = sum(v.get("total_tokens", 0) for v in fake.values())
    loss_rate = None
    row_loss_rate = None
    if exp_ttok > 0:
        loss_rate = max(0.0, (exp_ttok - ttok) / exp_ttok)
    if exp_rows > 0:
        row_loss_rate = max(0.0, (exp_rows - rows) / exp_rows)
    return {
        "supported": True,
        "table": after.get("table", "?"),
        "logged_rows": rows,
        "expected_rows": exp_rows,
        "logged_prompt_tokens": ptok,
        "logged_completion_tokens": ctok,
        "logged_total_tokens": ttok,
        "expected_total_tokens": exp_ttok,
        "accounting_loss_rate": loss_rate,
        "row_loss_rate": row_loss_rate,
        "log_drop_warnings": drop_warnings,
    }


def find_baseline_median(run_or_rep_dir, meta, plan):
    """Locate a matching 00-baseline-fake run under results/<profile>/baseline/."""
    target = meta.get("target")
    profile = meta.get("profile")
    if not profile or target == "baseline" or plan.get("baseline"):
        return None
    # Walk up up to 4 parent levels to find `<results>/<profile>/baseline`.
    cur = os.path.abspath(run_or_rep_dir)
    baseline_root = None
    for _ in range(5):
        cand = os.path.join(cur, profile, "baseline")
        if os.path.isdir(cand):
            baseline_root = cand
            break
        if os.path.basename(cur) == profile and os.path.isdir(os.path.join(cur, "baseline")):
            baseline_root = os.path.join(cur, "baseline")
            break
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    if not baseline_root:
        return None

    want_dialect = plan.get("dialect") or ("messages" if "messages" in (meta.get("scenario") or "") else "chat")
    want_stream = bool(plan.get("stream", False))
    want_model = plan.get("model") or "fake-fast"

    best_match = None
    fallback_match = None
    for name in sorted(os.listdir(baseline_root), reverse=True):
        bdir = os.path.join(baseline_root, name)
        figs = _load_json(os.path.join(bdir, "figures.json"))
        if not figs or "median" not in figs:
            continue
        bmed = figs["median"]
        # Check r1/summary.json plan if present to match dialect/stream/model.
        bplan = (_load_json(os.path.join(bdir, "r1", "summary.json"), {}) or {}).get("loadtest_plan") or {}
        bdialect = bplan.get("dialect") or "chat"
        bstream = bool(bplan.get("stream", False))
        bmodel = bplan.get("model") or "fake-fast"
        if bdialect == want_dialect and bstream == want_stream and bmodel == want_model:
            best_match = bmed
            break
        if bstream == want_stream and bmodel == want_model and fallback_match is None:
            fallback_match = bmed
    return best_match or fallback_match


def meets_slo(s, slo, target, unit):
    if s["requests"] == 0 or s["p99_ms"] is None:
        return False
    if (s["error_rate"] or 0) > slo["error_rate"]:
        return False
    if s["p99_ms"] > slo["p99_ms"]:
        return False
    if unit == "req/s" and target and s["achieved_rps"] < 0.95 * target:
        return False
    return True


def analyse(d):
    summary = _load_json(os.path.join(d, "summary.json"))
    if summary is None:
        raise SystemExit(f"{d}: no summary.json")
    meta = _load_json(os.path.join(d, "meta.json"), {}) or {}
    plan = summary.get("loadtest_plan", {})
    slo = plan.get("slo", {"p99_ms": 1000, "error_rate": 0.01})
    res = {
        "dir": d,
        "meta": meta,
        "plan": plan,
        "main": window_stats(summary, plan.get("main_seconds"), phase="main"),
        "dropped_iterations": val(summary, "dropped_iterations", "count") or 0,
        "vus_max": val(summary, "vus_max", "max") or val(summary, "vus_max", "value"),
        "checks": summary.get("root_group", {}).get("checks", []),
        "steps": [],
        "best_step": None,
        "all_http_reqs": val(summary, "http_reqs", "count") or 0,
    }
    for st in plan.get("steps") or []:
        s = window_stats(summary, st["hold_seconds"], step=str(st["step"]), stage="hold")
        s.update({"step": st["step"], "label": st.get("label", str(st["step"])), "target": st["target"]})
        s["meets_slo"] = meets_slo(s, slo, st["target"], plan.get("unit"))
        res["steps"].append(s)
    if plan.get("find_max") and res["steps"]:
        best = None
        for s in res["steps"]:
            if not s["meets_slo"]:
                break
            best = s
        res["best_step"] = best
    if plan.get("started_epoch_ms") is not None:
        rows = stats_in_window(load_stats(d), meta, plan)
        res["containers_window"] = "measured phase"
    else:
        rows = load_stats(d)
        res["containers_window"] = "whole run"
    write_stats_csv(d, rows)
    res["containers"] = stats_summary(rows)
    res["idle_containers"] = stats_summary(load_stats_file(os.path.join(d, "idle_stats.jsonl")))
    res["footprint"] = image_footprint(meta)
    res["fake"] = fake_delta(d)
    res["usage"] = usage_audit(d, res["fake"])
    res["baseline"] = find_baseline_median(d, meta, plan)
    return res


def fmt(v, digits=1):
    if v is None:
        return "–"
    if isinstance(v, bool):
        return str(v).lower()
    if isinstance(v, float):
        if v.is_integer() and abs(v) >= 10:
            return f"{v:,.0f}"
        return f"{v:,.{max(digits, 2) if abs(v) < 10 else digits}f}"
    return f"{v:,}" if isinstance(v, int) else str(v)


def pct(v):
    return "–" if v is None else f"{v * 100:.2f}%"


def overhead_source(meta):
    target = meta.get("target")
    if target == "litellm":
        return "x-litellm-overhead-duration-ms: all processing outside the provider call"
    if target == "kong":
        return "no overhead header exposed by Kong OSS (columns stay empty)"
    if target == "new-api":
        return "no overhead header exposed by New API (columns stay empty)"
    if target == "bifrost":
        return "no overhead header exposed by Bifrost OSS (columns stay empty)"
    if target == "portkey":
        return "no overhead header exposed by Portkey OSS (columns stay empty)"
    if target == "gomodel":
        return "no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty)"
    if target == "baseline":
        return "direct fake-llm baseline (no gateway)"
    return "Server-Timing: arrival until the upstream request is sent"


def render_rep(res):
    m, plan, meta = res["main"], res["plan"], res["meta"]
    slo = plan.get("slo", {})
    git = meta.get("git", {})
    host = meta.get("host", {})
    fp = res.get("footprint") or {}
    idle_gw = (res.get("idle_containers") or {}).get("gateway", {})
    idle_stack = (res.get("idle_containers") or {}).get("_stack", {})
    base = res.get("baseline") or {}
    L = []
    L.append(f"# {meta.get('scenario', '?')} – {meta.get('target', 'einfachllm')} – repetition {meta.get('repetition', '?')}")
    L.append("")
    tier_str = f" (tier: `{meta['tier']}`)" if meta.get("tier") and meta.get("tier") != "unknown" else ""
    L.append(f"- target **{meta.get('target', 'einfachllm')}**{tier_str}: {meta.get('target_version', '?')}")
    replicas = meta.get("replicas", 1)
    if replicas and replicas > 1:
        L.append(f"- **{replicas} gateway replicas**; container CPU below is summed across them")
    L.append(f"- profile **{meta.get('profile')}**, git `{(git.get('commit') or '?')[:12]}`"
             f"{' (dirty)' if git.get('dirty') else ''} on `{git.get('branch')}`")
    L.append(f"- {meta.get('started_utc')} → {meta.get('finished_utc')}; host {host.get('cpu_model')}, "
             f"{host.get('logical_cpus')} CPUs, {host.get('mem_total_mib')} MiB, docker {host.get('docker')}")
    L.append(f"- model `{plan.get('model')}`, stream {fmt(plan.get('stream'))}, "
             f"SLO p99 ≤ {slo.get('p99_ms')} ms, errors ≤ {pct(slo.get('error_rate'))}; "
             f"k6 thresholds {'passed' if meta.get('thresholds_passed') else 'FAILED (exit %s)' % meta.get('k6_exit_code')}")
    fp_parts = []
    if meta.get("cold_start_ms") is not None:
        fp_parts.append(f"cold start {fmt(meta['cold_start_ms'], 0)} ms")
    if idle_gw.get("mem_max_mib") is not None:
        fp_parts.append(f"idle mem {fmt(idle_gw['mem_max_mib'])} MiB (stack {fmt(idle_stack.get('mem_max_mib'))} MiB)")
    if fp.get("gw_image_mib") is not None:
        fp_parts.append(f"image {fmt(fp['gw_image_mib'], 0)} MiB (stack {fmt(fp.get('stack_image_mib'), 0)} MiB)")
    if fp_parts:
        L.append(f"- operational footprint: {', '.join(fp_parts)}")
    if meta.get("params"):
        L.append(f"- overrides: {', '.join(f'{k}={v}' for k, v in sorted(meta['params'].items()))}")
    if meta.get("profile_overrides"):
        L.append(f"- profile values overridden: {', '.join(f'{k}={v}' for k, v in sorted(meta['profile_overrides'].items()))}")
    lim = ", ".join(
        f"{c['service']} {c['nano_cpus'] / 1e9:g} CPU on [{c['cpuset']}] / {c['memory'] // 1024**2} MiB"
        for c in meta.get("containers", []))
    if lim:
        L.append(f"- limits as applied by docker: {lim}")
    L.append("")
    if res["dropped_iterations"]:
        L.append(f"> **{res['dropped_iterations']:,} dropped iterations**: k6 could not start requests at the "
                 "target rate (no free VU). Either the gateway was saturated (latency rose), or k6 had too few "
                 "VUs ready (raise PRE_VUS / MAX_VUS) or too little CPU; check the baseline (scenario 00).")
        L.append("")

    L.append("## Measured phase")
    L.append("")
    L.append("| metric | value |")
    L.append("|---|---|")
    target = plan.get("target")
    rate_unit = "VUs" if plan.get("unit") == "VUs" else "req/s"
    L.append(f"| requests | {fmt(m['requests'])} in {fmt(plan.get('main_seconds'))} s |")
    L.append(f"| achieved / target rate | {fmt(m['achieved_rps'])} req/s"
             f"{f' / {fmt(target)} {rate_unit}' if target and plan.get('kind') == 'constant' else ''} |")
    L.append(f"| successful (2xx) rate | {fmt(m['ok_rps'])} req/s |")
    L.append(f"| error rate | {pct(m['error_rate'])} |")
    L.append(f"| latency p50 / p95 / p99 / max | {fmt(m['p50_ms'])} / {fmt(m['p95_ms'])} / {fmt(m['p99_ms'])} / {fmt(m['max_ms'])} ms |")
    if base.get("p50_ms") is not None and m.get("p50_ms") is not None:
        net50 = max(0.0, m["p50_ms"] - base["p50_ms"])
        net99 = max(0.0, m["p99_ms"] - base["p99_ms"]) if base.get("p99_ms") is not None and m.get("p99_ms") is not None else None
        L.append(f"| net gateway latency Δp50 / Δp99 (vs scenario 00 baseline) | {fmt(net50, 2)} / {fmt(net99, 2)} ms |")
    L.append(f"| time to first byte p50 / p99 | {fmt(m['ttfb_p50_ms'])} / {fmt(m['ttfb_p99_ms'])} ms |")
    if plan.get("stream") and m.get("stream_ttft_p50_ms") is not None:
        L.append(f"| SSE stream TTFT p50 / p99 | {fmt(m['stream_ttft_p50_ms'])} / {fmt(m['stream_ttft_p99_ms'])} ms |")
        L.append(f"| SSE inter-chunk TPOT p50 / p99 | {fmt(m['stream_tpot_p50_ms'], 2)} / {fmt(m['stream_tpot_p99_ms'], 2)} ms |")
        L.append(f"| SSE clumped/buffered responses | {fmt(m['stream_clumped_responses'] or 0)} |")
    L.append(f"| gateway overhead p50 / p99 ({overhead_source(meta)}) | {fmt(m['gw_overhead_p50_ms'], 2)} / {fmt(m['gw_overhead_p99_ms'], 2)} ms |")
    L.append(f"| upstream TTFB p50 (Server-Timing) | {fmt(m['upstream_ttfb_p50_ms'], 2)} ms |")
    stack_cpu = (res["containers"].get("_stack") or {}).get("cpu_avg_pct")
    if stack_cpu and stack_cpu > 0 and m.get("achieved_rps"):
        L.append(f"| CPU efficiency (achieved req/s per 1% stack CPU) | {fmt(m['achieved_rps'] / stack_cpu, 2)} req/s/% |")
    L.append(f"| status 2xx / 429 / other 4xx / 5xx / network | {fmt(m['status_2xx'])} / {fmt(m['status_429'])} / "
             f"{fmt(m['status_4xx_other'])} / {fmt(m['status_5xx'])} / {fmt(m['status_network_error'])} |")
    L.append(f"| max VUs | {fmt(res['vus_max'])} |")
    if plan.get("limit_per_min"):
        minutes = (plan.get("main_seconds") or 0) / 60
        exp_allowed = plan["limit_per_min"] * minutes
        overshoot = ((m["status_2xx"] - exp_allowed) / exp_allowed) if exp_allowed > 0 else None
        L.append(f"| expected 2xx under the limit | ≈ {fmt(exp_allowed, 0)} "
                 f"(actual {fmt(m['status_2xx'])}, overshoot {pct(overshoot)}) for {plan['limit_per_min']}/min |")
    if plan.get("failover_test") and res["fake"] and res.get("all_http_reqs"):
        up_total = sum(v["requests"] for v in res["fake"].values())
        L.append(f"| upstream failover amplification | {fmt(up_total / res['all_http_reqs'], 2)}x ({fmt(up_total)} upstream / {fmt(res['all_http_reqs'])} client) |")
    L.append("")

    if res["steps"]:
        unit = plan.get("unit")
        L.append(f"## Steps (target in {unit}; hold windows only)")
        L.append("")
        L.append(f"| step | target {unit} | achieved req/s | p50 ms | p95 ms | p99 ms | TTFB p99 ms | gw overhead p99 ms | errors | SLO |")
        L.append("|---|---|---|---|---|---|---|---|---|---|")
        for s in res["steps"]:
            L.append(f"| {s['label']} | {fmt(s['target'])} | {fmt(s['achieved_rps'])} | {fmt(s['p50_ms'])} | "
                     f"{fmt(s['p95_ms'])} | {fmt(s['p99_ms'])} | {fmt(s['ttfb_p99_ms'])} | "
                     f"{fmt(s['gw_overhead_p99_ms'], 2)} | {pct(s['error_rate'])} | {'ok' if s['meets_slo'] else '**miss**'} |")
        L.append("")
        b = res["best_step"]
        if b:
            L.append(f"**Highest level meeting the SLO: {fmt(b['target'])} {unit}** "
                     f"({fmt(b['achieved_rps'])} req/s achieved, p99 {fmt(b['p99_ms'])} ms).")
        elif plan.get("find_max"):
            hint = "START_VUS" if unit == "VUs" else "START_RATE"
            L.append(f"**No step met the SLO** – start lower ({hint}) or loosen SLO_P99_MS.")
        L.append("")

    if res["containers"]:
        window = res.get("containers_window", "measured phase")
        L.append(f"## Containers (docker stats over the {window}; CPU in % of one core, memory without page cache)")
        L.append("")
        L.append("| service | CPU avg | CPU max | mem first | mem last | mem max | mem limit |")
        L.append("|---|---|---|---|---|---|---|")
        for svc, c in res["containers"].items():
            if svc == "_stack":
                continue
            L.append(f"| {svc} | {fmt(c['cpu_avg_pct'])}% | {fmt(c['cpu_max_pct'])}% | {fmt(c['mem_first_mib'])} MiB | "
                     f"{fmt(c['mem_last_mib'])} MiB | {fmt(c['mem_max_mib'])} MiB | {fmt(c['mem_limit_mib'], 0)} MiB |")
        stack = res["containers"].get("_stack")
        if stack:
            L.append(f"| **target stack** (no k6/fake) | **{fmt(stack['cpu_avg_pct'])}%** | **{fmt(stack['cpu_max_pct'])}%** | "
                     f"**{fmt(stack['mem_first_mib'])} MiB** | **{fmt(stack['mem_last_mib'])} MiB** | "
                     f"**{fmt(stack['mem_max_mib'])} MiB** | {fmt(stack['mem_limit_mib'], 0)} MiB |")
        L.append("")
        gw = res["containers"].get("gateway")
        if gw and gw["mem_limit_mib"] and gw["mem_max_mib"] > 0.9 * gw["mem_limit_mib"]:
            L.append("> The gateway came within 10% of its memory limit (summed over replicas).")
            L.append("")

    if res["fake"]:
        has_tokens = any(v.get("total_tokens", 0) > 0 for v in res["fake"].values())
        L.append("## Requests that reached the fake LLM (whole run, warm-up included)")
        L.append("")
        if has_tokens:
            L.append("| profile | requests | succeeded | injected errors | total tokens |")
            L.append("|---|---|---|---|---|")
            for name, f in sorted(res["fake"].items()):
                L.append(f"| {name} | {fmt(f['requests'])} | {fmt(f['succeeded'])} | {fmt(f['errors'])} | {fmt(f['total_tokens'])} |")
        else:
            L.append("| profile | requests | injected errors |")
            L.append("|---|---|---|")
            for name, f in sorted(res["fake"].items()):
                L.append(f"| {name} | {fmt(f['requests'])} | {fmt(f['errors'])} |")
        L.append("")

    usage = res.get("usage") or {}
    if usage.get("supported"):
        L.append("## Governance usage-accounting reconciliation (DB vs fake-llm ground truth)")
        L.append("")
        L.append("| table | logged rows | expected rows | logged tokens | expected tokens | token loss | log drop warnings |")
        L.append("|---|---|---|---|---|---|---|")
        L.append(
            f"| `{usage['table']}` | {fmt(usage['logged_rows'])} | {fmt(usage['expected_rows'])} | "
            f"{fmt(usage['logged_total_tokens'])} | {fmt(usage['expected_total_tokens'])} | "
            f"{pct(usage['accounting_loss_rate'])} | {fmt(usage['log_drop_warnings'])} |"
        )
        L.append("")

    if res["checks"]:
        L.append("## Checks (whole run, warm-up included)")
        L.append("")
        for c in res["checks"]:
            L.append(f"- {c.get('name')}: {c.get('passes', 0):,} passed, {c.get('fails', 0):,} failed")
        L.append("")
    return "\n".join(L)


def cmd_rep(d):
    res = analyse(d)
    open(os.path.join(d, "report.md"), "w").write(render_rep(res) + "\n")
    return res


# --- a run (all repetitions) ---------------------------------------------------

KEYS = [
    ("achieved_rps", "req/s"), ("ok_rps", "2xx/s"), ("error_rate", "err"),
    ("p50_ms", "p50"), ("p95_ms", "p95"), ("p99_ms", "p99"), ("ttfb_p99_ms", "ttfb p99"),
    ("gw_overhead_p50_ms", "gw p50"), ("gw_overhead_p99_ms", "gw p99"),
]


def rep_dirs(run_dir):
    if os.path.exists(os.path.join(run_dir, "summary.json")):
        return [run_dir]
    reps = sorted(
        (os.path.join(run_dir, n) for n in os.listdir(run_dir) if re.match(r"^r\d+$", n)),
        key=lambda p: int(os.path.basename(p)[1:]),
    )
    reps = [r for r in reps if os.path.exists(os.path.join(r, "summary.json"))]
    if not reps:
        raise SystemExit(f"{run_dir}: no repetitions with a summary.json")
    return reps


def med(values):
    values = [v for v in values if v is not None]
    return statistics.median(values) if values else None


def figures(res):
    """The flat key figures of one repetition, for medians and comparison."""
    m = res["main"]
    plan = res["plan"]
    meta = res["meta"]
    f = {k: m[k] for k, _ in KEYS}
    if m.get("p999_ms") is not None:
        f["p999_ms"] = m["p999_ms"]
    gw = res["containers"].get("gateway", {})
    f["gw_cpu_avg_pct"] = gw.get("cpu_avg_pct")
    f["gw_mem_max_mib"] = gw.get("mem_max_mib")
    stack = res["containers"].get("_stack", {})
    f["stack_cpu_avg_pct"] = stack.get("cpu_avg_pct")
    f["stack_mem_max_mib"] = stack.get("mem_max_mib")
    if f["achieved_rps"] and f["stack_cpu_avg_pct"] and f["stack_cpu_avg_pct"] > 0:
        f["rps_per_stack_cpu_pct"] = f["achieved_rps"] / f["stack_cpu_avg_pct"]
    if f["achieved_rps"] and f["gw_cpu_avg_pct"] and f["gw_cpu_avg_pct"] > 0:
        f["rps_per_gw_cpu_pct"] = f["achieved_rps"] / f["gw_cpu_avg_pct"]
    f["dropped_iterations"] = res["dropped_iterations"]

    idle_gw = (res.get("idle_containers") or {}).get("gateway", {})
    idle_stack = (res.get("idle_containers") or {}).get("_stack", {})
    if idle_gw.get("mem_max_mib") is not None:
        f["gw_idle_mem_mib"] = idle_gw["mem_max_mib"]
    if idle_stack.get("mem_max_mib") is not None:
        f["stack_idle_mem_mib"] = idle_stack["mem_max_mib"]
    if meta.get("cold_start_ms") is not None:
        f["cold_start_ms"] = meta["cold_start_ms"]
    fp = res.get("footprint") or {}
    if fp.get("gw_image_mib") is not None:
        f["gw_image_mib"] = fp["gw_image_mib"]
    if fp.get("stack_image_mib") is not None:
        f["stack_image_mib"] = fp["stack_image_mib"]

    base = res.get("baseline") or {}
    if base.get("p50_ms") is not None and f.get("p50_ms") is not None:
        f["net_p50_ms"] = max(0.0, f["p50_ms"] - base["p50_ms"])
    if base.get("p99_ms") is not None and f.get("p99_ms") is not None:
        f["net_p99_ms"] = max(0.0, f["p99_ms"] - base["p99_ms"])

    if plan.get("stream"):
        for sk in ("stream_ttft_p50_ms", "stream_ttft_p99_ms", "stream_tpot_p50_ms",
                   "stream_tpot_p99_ms", "stream_delivery_p50_ms", "stream_clumped_responses"):
            if m.get(sk) is not None:
                f[sk] = m[sk]

    usage = res.get("usage") or {}
    if usage.get("supported") and usage.get("accounting_loss_rate") is not None:
        f["accounting_loss_rate"] = usage["accounting_loss_rate"]
    if plan.get("limit_per_min"):
        exp_allowed = plan["limit_per_min"] * ((plan.get("main_seconds") or 60) / 60.0)
        if exp_allowed > 0:
            f["quota_overshoot_pct"] = (m["status_2xx"] - exp_allowed) / exp_allowed
    if plan.get("failover_test") and res["fake"] and res.get("all_http_reqs"):
        f["upstream_amplification"] = sum(v["requests"] for v in res["fake"].values()) / res["all_http_reqs"]

    if res["best_step"]:
        f["best_step_target"] = res["best_step"]["target"]
    for s in res["steps"]:
        f[f"step{s['step']}_p99_ms"] = s["p99_ms"]
        f[f"step{s['step']}_achieved_rps"] = s["achieved_rps"]
    return f


def cmd_run(run_dir):
    reps = rep_dirs(run_dir)
    results = [cmd_rep(d) for d in reps]
    if reps == [run_dir]:
        print(open(os.path.join(run_dir, "report.md")).read())
        return results
    first = results[0]
    L = [f"# {first['meta'].get('scenario')} – {first['meta'].get('target', 'einfachllm')} – profile {first['meta'].get('profile')} – {len(results)} repetition(s)", ""]
    L.append(f"Target: {first['meta'].get('target_version', '?')}. Gateway overhead from {overhead_source(first['meta'])}.")
    L.append("")
    L.append("Median over repetitions; each repetition ran on a fresh stack. Details per repetition: "
             + ", ".join(f"[{os.path.basename(r['dir'])}]({os.path.basename(r['dir'])}/report.md)" for r in results))
    L.append("")
    L.append("| rep | " + " | ".join(label for _, label in KEYS) + " | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |")
    L.append("|---" * (len(KEYS) + 7) + "|")
    figs = [figures(r) for r in results]
    for r, f in zip(results, figs):
        cells = [pct(f[k]) if k == "error_rate" else fmt(f[k], 2 if "gw_" in k else 1) for k, _ in KEYS]
        L.append(f"| {os.path.basename(r['dir'])} | " + " | ".join(cells)
                 + f" | {fmt(f.get('gw_cpu_avg_pct'))}% | {fmt(f.get('stack_cpu_avg_pct'))}%"
                 + f" | {fmt(f.get('rps_per_stack_cpu_pct'), 2)} | {fmt(f.get('gw_mem_max_mib'))} MiB | {fmt(f['dropped_iterations'])}"
                 + f" | {'pass' if r['meta'].get('thresholds_passed') else 'miss'} |")
    all_keys = sorted({k for f in figs for k in f})
    medians = {k: med([f.get(k) for f in figs]) for k in all_keys}
    cells = [pct(medians[k]) if k == "error_rate" else fmt(medians[k], 2 if "gw_" in k else 1) for k, _ in KEYS]
    L.append("| **median** | " + " | ".join(f"**{c}**" for c in cells)
             + f" | **{fmt(medians.get('gw_cpu_avg_pct'))}%** | **{fmt(medians.get('stack_cpu_avg_pct'))}%**"
             + f" | **{fmt(medians.get('rps_per_stack_cpu_pct'), 2)}** | **{fmt(medians.get('gw_mem_max_mib'))} MiB** | {fmt(medians['dropped_iterations'])} | |")
    L.append("")

    extra_bullets = []
    if medians.get("net_p50_ms") is not None:
        extra_bullets.append(f"Net gateway latency (subtracting scenario 00 rig floor): **Δp50 {fmt(medians['net_p50_ms'], 2)} ms**, **Δp99 {fmt(medians.get('net_p99_ms'), 2)} ms**")
    if medians.get("stream_ttft_p99_ms") is not None:
        extra_bullets.append(
            f"SSE streaming: **TTFT p50 {fmt(medians.get('stream_ttft_p50_ms'))} ms / p99 {fmt(medians['stream_ttft_p99_ms'])} ms**, "
            f"**TPOT p50 {fmt(medians.get('stream_tpot_p50_ms'), 2)} ms / p99 {fmt(medians.get('stream_tpot_p99_ms'), 2)} ms**, "
            f"clumped responses **{fmt(medians.get('stream_clumped_responses') or 0)}**"
        )
    if medians.get("cold_start_ms") is not None:
        extra_bullets.append(
            f"Footprint: cold start **{fmt(medians['cold_start_ms'], 0)} ms**, "
            f"idle gateway memory **{fmt(medians.get('gw_idle_mem_mib'))} MiB**, "
            f"stack image **{fmt(medians.get('stack_image_mib'), 0)} MiB**"
        )
    if medians.get("accounting_loss_rate") is not None:
        extra_bullets.append(f"Usage accounting token loss vs fake-llm ground truth: **{pct(medians['accounting_loss_rate'])}**")
    if medians.get("quota_overshoot_pct") is not None:
        extra_bullets.append(f"Rate-limit quota overshoot vs configured RPM ceiling: **{pct(medians['quota_overshoot_pct'])}**")
    if medians.get("upstream_amplification") is not None:
        extra_bullets.append(f"Failover upstream amplification: **{fmt(medians['upstream_amplification'], 2)}x**")
    if extra_bullets:
        for b in extra_bullets:
            L.append(f"- {b}")
        L.append("")

    if first["steps"]:
        unit = first["plan"].get("unit")
        L.append(f"## Steps (median over repetitions; target in {unit})")
        L.append("")
        L.append(f"| step | target {unit} | achieved req/s | p99 ms |")
        L.append("|---|---|---|---|")
        for s in first["steps"]:
            n = s["step"]
            rps = medians.get("step%d_achieved_rps" % n)
            p99 = medians.get("step%d_p99_ms" % n)
            L.append(f"| {s['label']} | {fmt(s['target'])} | {fmt(rps)} | {fmt(p99)} |")
        L.append("")
        bests = [f.get("best_step_target") for f in figs]
        if first["plan"].get("find_max"):
            L.append(f"Highest level meeting the SLO per repetition: {', '.join(fmt(b) for b in bests)}; "
                     f"median **{fmt(med(bests))} {unit}**.")
        L.append("")
    text = "\n".join(L)
    open(os.path.join(run_dir, "report.md"), "w").write(text + "\n")
    json.dump({"repetitions": figs, "median": medians}, open(os.path.join(run_dir, "figures.json"), "w"),
              indent=2, sort_keys=True)
    print(text)
    return results


# --- compare ------------------------------------------------------------------

# Higher is better for these; lower is better for everything else.
HIGHER_BETTER = {"achieved_rps", "ok_rps", "best_step_target", "rps_per_stack_cpu_pct", "rps_per_gw_cpu_pct"}


def cmd_compare(a, b):
    ra = [analyse(d) for d in rep_dirs(a)]
    rb = [analyse(d) for d in rep_dirs(b)]
    fa = [figures(r) for r in ra]
    fb = [figures(r) for r in rb]
    ma = {k: med([f.get(k) for f in fa]) for f in fa for k in f}
    mb = {k: med([f.get(k) for f in fb]) for f in fb for k in f}
    sa, sb = ra[0]["meta"].get("scenario"), rb[0]["meta"].get("scenario")
    ta, tb = ra[0]["meta"].get("target", "einfachllm"), rb[0]["meta"].get("target", "einfachllm")
    pa, pb = ra[0]["meta"].get("profile"), rb[0]["meta"].get("profile")
    print(f"A (baseline):  {a}\n   {ta}: {ra[0]['meta'].get('target_version', '?')}\n   {sa}, profile {pa}, git {(ra[0]['meta'].get('git', {}).get('commit') or '?')[:12]}, {len(ra)} rep(s)")
    print(f"B (candidate): {b}\n   {tb}: {rb[0]['meta'].get('target_version', '?')}\n   {sb}, profile {pb}, git {(rb[0]['meta'].get('git', {}).get('commit') or '?')[:12]}, {len(rb)} rep(s)")
    if sa != sb:
        print(f"WARNING: different scenarios ({sa} vs {sb})")
    if pa != pb:
        print(f"WARNING: different resource profiles ({pa} vs {pb})")
    oa, ob = ra[0]["meta"].get("profile_overrides") or {}, rb[0]["meta"].get("profile_overrides") or {}
    if oa != ob:
        print(f"WARNING: different profile overrides ({oa or 'none'} vs {ob or 'none'})")
    if ta != tb:
        print(f"NOTE: comparing two systems ({ta} vs {tb}); gw_overhead_* is measured differently by each (see README)")
    if ra[0]["meta"].get("params") != rb[0]["meta"].get("params"):
        print(f"WARNING: different overrides ({ra[0]['meta'].get('params')} vs {rb[0]['meta'].get('params')})")
    print()
    keys = [k for k in sorted(set(ma) | set(mb), key=lambda k: (k.startswith("step"), k))]
    width = max(len(k) for k in keys)
    print(f"{'metric':<{width}}  {'A':>12}  {'B':>12}  {'change':>9}")
    for k in keys:
        x, y = ma.get(k), mb.get(k)
        change = ""
        if x not in (None, 0) and y is not None:
            d = (y - x) / abs(x)
            worse = d < 0 if k in HIGHER_BETTER else d > 0
            change = f"{d * 100:+.1f}%" + (" !" if worse and abs(d) >= 0.10 else "")
        print(f"{k:<{width}}  {fmt(x, 2):>12}  {fmt(y, 2):>12}  {change:>9}")
    print("\n'!' marks a change of 10% or more in the worse direction. With fewer than 3 repetitions per side,"
          " treat differences under ~10% as noise.")


def main(argv):
    if len(argv) >= 2 and argv[0] == "rep":
        cmd_rep(argv[1])
    elif len(argv) >= 2 and argv[0] == "run":
        cmd_run(argv[1])
    elif len(argv) >= 3 and argv[0] == "compare":
        cmd_compare(argv[1], argv[2])
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
