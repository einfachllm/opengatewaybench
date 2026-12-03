#!/usr/bin/env python3
"""A native (Rust `oha`) load generator for the rig, producing k6-shaped summaries.

The k6 scenarios are the reference: their `handleSummary` writes the data
tools/report.py reads. k6's JS runtime costs ~0.16 core per 1k req/s, which
caps a 20-core box at ~25k req/s before the gateway is anywhere near its
limit. This driver runs `oha` (Rust, ~0.03 core per 1k req/s) instead and
synthesises the same summary.json, so reports, figures, charts and the
index work unchanged.

    native_gen.py --scenario 03-ramp-to-break.js --dir results/<...>/r1
                  --compose "<cmd>" [--key K] [-e KEY=VALUE ...]

Supported constant-rate and stepped-rate scenarios:

    00-baseline-fake        constant rate, straight at fake-llm
    01-chat-nonstream       constant rate, OpenAI chat completions
    02-chat-stream          constant rate, OpenAI chat SSE stream
    03-ramp-to-break        stepped arrival-rate capacity sweep
    04-agentic-payloads     constant rate, 64 KiB + 24 JSON Schema tools
    05-soak                 constant rate, split into SLICES hold windows
    08-messages-nonstream   constant rate, Anthropic /v1/messages
    09-messages-stream      constant rate, Anthropic /v1/messages SSE stream
    10-responses-nonstream  constant rate, OpenAI /v1/responses
    11-responses-stream     constant rate, OpenAI /v1/responses SSE stream

Scenarios requiring per-iteration Zipfian key rotation, HTTP 429 budget
semantics, or fault assertions (`06`, `07`, `12`) use k6.
"""

import argparse
import json
import math
import os
import shlex
import subprocess
import sys
import time


def env_int(env, name, dflt):
    v = env.get(name)
    return int(v) if v not in (None, "") else dflt


def env_float(env, name, dflt):
    v = env.get(name)
    return float(v) if v not in (None, "") else dflt


def env_bool(env, name, dflt):
    v = env.get(name)
    if v in (None, ""):
        return dflt
    return v in ("1", "true", "True", "yes")


def make_prompt(prompt_bytes):
    return ("lorem ipsum dolor sit amet " * math.ceil(prompt_bytes / 27))[:prompt_bytes]


def chat_body(model, stream, prompt_bytes, max_tokens):
    body = {
        "model": model,
        "stream": stream,
        "max_tokens": max_tokens,
        "messages": [
            {"role": "system", "content": "You are a load-test target."},
            {"role": "user", "content": make_prompt(prompt_bytes)},
        ],
    }
    if stream:
        body["stream_options"] = {"include_usage": True}
    return json.dumps(body)


def messages_body(model, stream, prompt_bytes, max_tokens):
    return json.dumps({
        "model": model,
        "stream": stream,
        "max_tokens": max_tokens,
        "system": "You are a load-test target.",
        "messages": [{"role": "user", "content": make_prompt(prompt_bytes)}],
    })


def responses_body(model, stream, prompt_bytes, max_tokens):
    return json.dumps({
        "model": model,
        "stream": stream,
        "max_output_tokens": max_tokens,
        "instructions": "You are a load-test target.",
        "input": make_prompt(prompt_bytes),
    })


