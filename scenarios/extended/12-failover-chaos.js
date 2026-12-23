// Scenario 12: upstream chaos, brownout & automatic failover resilience.
//
// Targets `fake-failover` by default (primary `fake-flaky` injecting seeded
// PRNG 20% HTTP 500 errors -> fallback `fake-fast`), verifying whether the
// gateway masks upstream 5xx faults cleanly (`http_req_failed` ~ 0%) and
// measuring retry amplification (`fake_llm.requests / http_reqs`).
// Override `-e MODEL=fake-brownout` to test tail-latency brownouts (10% 3s
// stalls) or `-e MODEL=fake-stream-drop -e STREAM=true` to test mid-stream
// TCP drops after partial SSE chunks.
//
// Knobs: RATE (req/s, default 500), DURATION (s, default 60), WARMUP (s,
// default 10), DIALECT (default chat), MODEL (default fake-failover),
// STREAM (default false), SLO_P99_MS (default 1000), EXTRA_BODY (JSON object
// merged into the chat body, for a gateway whose fallback chain is a request
// field). A target without failover is skipped, not scored.

import {
  dialectRequest, chatBody, GATEWAY, envInt, envStr, envBool, constantRateScenarios,
  mergeThresholds, reportThresholds, sloThresholds, completeCheckThreshold,
  summary, TREND_STATS,
} from '../lib/common.js';

const RATE = envInt('RATE', 500);
const DURATION = envInt('DURATION', 60);
const WARMUP = envInt('WARMUP', 10);
const DIALECT = envStr('DIALECT', 'chat');
const MODEL = envStr('MODEL', 'fake-failover');
const STREAM = envBool('STREAM', false);
const EXTRA_BODY = envStr('EXTRA_BODY', '');
const BODY = EXTRA_BODY
  ? JSON.stringify(Object.assign(JSON.parse(chatBody(MODEL, STREAM)), JSON.parse(EXTRA_BODY)))
  : undefined;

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
  dialectRequest(GATEWAY, DIALECT, MODEL, STREAM, { body: BODY });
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
