// Scenario 03: stepped arrival rate until the gateway stops meeting the SLO.
//
// The constant-rate scenario tells you how a gateway behaves at 200 req/s; it
// does not tell you whether it can hold 600 or 6,000. This scenario ramps in
// fixed steps and reports the highest step whose hold window met the SLO.
//
// Knobs: START_RATE (req/s, default 100), STEP_RATE (default 100),
// STEPS (default 10), RAMP (s, default 10), HOLD (s, default 60),
// MODEL (default fake-fast), MAX_VUS, PRE_VUS,
// SLO_P99_MS (default 500), SLO_ERROR_RATE.

import {
  chat, GATEWAY, envInt, envStr,
  mergeThresholds, sloThresholds, summary, TREND_STATS,
  steppedStages, tagStep, stepThresholds, stepPlan,
} from './lib/common.js';

const START_RATE = envInt('START_RATE', 100);
const STEP_RATE = envInt('STEP_RATE', 100);
const STEPS = envInt('STEPS', 10);
const RAMP = envInt('RAMP', 10);
const HOLD = envInt('HOLD', 60);
const MODEL = envStr('MODEL', 'fake-fast');
const SLO_P99_MS = envInt('SLO_P99_MS', 500);
const MAX_VUS = envInt('MAX_VUS', 10000);
// Keep enough VUs ready for the highest step; a ramp that cannot allocate VUs
// reports the generator, not the gateway.
const TOP_RATE = START_RATE + STEP_RATE * (STEPS - 1);
const PRE_VUS = Math.min(MAX_VUS, envInt('PRE_VUS', Math.ceil(TOP_RATE * 0.5) + 100));
const STARTED_EPOCH_MS = Date.now();

let thresholds = stepThresholds(STEPS);
for (let i = 0; i < STEPS; i += 1) {
  thresholds = mergeThresholds(thresholds, sloThresholds(`step:${i},stage:hold`, SLO_P99_MS));
}

export const options = {
  scenarios: {
    main: {
      executor: 'ramping-arrival-rate',
      exec: 'run',
      startRate: START_RATE,
      timeUnit: '1s',
      preAllocatedVUs: PRE_VUS,
      maxVUs: MAX_VUS,
      stages: steppedStages(START_RATE, STEP_RATE, STEPS, RAMP, HOLD),
      tags: { phase: 'main' },
    },
  },
  thresholds,
  summaryTrendStats: TREND_STATS,
};

export function run() {
  tagStep(RAMP, HOLD, STEPS);
  chat(GATEWAY, MODEL, false);
}

export const handleSummary = summary({
  kind: 'stepped',
  unit: 'req/s',
  steps: stepPlan(START_RATE, STEP_RATE, STEPS, HOLD),
  find_max: true,
  main_seconds: STEPS * (RAMP + HOLD),
  warmup_seconds: 0,
  started_epoch_ms: STARTED_EPOCH_MS,
  model: MODEL,
  stream: false,
  default_p99_ms: SLO_P99_MS,
});
