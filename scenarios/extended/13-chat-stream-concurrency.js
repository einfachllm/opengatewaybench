// Scenario 13: streamed chat completions at a closed-loop concurrency that
// steps up to 6,500 open streams.
//
// Each VU holds one SSE stream open until the whole answer has arrived, so the
// VU count is the number of concurrent streams the gateway is asked to relay.
// The steps are LEVELS, and the report names the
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
// Knobs: LEVELS (default 500,1000,2000,3000,4000,5000,6500), RAMP (s, default 5), HOLD (s, default 15),
// MODEL (default fake-realistic), SLO_P99_MS (default 3000, the full stream;
// an undisturbed one takes ~2.3 s), SLO_ERROR_RATE, STOP_AFTER_FAILED (default 3).

import {
  chat, GATEWAY, envInt, envStr,
  mergeThresholds, reportThresholds, stepAbortThresholds,
  summary, TREND_STATS, levelStages, tagStep, stepThresholds, levelPlan, rampLevels,
} from '../lib/common.js';

const LEVELS = rampLevels([500, 1000, 2000, 3000, 4000, 5000, 6500]);
const STEPS = LEVELS.length;
const RAMP = envInt('RAMP', 5);
const HOLD = envInt('HOLD', 15);
const MODEL = envStr('MODEL', 'fake-realistic');
const SLO_P99_MS = envInt('SLO_P99_MS', 3000);
const TOTAL_SECONDS = STEPS * (RAMP + HOLD);

const thresholds = mergeThresholds(
  reportThresholds('phase:main'),
  stepThresholds(STEPS),
  stepAbortThresholds(STEPS, RAMP, HOLD, SLO_P99_MS),
);

export const options = {
  scenarios: {
    main: {
      executor: 'ramping-vus',
      exec: 'run',
      startVUs: LEVELS[0],
      stages: levelStages(LEVELS, RAMP, HOLD),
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
  steps: levelPlan(LEVELS, HOLD, (target) => `${target} streams`),
  default_p99_ms: SLO_P99_MS,
});
