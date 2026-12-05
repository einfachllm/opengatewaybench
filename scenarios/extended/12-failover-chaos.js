// Scenario 12: upstream chaos, brownout & automatic failover resilience.
//
// Targets `fake-failover` by default (primary `fake-flaky` injecting seeded
// PRNG 10% HTTP 503 errors -> fallback `fake-fast`), verifying whether the
// gateway masks upstream 5xx faults cleanly (`http_req_failed` ~ 0%) and
// measuring retry amplification (`fake_llm.requests / http_reqs`).
// Override `-e MODEL=fake-brownout` to test tail-latency brownouts (10% 3s
// stalls) or `-e MODEL=fake-stream-drop -e STREAM=true` to test mid-stream
// TCP drops after partial SSE chunks.
//
// Knobs: RATE (req/s, default 100), DURATION (s, default 120), WARMUP (s,
// default 20), DIALECT (default chat), MODEL (default fake-failover),
// STREAM (default false), SLO_P99_MS (default 1000).

import {
  dialectRequest, GATEWAY, envInt, envStr, envBool, constantRateScenarios,
  mergeThresholds, reportThresholds, sloThresholds, completeCheckThreshold,
  summary, TREND_STATS,
} from '../lib/common.js';

const RATE = envInt('RATE', 100);
const DURATION = envInt('DURATION', 120);
const WARMUP = envInt('WARMUP', 20);
const DIALECT = envStr('DIALECT', 'chat');
const MODEL = envStr('MODEL', 'fake-failover');
const STREAM = envBool('STREAM', false);

export const options = {
  scenarios: constantRateScenarios('run', RATE, DURATION, WARMUP, 0.25),
  thresholds: mergeThresholds(
    reportThresholds('phase:main'),
    sloThresholds('phase:main', 1000),
    completeCheckThreshold('complete answer'),
  ),
  summaryTrendStats: TREND_STATS,
};

export function run() {
  dialectRequest(GATEWAY, DIALECT, MODEL, STREAM);
}

export const handleSummary = summary({
  kind: 'constant',
  unit: 'req/s',
  target: RATE,
  warmup_seconds: WARMUP,
  main_seconds: DURATION,
  dialect: DIALECT,
  model: MODEL,
  stream: STREAM,
  failover_test: true,
  default_p99_ms: 1000,
});
