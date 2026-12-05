// Scenario 05: endurance soak test — memory growth, connection-pool leaks & DB bloat.
//
// Holds a steady arrival rate (default 100 req/s for 3,600 s = 360k requests)
// sliced into SLICES equal windows so tools/report.py compares latency and
// error drift from slice 1 to slice N alongside container RSS and async spend-log
// queue drift. Set DURATION=300 SLICES=5 for a fast 5-minute CI soak check.
//
// Knobs: RATE (req/s, default 100), DURATION (s, default 3600), WARMUP (s,
// default 30), SLICES (default 6), MODEL (default fake-fast), STREAM (default
// false), SLO_P99_MS (default 500).

import {
  chat, GATEWAY, envInt, envStr, envBool, constantRateScenarios, tagStep,
  stepThresholds, mergeThresholds, reportThresholds, sloThresholds,
  completeCheckThreshold, summary, TREND_STATS,
} from '../lib/common.js';

const RATE = envInt('RATE', 100);
const DURATION = envInt('DURATION', 3600);
const WARMUP = envInt('WARMUP', 30);
const SLICES = Math.max(1, envInt('SLICES', 6));
const SLICE_SECONDS = Math.max(1, Math.floor(DURATION / SLICES));
const MODEL = envStr('MODEL', 'fake-fast');
const STREAM = envBool('STREAM', false);

export const options = {
  scenarios: constantRateScenarios('run', RATE, DURATION, WARMUP, STREAM ? 0.2 : 0.1),
  thresholds: mergeThresholds(
    reportThresholds('phase:main'),
    sloThresholds('phase:main', 500),
    completeCheckThreshold('complete answer'),
    stepThresholds(SLICES),
  ),
  summaryTrendStats: TREND_STATS,
};

export function run() {
  if (__ITER !== undefined) {
    tagStep(0, SLICE_SECONDS, SLICES);
  }
  chat(GATEWAY, MODEL, STREAM);
}

export const handleSummary = summary({
  kind: 'soak',
  unit: 'req/s',
  target: RATE,
  warmup_seconds: WARMUP,
  main_seconds: DURATION,
  dialect: 'chat',
  model: MODEL,
  stream: STREAM,
  find_max: false,
  steps: Array.from({ length: SLICES }, (_, i) => ({
    step: i,
    label: `slice ${i + 1}/${SLICES}`,
    target: RATE,
    hold_seconds: SLICE_SECONDS,
  })),
  default_p99_ms: 500,
});