def agentic_body(model, stream, target_bytes, tool_count, max_tokens):
    tools = []
    for i in range(tool_count):
        tools.append({
            "type": "function",
            "function": {
                "name": f"workspace_tool_{i:02d}",
                "description": f"Execute structured domain operation #{i} with schema validation, filtering, pagination, and audit metadata.",
                "parameters": {
                    "type": "object",
                    "additionalProperties": False,
                    "required": ["query", "limit"],
                    "properties": {
                        "query": {"type": "string", "description": "Primary search or execution expression for the tool."},
                        "limit": {"type": "integer", "minimum": 1, "maximum": 100, "default": 10},
                        "filters": {
                            "type": "object",
                            "properties": {
                                "region": {"type": "string", "enum": ["eu-central", "us-east", "ap-northeast"]},
                                "include_archived": {"type": "boolean", "default": False},
                                "tags": {"type": "array", "items": {"type": "string"}},
                            },
                        },
                    },
                },
            },
        })
    messages = [{
        "role": "system",
        "content": "You are an autonomous software engineering agent operating over a multi-service repository with strict tool schemas.",
    }]
    draft = json.dumps({"model": model, "stream": stream, "max_tokens": max_tokens, "tools": tools, "messages": messages})
    remaining = max(512, target_bytes - len(draft))
    turns = 8
    per_turn = max(64, remaining // turns - 48)
    chunk = ("const status = await service.verifyIntegrity(context, payload); " * math.ceil(per_turn / 64))[:per_turn]
    for t in range(turns):
        messages.append({
            "role": "user" if t % 2 == 0 else "assistant",
            "content": f"[turn {t + 1}] {chunk}",
        })
    messages.append({"role": "user", "content": "Run workspace_tool_00 to verify the benchmark state."})
    body = {"model": model, "stream": stream, "max_tokens": max_tokens, "tools": tools, "messages": messages}
    if stream:
        body["stream_options"] = {"include_usage": True}
    return json.dumps(body)


def resolve_dialect_and_stream(scenario, env):
    default_stream = scenario in ("02", "09", "11")
    stream = env_bool(env, "STREAM", default_stream)
    if scenario in ("08", "09"):
        dialect = "messages"
    elif scenario in ("10", "11"):
        dialect = "responses"
    elif scenario == "00":
        dialect = env.get("DIALECT") or "chat"
    else:
        dialect = "chat"
    return dialect, stream


def plan(scenario, env, model, dialect, stream):
    """(kind, main_seconds, steps, target) - mirrors scenarios/*.js defaults."""
    is_paced = model in ("fake-realistic", "fake-slow")
    if scenario == "00":
        default_p99 = 100
    elif scenario == "03":
        default_p99 = 25
    elif stream and is_paced:
        default_p99 = 3500
    else:
        default_p99 = 500

    slo = {
        "p99_ms": env_int(env, "SLO_P99_MS", default_p99),
        "error_rate": env_float(env, "SLO_ERROR_RATE", 0.01),
    }
    if scenario in ("00", "01", "02", "08", "09", "10", "11"):
        rate = env_int(env, "RATE", 200)
        duration = env_int(env, "DURATION", 120)
        warmup = env_int(env, "WARMUP", 30)
        target = "fake-llm" if scenario == "00" else "gateway"
        return {
            "kind": "constant", "unit": "req/s", "target": rate,
            "main_seconds": duration, "warmup_seconds": warmup,
            "dialect": dialect, "model": model, "stream": stream,
            "baseline": scenario == "00",
            "steps": [], "slo": slo, "url_target": target,
        }
    if scenario == "04":
        rate = env_int(env, "RATE", 50)
        duration = env_int(env, "DURATION", 120)
        warmup = env_int(env, "WARMUP", 20)
        return {
            "kind": "constant", "unit": "req/s", "target": rate,
            "main_seconds": duration, "warmup_seconds": warmup,
            "dialect": dialect, "model": model, "stream": stream,
            "steps": [], "slo": slo, "url_target": "gateway",
        }
    if scenario == "03":
        start = env_int(env, "START_RATE", 100)
        step = env_int(env, "STEP_RATE", 100)
        count = env_int(env, "STEPS", 10)
        hold = env_int(env, "HOLD", 60)
        steps = [{"step": i, "label": f"{start + i * step} rps", "target": start + i * step, "hold_seconds": hold}
                 for i in range(count)]
        return {
            "kind": "stepped", "unit": "req/s", "target": None,
            "main_seconds": count * hold, "warmup_seconds": 0,
            "dialect": dialect, "model": model, "stream": stream,
            "steps": steps, "find_max": True, "slo": slo, "url_target": "gateway",
        }
    if scenario == "05":
        rate = env_int(env, "RATE", 100)
        duration = env_int(env, "DURATION", 3600)
        slices = max(1, env_int(env, "SLICES", 6))
        per = max(1, duration // slices)
        steps = [{"step": i, "label": f"slice {i + 1}/{slices}", "target": rate, "hold_seconds": per}
                 for i in range(slices)]
        return {
            "kind": "soak", "unit": "req/s", "target": rate,
            "main_seconds": duration, "warmup_seconds": env_int(env, "WARMUP", 30),
            "dialect": dialect, "model": model, "stream": stream,
            "steps": steps, "find_max": False, "slo": slo, "url_target": "gateway",
        }
    raise SystemExit("native generator: scenario %s is not supported (use k6)" % scenario)


def connections_for(rate, p99_ms):
    """Concurrent connections for an open-loop rate at a known p99."""
    return max(64, min(20000, int(math.ceil(rate * max(p99_ms, 1.0) / 1000.0 * 1.5))))


def run_oha(compose, url, key, body, seconds, rate, conns, dialect="chat", extra_headers=None):
    args = shlex.split(compose) + [
        "run", "--rm", "-T", "gen", "-z", "%ds" % seconds, "-q", str(rate),
        "-c", str(conns), "-t", "120s", "--no-tui", "--output-format", "json",
        "-m", "POST", "-T", "application/json",
    ]
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
        if dialect == "messages":
            headers["x-api-key"] = key
    if dialect == "messages":
        headers["anthropic-version"] = "2023-06-01"
    headers.update(extra_headers or {})
    for name, value in headers.items():
        args += ["-H", "%s: %s" % (name, value)]
    args += ["-d", body, url]
    proc = subprocess.run(args, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stderr.strip() + "\n")
        raise SystemExit("native generator: oha failed (exit %d)" % proc.returncode)
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError:
        sys.stderr.write(proc.stdout[:2000] + "\n" + proc.stderr[:2000] + "\n")
        raise SystemExit("native generator: oha produced no JSON")


def windows(doc):
    """Turn one oha result into ({http_req_duration, counts}, seconds, dropped)."""
    s, p = doc["summary"], doc["latencyPercentiles"]
    total = s.get("total") or 1.0
    codes = doc.get("statusCodeDistribution", {})
    ok = sum(v for k, v in codes.items() if 200 <= int(k) < 300)
    fivexx = sum(v for k, v in codes.items() if 500 <= int(k) < 600)
    fourxx = sum(v for k, v in codes.items() if 400 <= int(k) < 500 and int(k) != 429)
    net = sum(v for k, v in doc.get("errorDistribution", {}).items()
              if "deadline" not in k.lower())
    dropped = sum(v for k, v in doc.get("errorDistribution", {}).items()
                  if "deadline" in k.lower())
    count = sum(codes.values()) + net
    duration = {
        "count": count,
        "avg": s["average"] * 1000,
        "min": s["fastest"] * 1000,
        "med": p["p50"] * 1000,
        "max": s["slowest"] * 1000,
        "p(90)": p["p90"] * 1000,
        "p(95)": p["p95"] * 1000,
        "p(99)": p["p99"] * 1000,
    }
    if "p99.9" in p and p["p99.9"] is not None:
        duration["p(99.9)"] = p["p99.9"] * 1000
    counts = {
        "http_reqs": {"count": count, "rate": s["requestsPerSec"]},
        "http_req_failed": {"rate": (count - ok) / count if count else 0.0,
                            "passes": ok, "fails": count - ok},
        "status_2xx": {"count": ok},
        "status_429": {"count": codes.get("429", 0)},
        "status_4xx_other": {"count": fourxx},
        "status_5xx": {"count": fivexx},
        "status_network_error": {"count": net},
    }
    histogram = doc.get("histogram") or {}
    return duration, counts, total, dropped, ok, count, histogram


def assemble(tags, duration, counts):
    """Add one measured window to the summary under k6's tagged metric names."""
    def key(base):
        if not tags:
            return base
        return "%s{%s}" % (base, ",".join("%s:%s" % kv for kv in tags.items()))

    out = {}
    out[key("http_req_duration")] = {"type": "trend", "values": duration}
    out[key("http_req_waiting")] = {"type": "trend", "values": dict(duration)}
    for base, values in counts.items():
        out[key(base)] = {"type": "rate" if base == "http_req_failed" else "counter",
                          "values": values}
    return out


def _hist_percentile_ms(merged_hist, q):
    if not merged_hist:
        return None
    bins = sorted((float(sec), int(cnt)) for sec, cnt in merged_hist.items() if int(cnt) > 0)
    total = sum(c for _, c in bins)
    if total <= 0:
        return None
    target = total * q
    acc = 0
    for sec, cnt in bins:
        acc += cnt
        if acc >= target:
            return sec * 1000.0
    return bins[-1][0] * 1000.0


def aggregate(records, seconds):
    """One k6-shaped metric set for a group of windows."""
    count = sum(r["count"] for r in records)
    ok = sum(r["ok"] for r in records)
    fails = count - ok
    counts = {
        "http_reqs": {"count": count, "rate": count / seconds if seconds else 0.0},
        "http_req_failed": {"rate": fails / count if count else 0.0, "passes": ok, "fails": fails},
        "status_2xx": {"count": ok},
        "status_429": {"count": sum(r["counts"]["status_429"]["count"] for r in records)},
        "status_4xx_other": {"count": sum(r["counts"]["status_4xx_other"]["count"] for r in records)},
        "status_5xx": {"count": sum(r["counts"]["status_5xx"]["count"] for r in records)},
        "status_network_error": {"count": sum(r["counts"]["status_network_error"]["count"] for r in records)},
    }
    durs = [r["duration"] for r in records]
    duration = {
        "count": count,
        "avg": (sum(d["avg"] * r["count"] for d, r in zip(durs, records)) / count
                if count else 0.0),
        "min": min(d["min"] for d in durs),
        "max": max(d["max"] for d in durs),
    }
    if len(durs) == 1:
        for k in ("med", "p(90)", "p(95)", "p(99)", "p(99.9)"):
            if k in durs[0]:
                duration[k] = durs[0][k]
    else:
        merged_hist = {}
        for r in records:
            for sec, cnt in (r.get("histogram") or {}).items():
                merged_hist[sec] = merged_hist.get(sec, 0) + int(cnt)
        if merged_hist:
            duration["med"] = _hist_percentile_ms(merged_hist, 0.50)
            duration["p(90)"] = _hist_percentile_ms(merged_hist, 0.90)
            duration["p(95)"] = _hist_percentile_ms(merged_hist, 0.95)
            duration["p(99)"] = _hist_percentile_ms(merged_hist, 0.99)
    return duration, counts


def parse_json_env(env, name):
    if not env.get(name):
        return {}
    try:
        return json.loads(env[name])
    except json.JSONDecodeError as err:
        raise SystemExit(f"native generator: {name} must be a JSON object: {err}")


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", required=True)
    ap.add_argument("--dir", required=True)
    ap.add_argument("--compose", required=True, help="docker compose ... --profile tools")
    ap.add_argument("--key", default="")
    ap.add_argument("--model", default=None)
    ap.add_argument("-e", dest="overrides", action="append", default=[])
    args = ap.parse_args(argv)

    env = {}
    for kv in args.overrides:
        k, _, v = kv.partition("=")
        env[k] = v

    scenario = args.scenario[:2]
    dialect, stream = resolve_dialect_and_stream(scenario, env)
    default_model = "fake-tools" if scenario == "04" else "fake-fast"
    model = args.model or env.get("MODEL") or default_model
    p = plan(scenario, env, model, dialect, stream)

    extra_headers = dict(parse_json_env(env, "EXTRA_HEADERS"))
    if dialect == "messages":
        extra_headers.update(parse_json_env(env, "MESSAGES_EXTRA_HEADERS"))
        path_suffix = env.get("MESSAGES_PATH") or "/v1/messages"
    elif dialect == "responses":
        extra_headers.update(parse_json_env(env, "RESPONSES_EXTRA_HEADERS"))
        path_suffix = env.get("RESPONSES_PATH") or "/v1/responses"
    else:
        path_suffix = env.get("CHAT_PATH") or "/v1/chat/completions"

    prompt_bytes = env_int(env, "PROMPT_BYTES", 512)
    max_tokens = env_int(env, "MAX_TOKENS", 256)
    if scenario == "04":
        body = agentic_body(
            model, stream,
            env_int(env, "PAYLOAD_BYTES", 65536),
            env_int(env, "TOOL_COUNT", 24),
            max_tokens,
        )
        p["payload_bytes"] = len(body)
    elif dialect == "messages":
        body = messages_body(model, stream, prompt_bytes, max_tokens)
    elif dialect == "responses":
        body = responses_body(model, stream, prompt_bytes, max_tokens)
    else:
        body = chat_body(model, stream, prompt_bytes, max_tokens)

    base = ("http://fake-llm:9000" if p["url_target"] == "fake-llm"
            else env.get("GATEWAY_URL") or "http://gateway:8000")
    url = base + path_suffix
    p["endpoint"] = path_suffix

    os.makedirs(args.dir, exist_ok=True)
    summary = {"metrics": {}, "root_group": {"checks": []}, "loadtest_plan": p}

    windows_plan = []
    if p["kind"] == "constant":
        if p["warmup_seconds"]:
            windows_plan.append(({"phase": "warmup"}, p["warmup_seconds"], p["target"]))
        windows_plan.append(({"phase": "main"}, p["main_seconds"], p["target"]))
    else:
        if p["warmup_seconds"]:
            windows_plan.append(({"phase": "warmup"}, p["warmup_seconds"], p["target"]))
        for st in p["steps"]:
            windows_plan.append(({"step": str(st["step"]), "stage": "hold"},
                                 int(st["hold_seconds"]), st["target"]))

    key = "" if p["url_target"] == "fake-llm" else args.key
    probe_rate = min(50, max(1, windows_plan[0][2]))
    probe = run_oha(args.compose, url, key, body, 3, probe_rate, 16, dialect, extra_headers)
    _, _, probe_total, _, _, probe_count, _ = windows(probe)
    p99 = probe["latencyPercentiles"]["p99"] * 1000
    print("probe: %d req/s at %d target, p99 %.0f ms -> %s connections for the first window" % (
        probe_count / probe_total, probe_rate, p99, connections_for(windows_plan[0][2], p99)))

    records = []
    p["started_epoch_ms"] = int(time.time() * 1000)
    for tags, seconds, rate in windows_plan:
        conns = connections_for(rate, p99)
        doc = run_oha(args.compose, url, key, body, seconds, rate, conns, dialect, extra_headers)
        duration, counts, total, dropped, ok, count, hist = windows(doc)
        tries = 0
        while count / total < 0.90 * rate and tries < 2:
            tries += 1
            p99 = duration["p(99)"]
            conns = connections_for(rate, p99 * 2)
            print("  retry with %d connections (achieved %.0f of %d req/s)" % (conns, count / total, rate))
            doc = run_oha(args.compose, url, key, body, seconds, rate, conns, dialect, extra_headers)
            duration, counts, total, dropped, ok, count, hist = windows(doc)
        print("%-28s %7.0f req/s  p99 %8.1f ms  %d ok / %d" % (
            ",".join("%s=%s" % kv for kv in tags.items()), count / total, duration["p(99)"], ok, count))
        rec = {"tags": tags, "duration": duration, "counts": counts,
               "seconds": total, "dropped": dropped, "ok": ok, "count": count,
               "histogram": hist}
        records.append(rec)
        summary["metrics"].update(assemble(tags, duration, counts))

    main_records = [r for r in records if r["tags"].get("phase") != "warmup"]
    main_duration, main_counts = aggregate(main_records, p["main_seconds"])
    summary["metrics"].update(assemble({"phase": "main"}, main_duration, main_counts))
    summary["metrics"]["dropped_iterations"] = {
        "type": "counter", "values": {"count": sum(r["dropped"] for r in records)}}
    summary["metrics"]["vus_max"] = {
        "type": "gauge", "values": {"value": max(64, int(max(w[2] for w in windows_plan) * 0.10))}}
    ok = sum(r["ok"] for r in main_records)
    count = sum(r["count"] for r in main_records)
    summary["root_group"]["checks"] = [
        {"name": "status is 2xx", "passes": ok, "fails": count - ok},
    ]

    slo_ok = (
        count > 0
        and main_counts["http_req_failed"]["rate"] <= p["slo"]["error_rate"]
        and (main_duration.get("p(99)") is None or main_duration["p(99)"] <= p["slo"]["p99_ms"])
    )
    path = os.path.join(args.dir, "summary.json")
    with open(path, "w") as fh:
        json.dump(summary, fh, indent=2, sort_keys=True)
    print("\n==== native generator summary (all phases; see report.md) ====")
    print("requests: %d in %.0f s, dropped: %d" % (
        sum(r["count"] for r in records), sum(r["seconds"] for r in records),
        sum(r["dropped"] for r in records)))
    print("summary: %s" % path)
    if p["kind"] == "constant" and not slo_ok:
        return 99
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
