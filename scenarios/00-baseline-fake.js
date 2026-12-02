// Scenario 00: the harness floor, with the fake LLM answering directly.
//
// Run this against the `baseline` target (or with BASELINE_URL pointing at the
// fake) to measure Docker loopback, the k6 HTTP client, and fake-llm. Subtract
// the p50/p99 from a gateway run to read net gateway latency. It is not a
// gateway score and `suite` deliberately does not run it per target.
//
// Knobs: RATE (req/s, default 200), DURATION (s, default 120), WARMUP (s,
// default 30), MODEL (default fake-fast), STREAM (default false),
// PROMPT_BYTES, MAX_TOKENS, MAX_VUS, SLO_P99_MS (default 200),
// SLO_ERROR_RATE, BASELINE_URL (default GATEWAY_URL).

import {
  chat, GATEWAY, envInt, envStr, envBool, constantRateScenarios,
  mergeThresholds, reportThresholds, sloThresholds, summary, TREND_STATS,
} from './lib/common.js';

const RATE = envInt('RATE', 200);
const DURATION = envInt('DURATION', 120);
const WARMUP = envInt('WARMUP', 30);
const MODEL = envStr('MODEL', 'fake-fast');
const STREAM = envBool('STREAM', false);
const BASE = envStr('BASELINE_URL', GATEWAY);
const STARTED_EPOCH_MS = Date.now();

export const options = {
  scenarios: constantRateScenarios('run', RATE, DURATION, WARMUP),
  thresholds: mergeThresholds(reportThresholds('phase:main'), sloThresholds('phase:main', 200)),
  summaryTrendStats: TREND_STATS,
};

export function run() {
  chat(BASE, MODEL, STREAM);
}

export const handleSummary = summary({
  kind: 'constant',
  unit: 'req/s',
  target: RATE,
  main_seconds: DURATION,
  warmup_seconds: WARMUP,
  started_epoch_ms: STARTED_EPOCH_MS,
  model: MODEL,
  stream: STREAM,
  default_p99_ms: 200,
});
