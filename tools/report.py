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


def trim_aborted_plan(plan, summary):
    """Cut a ramp that stopped early down to the part that ran.

    An aborted ramp (STOP_AFTER_FAILED) has fewer steps and seconds than its plan
    says. Rates over the planned duration would be too low, and steps that never
    ran would read as failures at 0 req/s.
    """
    ran = ((summary.get("state") or {}).get("testRunDurationMs") or 0) / 1000.0
    planned = plan.get("main_seconds") or 0
    steps = plan.get("steps") or []
    if plan.get("kind") != "stepped" or not steps or not ran or ran >= planned - 1:
        return plan
    period = planned / len(steps)
    out = dict(plan)
    out["planned_steps"] = len(steps)
    out["main_seconds"] = ran
    out["steps"] = [s for i, s in enumerate(steps) if (i + 1) * period <= ran + 1]
    return out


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


def usage_audit(d, fake, scan_log=True):
    before = _load_json(os.path.join(d, "usage-before.json"), {}) or {}
    after = _load_json(os.path.join(d, "usage-after.json"), {}) or {}
    drop_warnings = 0
    log_path = os.path.join(d, "gateway.log")
    if scan_log and os.path.exists(log_path):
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
    spend = None
    if after.get("cost") is not None:
        spend = max(0.0, float(after.get("cost") or 0) - float(before.get("cost") or 0))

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
        "spend_eur": spend,
    }


def sink_capacity_audit(d, plan):
    """Align the periodic sink time series with the stepped arrival-rate windows
    (scenario 16) and report, per step, the usage queue depth at the end of the
    step's hold plus the dropped delta over that step. Identifies the first
    offered rate at which the sink stops keeping up (depth climbing) and the
    first at which it starts dropping rows.
    """
    if not plan.get("sink_capacity_test"):
        return None
    path = os.path.join(d, "sink-samples.jsonl")
    pts = []
    try:
        with open(path) as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(r.get("ts"), (int, float)):
                    pts.append(r)
    except OSError:
        return {"supported": False}
    if not pts:
        return {"supported": False}
    try:
        started = float(plan["started_epoch_ms"]) / 1000.0 + float(plan.get("warmup_seconds") or 0)
    except (KeyError, TypeError, ValueError):
        return {"supported": False}
    ramp = float(plan.get("ramp_seconds") or 0)
    steps = plan.get("steps") or []

    def at(t):
        # Last sample at or before t (queue is cumulative; nearest-prior is right).
        chosen = None
        for r in pts:
            if r["ts"] <= t:
                chosen = r
            else:
                break
        return chosen

    rows = []
    first_backlog = None
    first_drop = None
    prev_dropped = None
    # Baseline dropped (first sample) so the per-step delta is the run's growth.
    base_dropped = pts[0].get("dropped") if isinstance(pts[0].get("dropped"), (int, float)) else 0.0
    for i, st in enumerate(steps):
        hold = float(st.get("hold_seconds") or plan.get("hold_seconds") or 0)
        t_end = started + (i + 1) * (ramp + hold) - ramp  # end of this step's hold
        t_begin = started + i * (ramp + hold)
        sample = at(t_end)
        depth = sample.get("queue_depth") if sample else None
        dropped_total = sample.get("dropped") if sample else None
        dropped_delta = None
        if isinstance(dropped_total, (int, float)) and isinstance(base_dropped, (int, float)):
            dropped_delta = dropped_total - base_dropped
        target = st.get("target")
        rows.append({
            "step": i, "target": target,
            "queue_depth_end": depth,
            "dropped_delta_cum": dropped_delta,
        })
        if first_backlog is None and isinstance(depth, (int, float)) and depth >= 1000:
            first_backlog = target
        if first_drop is None and isinstance(dropped_delta, (int, float)) and dropped_delta > 0:
            first_drop = target
    return {
        "supported": True,
        "first_backlog_rate": first_backlog,
        "first_drop_rate": first_drop,
        "peak_queue_depth": max((r["queue_depth_end"] or 0) for r in rows) if rows else None,
        "steps": rows,
    }


