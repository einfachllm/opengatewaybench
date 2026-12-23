// Scenario 03: stepped arrival-rate capacity sweep (knee-of-the-curve discovery).
//
// Ramps the request arrival rate through LEVELS (15 s hold each), measuring
// only the hold windows. Reports `best_step_target` — the highest rate where
// the step and every preceding step meet the SLO (`SLO_P99_MS`, default 25 ms
// on 0 ms `fake-fast`, and `SLO_ERROR_RATE` <= 1%). The ramp ends early after
// STOP_AFTER_FAILED (default 3) steps from the first miss. Run it on the
// `capacity` profile; smaller ones cannot generate this load.
//
// Knobs: LEVELS (default 500,1000,2000,3500,5000,7500,10000,15000,20000,25000),
// RAMP (s, default 5), HOLD (s, default 15), MODEL (default fake-fast),
// STREAM (default false), SLO_P99_MS (default 25).

import {
  chat, GATEWAY, envInt, envStr, envBool, levelStages, tagStep,
  stepThresholds, stepAbortThresholds, levelPlan, rampLevels, mergeThresholds, reportThresholds, summary, TREND_STATS,
} from './lib/common.js';

const LEVELS = rampLevels([500, 1000, 2000, 3500, 5000, 7500, 10000, 15000, 20000, 25000]);
const STEPS = LEVELS.length;
const RAMP = envInt('RAMP', 5);
const HOLD = envInt('HOLD', 15);
const MODEL = envStr('MODEL', 'fake-fast');
const STREAM = envBool('STREAM', false);

const MAX_VUS = envInt('MAX_VUS', 8000);
const PRE_VUS = Math.min(MAX_VUS, envInt('PRE_VUS', 2000));
const TOTAL_SECONDS = STEPS * (RAMP + HOLD);

export const options = {
  scenarios: {
    main: {
      executor: 'ramping-arrival-rate',
      exec: 'run',
      startRate: LEVELS[0],
      timeUnit: '1s',
      preAllocatedVUs: PRE_VUS,
      maxVUs: MAX_VUS,
      stages: levelStages(LEVELS, RAMP, HOLD),
      tags: { phase: 'main' },
    },
  },
  thresholds: mergeThresholds(
    reportThresholds('phase:main'), stepThresholds(STEPS), stepAbortThresholds(STEPS, RAMP, HOLD, 25),
  ),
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
  steps: levelPlan(LEVELS, HOLD, (target) => `${target} rps`),
  default_p99_ms: 25,
});
