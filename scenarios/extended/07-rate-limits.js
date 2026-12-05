// Scenario 07: governance rate-limit accuracy & multi-replica quota overshoot.
//
// Drives 50 req/s (3,000 req/min) for 60 s against `fake-limited`, which is
// configured with a 600 req/min ceiling on governance gateways. Both 2xx and
// HTTP 429 count as valid protocol responses (`allow429: true`), while
// tools/report.py compares `status_2xx` + `fake_llm.requests` against the
// expected budget (`expected_allowed = LIMIT_PER_MIN * DURATION / 60`) to
// quantify sliding/token-bucket accuracy and multi-worker quota overshoot.
//
// Knobs: RATE (req/s, default 50), DURATION (s, default 60), WARMUP (s,
// default 0), MODEL (default fake-limited), LIMIT_PER_MIN (default 600),
// SLO_P99_MS (default 500).

import {
  chat, GATEWAY, envInt, envStr, constantRateScenarios, mergeThresholds,
  reportThresholds, sloThresholds, completeCheckThreshold, summary, TREND_STATS,
} from '../lib/common.js';

const RATE = envInt('RATE', 50);
const DURATION = envInt('DURATION', 60);
const WARMUP = envInt('WARMUP', 0);
const MODEL = envStr('MODEL', 'fake-limited');
const LIMIT_PER_MIN = envInt('LIMIT_PER_MIN', 600);

export const options = {
  scenarios: constantRateScenarios('run', RATE, DURATION, WARMUP),
  thresholds: mergeThresholds(
    reportThresholds('phase:main'),
    sloThresholds('phase:main', 500),
    completeCheckThreshold('complete answer'),
  ),
  summaryTrendStats: TREND_STATS,
};

export function run() {
  chat(GATEWAY, MODEL, false, { allow429: true });
}

export const handleSummary = summary({
  kind: 'constant',
  unit: 'req/s',
  target: RATE,
  warmup_seconds: WARMUP,
  main_seconds: DURATION,
  dialect: 'chat',
  model: MODEL,
  stream: false,
  rate_limit_test: true,
  limit_per_min: LIMIT_PER_MIN,
  default_p99_ms: 500,
});
