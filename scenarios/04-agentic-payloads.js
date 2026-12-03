// Scenario 04: agentic large-context & tool-schema payload stress.
//
// Sends 64 KiB multi-turn agentic conversations carrying 24 structured JSON
// Schema `tools` definitions against `fake-tools` (which returns structured
// `tool_calls`). Exposes JSON DOM deserialization/re-serialization overhead,
// schema validation, synchronous tokenizer (`tiktoken`) stalls, and GC tail
// latency (`p99` / `p99.9`).
//
// Knobs: RATE (req/s, default 50), DURATION (s, default 120), WARMUP (s,
// default 20), PAYLOAD_BYTES (default 65536), TOOL_COUNT (default 24),
// MODEL (default fake-tools), STREAM (default false), SLO_P99_MS (default 500).

import {
  chat, GATEWAY, buildAgenticBody, envInt, envStr, envBool,
  constantRateScenarios, mergeThresholds, reportThresholds, sloThresholds,
  completeCheckThreshold, summary, TREND_STATS,
} from './lib/common.js';

const RATE = envInt('RATE', 50);
const DURATION = envInt('DURATION', 120);
const WARMUP = envInt('WARMUP', 20);
const PAYLOAD_BYTES = envInt('PAYLOAD_BYTES', 65536);
const TOOL_COUNT = envInt('TOOL_COUNT', 24);
const MODEL = envStr('MODEL', 'fake-tools');
const STREAM = envBool('STREAM', false);

const AGENTIC_BODY = buildAgenticBody(MODEL, STREAM, PAYLOAD_BYTES, TOOL_COUNT);

export const options = {
  scenarios: constantRateScenarios('run', RATE, DURATION, WARMUP, 0.25),
  thresholds: mergeThresholds(
    reportThresholds('phase:main'),
    sloThresholds('phase:main', 500),
    completeCheckThreshold('complete answer'),
  ),
  summaryTrendStats: TREND_STATS,
};

export function run() {
  chat(GATEWAY, MODEL, STREAM, { body: AGENTIC_BODY });
}

export const handleSummary = summary({
  kind: 'constant',
  unit: 'req/s',
  target: RATE,
  warmup_seconds: WARMUP,
  main_seconds: DURATION,
  dialect: 'chat',
  model: MODEL,
  stream: STREAM,
  payload_bytes: AGENTIC_BODY.length,
  tool_count: TOOL_COUNT,
  default_p99_ms: 500,
});
