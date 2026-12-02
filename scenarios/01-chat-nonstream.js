// Scenario 01: non-streamed chat completions at a constant rate.
//
// Raw gateway throughput and overhead on short answers from the fast profile:
// auth, admission, routing, relay and usage accounting per request.
//
// Knobs: RATE (req/s, default 200), DURATION (s, default 120), WARMUP (s,
// default 30), MODEL (default fake-fast), STREAM (default false),
// PROMPT_BYTES, MAX_VUS, SLO_P99_MS (default 500), SLO_ERROR_RATE.

import {
  chat, GATEWAY, envInt, envFloat, envStr, envBool, constantRateScenarios,
  mergeThresholds, reportThresholds, sloThresholds, summary, TREND_STATS,
} from './lib/common.js';

const RATE = envInt('RATE', 200);
const DURATION = envInt('DURATION', 120);
const WARMUP = envInt('WARMUP', 30);
const MODEL = envStr('MODEL', 'fake-fast');
const STREAM = envBool('STREAM', false);
// `complete answer` also fails for a non-2xx response, so its pass rate is
// bounded by the configured HTTP error budget, not by a separate fixed 99%.
const COMPLETE_RATE = 1 - envFloat('SLO_ERROR_RATE', 0.01);
// k6 initialises the module after the generator container is ready; the
// driver's own started_utc is earlier (compose run + container startup).
const STARTED_EPOCH_MS = Date.now();

export const options = {
  scenarios: constantRateScenarios('run', RATE, DURATION, WARMUP),
  thresholds: mergeThresholds(
    reportThresholds('phase:main'),
    sloThresholds('phase:main', 500),
    // Checks do not fail a k6 run by themselves; make a 200 response with an
    // incomplete body a SLO failure in the measured phase.
    { 'checks{check:"complete answer",phase:main}': [`rate>=${COMPLETE_RATE}`] },
  ),
  summaryTrendStats: TREND_STATS,
};

export function run() {
  chat(GATEWAY, MODEL, STREAM);
}

export const handleSummary = summary({ kind: 'constant', unit: 'req/s', target: RATE, main_seconds: DURATION, warmup_seconds: WARMUP, started_epoch_ms: STARTED_EPOCH_MS, model: MODEL, stream: STREAM, default_p99_ms: 500 });
