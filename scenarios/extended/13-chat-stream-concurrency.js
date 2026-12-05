// Scenario 13: streamed chat completions at a closed-loop concurrency that
// steps up to 100 open streams.
//
// Each VU holds one SSE stream open until the whole answer has arrived, so the
// VU count is the number of concurrent streams the gateway is asked to relay.
// The steps go START_VUS, START_VUS+STEP_VUS, ... and the report names the
// highest level whose hold window still met the SLO.
//
// This is closed loop, not constant arrival rate: the load is "N streams open",
// so a slow gateway shows up as lower per-stream throughput and higher time to
// completion, not as dropped iterations. Scenarios 02/03 cover the open-loop
// streamed rate and the arrival-rate capacity ramp; this one answers "how many
// streams at once".
//
// The default model is `fake-realistic` (300 ms TTFB + 100 tokens x 20 ms, so
// a stream lasts ~2.3 s): a concurrency run is about streams held open, and a
// 0 ms answer would never hold a connection long enough to mean anything.
//
// Knobs: START_VUS (default 10), STEP_VUS (default 10), STEPS (default 10,
// i.e. 10..100 VUs), RAMP (s, default 10), HOLD (s, default 30),
// MODEL (default fake-realistic), SLO_P99_MS (default 5000, the full stream),
// SLO_ERROR_RATE.

import {
  chat, GATEWAY, envInt, envFloat, envStr,
  mergeThresholds, reportThresholds, sloThresholds, completeCheckThreshold,
  summary, TREND_STATS, steppedStages, tagStep, stepThresholds, stepPlan,
} from '../lib/common.js';

const START_VUS = envInt('START_VUS', 10);
const STEP_VUS = envInt('STEP_VUS', 10);
const STEPS = envInt('STEPS', 10);
const RAMP = envInt('RAMP', 10);
const HOLD = envInt('HOLD', 30);
const MODEL = envStr('MODEL', 'fake-realistic');
const SLO_P99_MS = envInt('SLO_P99_MS', 5000);
const TOTAL_SECONDS = STEPS * (RAMP + HOLD);

let thresholds = mergeThresholds(
  reportThresholds('phase:main'),
  sloThresholds('phase:main', SLO_P99_MS),
  completeCheckThreshold('complete answer'),
  stepThresholds(STEPS),
);
// Per-step SLO thresholds are what let the report find the highest level that
// still held; the all-phases threshold above only gates the run's exit code.
for (let i = 0; i < STEPS; i += 1) {
  thresholds = mergeThresholds(thresholds, sloThresholds(`step:${i},stage:hold`, SLO_P99_MS));
}

export const options = {
  scenarios: {
    main: {
      executor: 'ramping-vus',
      exec: 'run',
      startVUs: START_VUS,
      stages: steppedStages(START_VUS, STEP_VUS, STEPS, RAMP, HOLD),
      tags: { phase: 'main' },
    },
  },
  thresholds,
  summaryTrendStats: TREND_STATS,
};

export function run() {
  tagStep(RAMP, HOLD, STEPS);
  chat(GATEWAY, MODEL, true);
}

export const handleSummary = summary({
  kind: 'stepped',
  unit: 'VUs',
  target: null,
  warmup_seconds: 0,
  main_seconds: TOTAL_SECONDS,
  dialect: 'chat',
  model: MODEL,
  stream: true,
  find_max: true,
  steps: stepPlan(START_VUS, STEP_VUS, STEPS, HOLD, (i, target) => `${target} streams`),
  default_p99_ms: SLO_P99_MS,
});
