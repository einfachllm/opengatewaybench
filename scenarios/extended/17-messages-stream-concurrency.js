// Scenario 17: concurrent streamed Anthropic Messages (`POST /v1/messages`).
//
// The same ramp of open streams as scenario 13, with the same model, levels and
// SLO, through the Anthropic API instead of OpenAI chat completions. Comparing
// the two shows what a gateway pays to translate every stream event. Gateways
// that relay the Anthropic body unchanged do less work: see MESSAGES_MODE in
// tools/publish.py.
//
// Knobs: LEVELS (default 500,1000,2000,3000,4000,5000,6500), RAMP (s, default 5),
// HOLD (s, default 15), MODEL (default fake-realistic), MESSAGES_PATH (default
// /v1/messages), SLO_P99_MS (default 3000), SLO_ERROR_RATE, STOP_AFTER_FAILED
// (default 3).

import {
  dialectRequest, GATEWAY, envInt, envStr,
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
  dialectRequest(GATEWAY, 'messages', MODEL, true);
}

export const handleSummary = summary({
  kind: 'stepped',
  unit: 'VUs',
  target: null,
  warmup_seconds: 0,
  main_seconds: TOTAL_SECONDS,
  dialect: 'messages',
  model: MODEL,
  stream: true,
  find_max: true,
  steps: levelPlan(LEVELS, HOLD, (target) => `${target} streams`),
  default_p99_ms: SLO_P99_MS,
});
