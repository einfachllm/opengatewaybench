// Scenario 03: stepped arrival-rate capacity sweep (knee-of-the-curve discovery).
//
// Ramps request arrival rate across STEPS plateaus (`START_RATE + i * STEP_RATE`,
// default 100 -> 1,000 req/s in 100 req/s steps, 60 s hold per step), measuring
// only the hold windows. Reports `best_step_target` — the highest rate where
// the step and every preceding step meet the SLO (`SLO_P99_MS`, default 25 ms
// on 0 ms `fake-fast`, and `SLO_ERROR_RATE` <= 1%). For multi-thousand req/s
// sweeps on fast Rust/Go targets, pass `-g native -e STEP_RATE=500`.
//
// Knobs: START_RATE (default 100), STEP_RATE (default 100), STEPS (default 10),
// RAMP (s, default 10), HOLD (s, default 60), MODEL (default fake-fast),
// STREAM (default false), SLO_P99_MS (default 25).

import {
  chat, GATEWAY, envInt, envStr, envBool, steppedStages, tagStep,
  stepThresholds, stepPlan, mergeThresholds, reportThresholds, summary, TREND_STATS,
} from './lib/common.js';

const START_RATE = envInt('START_RATE', 100);
const STEP_RATE = envInt('STEP_RATE', 100);
const STEPS = envInt('STEPS', 10);
const RAMP = envInt('RAMP', 10);
const HOLD = envInt('HOLD', 60);
const MODEL = envStr('MODEL', 'fake-fast');
const STREAM = envBool('STREAM', false);

const PEAK_RATE = START_RATE + Math.max(0, STEPS - 1) * STEP_RATE;
const MAX_VUS = envInt('MAX_VUS', 4000);
const PRE_VUS = Math.min(MAX_VUS, envInt('PRE_VUS', Math.max(200, Math.ceil(PEAK_RATE * 0.5))));
const TOTAL_SECONDS = STEPS * (RAMP + HOLD);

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
  thresholds: mergeThresholds(reportThresholds('phase:main'), stepThresholds(STEPS)),
  summaryTrendStats: TREND_STATS,
};

export function run() {
  tagStep(RAMP, HOLD, STEPS);
  chat(GATEWAY, MODEL, STREAM);
}

export const handleSummary = summary({
  kind: 'stepped',
  unit: 'req/s',
  target: null,
  warmup_seconds: 0,
  main_seconds: TOTAL_SECONDS,
  dialect: 'chat',
  model: MODEL,
  stream: STREAM,
  find_max: true,
  steps: stepPlan(START_RATE, STEP_RATE, STEPS, HOLD, (i, target) => `${target} rps`),
  default_p99_ms: 25,
});
