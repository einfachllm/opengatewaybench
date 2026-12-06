// Scenario 16: usage-sink capacity sweep (advanced, einfachllm-only).
//
// Steps the offered arrival rate up across plateaus and measures, per step,
// whether the asynchronous usage sink keeps up. k6 itself cannot see the
// gateway's sink gauges, so this scenario only drives the stepped load and
// records the step timeline; run.sh samples /metrics on every replica in
// parallel into sink-samples.jsonl, and the report aligns that time series
// with the step windows to show the rate at which the usage queue starts to
// grow (backlog) or rows start dropping.
//
// This is the measurement that distinguishes "the sink is behind" (queue_depth
// climbing, dropped flat) from "the sink is losing data" (dropped rising) —
// exactly the question a multi-pod budget test needs answered before the sink
// is tuned.
//
// Steps are pure arrival rate (open loop): the metric of interest is the sink
// backlog, not client latency, so the SLO gates here are loose by default.
//
// Knobs: START_RATE (default 500), STEP_RATE (default 500), STEPS (default 8),
// RAMP (s, default 5), HOLD (s, default 20), MODEL (default fake-fast),
// STREAM (default false), SLO_P99_MS (default 1000).

import {
  chat, GATEWAY, envInt, envStr, envBool, steppedStages, tagStep,
  stepThresholds, stepPlan, mergeThresholds, reportThresholds, summary, TREND_STATS,
} from '../lib/common.js';

const START_RATE = envInt('START_RATE', 500);
const STEP_RATE = envInt('STEP_RATE', 500);
const STEPS = envInt('STEPS', 8);
const RAMP = envInt('RAMP', 5);
const HOLD = envInt('HOLD', 20);
const MODEL = envStr('MODEL', 'fake-fast');
const STREAM = envBool('STREAM', false);
const SLO_P99_MS = envInt('SLO_P99_MS', 1000);

const PEAK_RATE = START_RATE + Math.max(0, STEPS - 1) * STEP_RATE;
const MAX_VUS = envInt('MAX_VUS', 8000);
const PRE_VUS = Math.min(MAX_VUS, envInt('PRE_VUS', Math.max(400, Math.ceil(PEAK_RATE * 0.5))));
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
  sink_capacity_test: true,
  ramp_seconds: RAMP,
  hold_seconds: HOLD,
  // find_max is NOT set: the point is not the highest SLO-passing rate but the
  // rate where the sink backlog begins, which the report derives from the
  // sink time series against these step windows.
  steps: stepPlan(START_RATE, STEP_RATE, STEPS, HOLD, (i, target) => `${target} rps`),
  default_p99_ms: SLO_P99_MS,
});