def sink_verdict(sink, loss):
    """Classify whether a usage/accounting shortfall is real loss or just
    pre-flush queuing, using the per-replica sink metrics.

    Returns (tag, detail) where tag is one of:
      'reliable'  — sink kept up (or drained fully, ~0 dropped): trust spend.
      'queued'    — rows were queued pre-drain but the poll reached depth 0 and
                    dropped is ~0, so they flushed; loss (if any) was timing,
                    not data loss — trust the post-drain DB spend.
      'dropped'   — the run's dropped delta is material: real rows lost, spend
                    understated, budget verdict unreliable.
      'unknown'   — no sink data: fall back to the accounting loss alone.
    """
    if not sink.get("supported"):
        # No per-replica metrics: cannot separate queued from dropped.
        if isinstance(loss, (int, float)) and loss > 0.05:
            return ("unknown",
                    f"no /metrics sink data; accounting loss {pct(loss)} could be "
                    f"queued or dropped — rerun with sink scraping enabled")
        return ("reliable", None)
    dropped = sink.get("sum_dropped_delta")
    depth0 = sink.get("sum_queue_depth_at_scrape")
    drained = sink.get("drained")
    if isinstance(dropped, (int, float)) and dropped > 0:
        queued = depth0 if isinstance(depth0, (int, float)) else None
        queued_txt = (f"{fmt(queued, 0)} queued at load-stop, " if queued else "")
        drained_txt = ("drain reached 0" if drained else "drain did not finish")
        return ("dropped",
                f"sink dropped **{fmt(dropped, 0)}** usage events ({queued_txt}{drained_txt}) "
                f"— real loss, spend understated by that amount, budget verdict unreliable")
    if isinstance(depth0, (int, float)) and depth0 > 0 and drained:
        return ("queued",
                f"{fmt(depth0, 0)} events were queued at load-stop but the drain reached 0 "
                f"with **0 dropped**, so they flushed — post-drain spend is reliable")
    return ("reliable", None)


