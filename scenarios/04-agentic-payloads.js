// Scenario 04: agentic large-context & tool-schema capacity ramp.
//
// Sends 64 KiB multi-turn agentic conversations carrying 24 structured JSON
// Schema `tools` definitions against `fake-tools` (which returns structured
// `tool_calls` without any simulated delay) at a stepped arrival rate, and
// reports the highest rate that still met the SLO. Exposes JSON parsing and
// re-serialization, schema validation, synchronous tokenizer stalls and GC.
// A fixed 50 req/s against a 134 ms upstream, as this scenario ran before
// 2026-12-23, put every gateway within a few ms of the others.
//
// Knobs: LEVELS (req/s, default 500,1000,2000,3500,5000,7500,10000), RAMP (s, default 5), HOLD (s, default 15), PAYLOAD_BYTES
// (default 65536), TOOL_COUNT (default 24), MODEL (default fake-tools),
// STREAM (default false), SLO_P99_MS (default 50), STOP_AFTER_FAILED (default 3).

import {
  chat, GATEWAY, buildAgenticBody, envInt, envStr, envBool, levelStages, tagStep,
  mergeThresholds, reportThresholds, stepThresholds, stepAbortThresholds, levelPlan, rampLevels,
  summary, TREND_STATS,
} from './lib/common.js';

const LEVELS = rampLevels([500, 1000, 2000, 3500, 5000, 7500, 10000]);
const STEPS = LEVELS.length;
const RAMP = envInt('RAMP', 5);
const HOLD = envInt('HOLD', 15);
const PAYLOAD_BYTES = envInt('PAYLOAD_BYTES', 65536);
const TOOL_COUNT = envInt('TOOL_COUNT', 24);
const MODEL = envStr('MODEL', 'fake-tools');
const STREAM = envBool('STREAM', false);
const MAX_VUS = envInt('MAX_VUS', 3000);

const AGENTIC_BODY = buildAgenticBody(MODEL, STREAM, PAYLOAD_BYTES, TOOL_COUNT);

export const options = {
  scenarios: {
    main: {
      executor: 'ramping-arrival-rate',
      exec: 'run',
      startRate: LEVELS[0],
      timeUnit: '1s',
      preAllocatedVUs: Math.min(MAX_VUS, envInt('PRE_VUS', 1000)),
      maxVUs: MAX_VUS,
      stages: levelStages(LEVELS, RAMP, HOLD),
      tags: { phase: 'main' },
    },
  },
  thresholds: mergeThresholds(
    reportThresholds('phase:main'), stepThresholds(STEPS), stepAbortThresholds(STEPS, RAMP, HOLD, 50),
  ),
  summaryTrendStats: TREND_STATS,
};

export function run() {
  tagStep(RAMP, HOLD, STEPS);
  chat(GATEWAY, MODEL, STREAM, { body: AGENTIC_BODY });
}

export const handleSummary = summary({
  kind: 'stepped',
  unit: 'req/s',
  target: null,
  warmup_seconds: 0,
  main_seconds: STEPS * (RAMP + HOLD),
  dialect: 'chat',
  model: MODEL,
  stream: STREAM,
  payload_bytes: AGENTIC_BODY.length,
  tool_count: TOOL_COUNT,
  find_max: true,
  steps: levelPlan(LEVELS, HOLD, (target) => `${target} rps`),
  default_p99_ms: 50,
});