def sink_audit(d):
    """Per-replica usage-sink attribution from before/after and the drain trace.

    Answers the question a bare row-delta cannot: were the "missing" rows
    still QUEUED when usage-after was taken (sink_queue_depth > 0), DROPPED by
    the sink (sink_dropped_total), or genuinely unaccounted? This is what
    separates "99k queued" from "99k lost".
    """
    after = _load_json(os.path.join(d, "sink-after.json"), []) or []
    drain = _load_json(os.path.join(d, "sink-drain.json"), {}) or {}
    before = _load_json(os.path.join(d, "sink-before.json"), []) or []
    if not isinstance(after, list) or not after:
        return {"supported": False}
    before_by_id = {p.get("id"): p for p in before if isinstance(p, dict)} if isinstance(before, list) else {}
    per_pod = []
    sum_depth = 0
    sum_dropped_delta = 0.0
    sum_dropped_total = 0.0
    sum_stranded = 0.0
    for p in after:
        depth = p.get("usage_queue_depth")
        dropped_total = p.get("usage_dropped_total")
        stranded = p.get("stranded_spend")
        b = before_by_id.get(p.get("id"), {})
        b_dropped = b.get("usage_dropped_total")
        # dropped_total is cumulative; the run's contribution is the delta.
        delta = None
        if isinstance(dropped_total, (int, float)):
            delta = dropped_total - (b_dropped if isinstance(b_dropped, (int, float)) else 0.0)
        per_pod.append({
            "replica": p.get("replica"),
            "id": p.get("id"),
            "queue_depth": depth,
            "dropped_total_delta": delta,
            "stranded_spend": stranded,
        })
        if isinstance(depth, (int, float)):
            sum_depth += depth
        if isinstance(dropped_total, (int, float)):
            sum_dropped_total += dropped_total
        if isinstance(delta, (int, float)):
            sum_dropped_delta += delta
        if isinstance(stranded, (int, float)):
            sum_stranded += stranded
    drained = (drain.get("drained") if isinstance(drain, dict) else None)
    return {
        "supported": True,
        "replicas": len(after),
        "sum_queue_depth_at_scrape": sum_depth,
        # Depth observed right after load but BEFORE the drain poll; 0 here
        # plus a positive dropped delta means the sink kept up / rows were lost
        # outright rather than merely queued.
        "sum_dropped_total": sum_dropped_total,
        "sum_dropped_delta": sum_dropped_delta,
        "sum_stranded_spend": sum_stranded,
        "drained": drained,
        "drain_final_depth": (drain.get("final_queue_depth") if isinstance(drain, dict) else None),
        "per_pod": per_pod,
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
    plan = trim_aborted_plan(summary.get("loadtest_plan", {}), summary)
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
    res["sink"] = sink_audit(d)
    res["sink_capacity"] = sink_capacity_audit(d, plan)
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
    if target == "agentgateway":
        return "no overhead header exposed by agentgateway (stats-only metrics; columns stay empty)"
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
    if plan.get("team_budget_test"):
        # Scenario 15: one team budget across many keys. Report served, spend
        # vs the ceiling, and the overspend (the metric that says whether soft
        # in-flight holds kept the budget).
        budget = plan.get("budget_eur")
        served = m.get("status_2xx") or 0
        usage_rep = res.get("usage") or {}
        spend = usage_rep.get("spend_eur") if usage_rep.get("supported") else None
        if spend is None:
            spend = served * (plan.get("cost_per_req_eur") or 0)
        if budget is not None:
            loss = usage_rep.get("accounting_loss_rate")
            tag, detail = sink_verdict(res.get("sink") or {}, loss)
            note = ""
            if tag == "dropped":
                note = " — **UNRELIABLE (dropped)**"
            elif tag == "queued":
                note = " (queued rows drained; reliable)"
            elif tag == "unknown" and (isinstance(loss, (int, float)) and loss > 0.05):
                note = " — **UNRELIABLE (unattributed loss)**"
            L.append(f"| budget (team) | {budget} EUR; served {fmt(served, 0)}, "
                     f"DB spend **{fmt(spend, 6)} EUR** |")
            L.append(f"| budget overspend | **{fmt(spend - budget, 6)} EUR** "
                     f"({pct((spend - budget) / budget if budget else None)}){note} |")
        L.append(f"| 429 budget `insufficient_quota` | {fmt(plan.get('budget_429'), 0)} |")
    if plan.get("budget_test"):
        # Scenario 14: both a money budget and an rpm ceiling apply. Report the
        # split of 429s by cause so it's clear which ceiling dominated, and the
        # spend ceiling re-derived from tokens x price vs what was actually
        # served (soft-budget leak check).
        q = plan.get("budget_429")
        r = plan.get("ratelimit_429")
        L.append(f"| 429 by cause | budget `insufficient_quota` {fmt(q, 0)} / "
                 f"rate `rate_limit_exceeded` {fmt(r, 0)} |")
        if plan.get("budget_eur") is not None:
            cost = m.get("cost_per_2xx")
            served_cost = (m["status_2xx"] * cost) if cost else None
            L.append(f"| budget ceiling | {plan['budget_eur']} EUR; served cost ≈ "
                     f"{fmt(served_cost, 6) if served_cost is not None else 'n/a'} EUR "
                     f"({fmt(m.get('cost_per_2xx'), 6)} EUR/req) |")
    if plan.get("limit_per_min") and not plan.get("budget_test"):
        # Scenario 07's rate-limit accuracy check. Scenario 14 (budget_test)
        # offers above the cap on purpose, so its overshoot is not meaningful
        # there; it reports the 429-by-cause split instead (see below).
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
        sink = res.get("sink") or {}
        if sink.get("supported"):
            L.append("### Usage sink, per replica (queued vs dropped vs absent)")
            L.append("")
            L.append("Depth is sampled the instant load stopped (pre-drain); dropped is the "
                     "run's delta of `einfachllm_sink_dropped_total`. Queued rows flush during "
                     "the drain poll, so only dropped/absent rows are true loss.")
            L.append("")
            L.append("| replica | queue depth (pre-drain) | dropped (run delta) | stranded spend |")
            L.append("|---|---|---|---|")
            for p in sink.get("per_pod", []):
                L.append(f"| {p.get('replica')} | {fmt(p.get('queue_depth'))} | "
                         f"{fmt(p.get('dropped_total_delta'))} | {fmt(p.get('stranded_spend'), 6)} |")
            L.append(f"| **sum** | **{fmt(sink.get('sum_queue_depth_at_scrape'))}** | "
                     f"**{fmt(sink.get('sum_dropped_delta'))}** | "
                     f"**{fmt(sink.get('sum_stranded_spend'), 6)}** |")
            drain = sink.get("drain") or {}
            if drain:
                L.append("")
                L.append(f"Drain: {'reached 0' if sink.get('drained') else 'timed out'} "
                         f"(final depth {fmt(sink.get('drain_final_depth'))}).")
            L.append("")

    cap = res.get("sink_capacity") or {}
    if cap.get("supported"):
        L.append("## Usage-sink capacity by step (where the sink falls behind)")
        L.append("")
        L.append("Queue depth is the summed usage backlog across replicas at the end of each "
                 "step's hold; dropped is cumulative for the run at that point. The sink is "
                 "keeping up while depth stays ~flat; it is falling behind once depth climbs.")
        L.append("")
        if cap.get("first_backlog_rate") is not None:
            L.append(f"- First rate where the queue exceeded 1,000: **{fmt(cap['first_backlog_rate'])} req/s**")
        else:
            L.append("- Queue never exceeded 1,000 in this sweep — the sink kept up throughout.")
        if cap.get("first_drop_rate") is not None:
            L.append(f"- First rate where rows started dropping: **{fmt(cap['first_drop_rate'])} req/s**")
        if cap.get("peak_queue_depth") is not None:
            L.append(f"- Peak queue depth at a step end: **{fmt(cap['peak_queue_depth'])}**")
        L.append("")
        L.append("| step | offered req/s | queue depth (step end) | dropped (cumulative) |")
        L.append("|---|---|---|---|")
        for r in cap.get("steps", []):
            L.append(f"| {r['step']} | {fmt(r['target'])} | {fmt(r['queue_depth_end'])} | "
                     f"{fmt(r['dropped_delta_cum'])} |")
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
    if plan.get("limit_per_min") and not plan.get("budget_test"):
        exp_allowed = plan["limit_per_min"] * ((plan.get("main_seconds") or 60) / 60.0)
        if exp_allowed > 0:
            f["quota_overshoot_pct"] = (m["status_2xx"] - exp_allowed) / exp_allowed
    if plan.get("budget_test"):
        f["budget_429"] = plan.get("budget_429")
        f["ratelimit_429"] = plan.get("ratelimit_429")
    if plan.get("team_budget_test"):
        f["budget_429"] = plan.get("budget_429")
        budget = plan.get("budget_eur")
        if budget:
            # Prefer the DB-recorded spend (exact, model-independent); fall
            # back to served x cost/req only when the target reported no cost.
            spend = (usage.get("spend_eur")
                     if (usage.get("supported") and usage.get("spend_eur") is not None)
                     else (m.get("status_2xx") or 0) * (plan.get("cost_per_req_eur") or 0))
            f["budget_eur"] = budget
            f["budget_spend_eur"] = spend
            f["budget_overspend_eur"] = spend - budget
            f["budget_overspend_pct"] = (spend - budget) / budget * 100 if budget else None
    sink = res.get("sink") or {}
    if sink.get("supported"):
        f["sink_queue_depth"] = sink.get("sum_queue_depth_at_scrape")
        f["sink_dropped_delta"] = sink.get("sum_dropped_delta")
        f["sink_stranded_spend"] = sink.get("sum_stranded_spend")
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
        # A ramp's thresholds always pass; its result is the best step below.
        slo = ("n/a (ramp)" if r["plan"].get("kind") == "stepped"
               else "pass" if r["meta"].get("thresholds_passed") else "miss")
        cells = [pct(f[k]) if k == "error_rate" else fmt(f[k], 2 if "gw_" in k else 1) for k, _ in KEYS]
        L.append(f"| {os.path.basename(r['dir'])} | " + " | ".join(cells)
                 + f" | {fmt(f.get('gw_cpu_avg_pct'))}% | {fmt(f.get('stack_cpu_avg_pct'))}%"
                 + f" | {fmt(f.get('rps_per_stack_cpu_pct'), 2)} | {fmt(f.get('gw_mem_max_mib'))} MiB | {fmt(f['dropped_iterations'])}"
                 + f" | {slo} |")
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
    if medians.get("budget_overspend_eur") is not None:
        loss = medians.get("accounting_loss_rate")
        # Use the per-replica sink metrics to decide whether the shortfall was
        # real data loss (dropped) or just pre-flush queuing (drained 0). Only
        # the dropped case makes the budget verdict a lie.
        agg_dropped = med([ (r.get("sink") or {}).get("sum_dropped_delta") for r in results])
        agg_depth = med([ (r.get("sink") or {}).get("sum_queue_depth_at_scrape") for r in results])
        agg_drained = all((r.get("sink") or {}).get("drained") for r in results) if any((r.get("sink") or {}).get("supported") for r in results) else None
        head = f"Team budget **{fmt(medians.get('budget_eur'), 2)} EUR**: DB spend **{fmt(medians.get('budget_spend_eur'), 6)} EUR**, overspend **{fmt(medians.get('budget_overspend_eur'), 6)} EUR** ({fmt(medians.get('budget_overspend_pct'), 2)}%); budget 429s **{fmt(medians.get('budget_429'), 0)}**"
        if isinstance(agg_dropped, (int, float)) and agg_dropped > 0:
            queued = f"{fmt(agg_depth, 0)} were queued at load-stop" if isinstance(agg_depth, (int, float)) else "queue depth unknown"
            # The spend itself comes from drained rows and is the real spend up
            # to the dropped share. If that already exceeds the ceiling, the
            # budget plainly failed; the lost rows only push it further.
            over = medians.get("budget_overspend_eur")
            stranded = med([ (r.get("sink") or {}).get("sum_stranded_spend") for r in results])
            if isinstance(over, (int, float)) and over > 0:
                extra_bullets.append(
                    head + f". Sink: {queued}, **{fmt(agg_dropped, 0)} dropped** "
                    f"(~{fmt(stranded, 4)} EUR stranded). The drained ledger already shows "
                    f"the ceiling exceeded; the dropped share only makes real spend higher "
                    f"— the budget did NOT hold.")
            else:
                extra_bullets.append(
                    head + f". **UNRELIABLE**: {queued}, **{fmt(agg_dropped, 0)} dropped** — "
                    f"spend understated by the dropped share, budget verdict untrustworthy.")
        elif agg_drained and isinstance(agg_depth, (int, float)) and agg_depth > 0:
            extra_bullets.append(
                head + f". {fmt(agg_depth, 0)} rows were queued at load-stop but drained "
                f"to 0 with no drops — this is a sink-throughput backlog, not loss; "
                f"post-drain spend is reliable.")
        elif isinstance(loss, (int, float)) and loss > 0.05:
            extra_bullets.append(
                head + f". **UNATTRIBUTED loss {pct(loss)}** (no sink metrics): rerun with "
                f"sink scraping to separate queued from dropped.")
        else:
            extra_bullets.append(head)
    if medians.get("ratelimit_429") is not None:
        # Scenario 14 (budget + rpm together): report the split. Team-budget
        # (15) has no rpm ceiling, so its own bullet above already says all it
        # needs to.
        extra_bullets.append(
            f"429 by cause: budget **`insufficient_quota` {fmt(medians.get('budget_429'), 0)}** / "
            f"rate **`rate_limit_exceeded` {fmt(medians.get('ratelimit_429'), 0)}** — "
            f"both ceilings tripped in one run")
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
