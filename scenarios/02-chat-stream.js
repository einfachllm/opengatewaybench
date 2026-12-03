// Scenario 02: SSE streaming OpenAI chat completions.
//
// Same default constant-arrival-rate shape as scenario 01 (200 req/s, 30 s
// warm-up + 120 s measured), with `stream: true` and `stream_options:
// { include_usage: true }`. Set `-e MODEL=fake-realistic -e RATE=100` to hold
// ~230 long-lived 2.3 s streams open concurrently and detect whole-stream
// proxy buffering (`stream_clumped_responses`).
//
// Knobs: RATE (req/s, default 200), DURATION (s, default 120), WARMUP (s,
// default 30), MODEL (default fake-fast), SLO_P99_MS (default 500 on fake-fast,
// 3500 on fake-realistic).

import {
  chat, GATEWAY, envInt, envStr, constantRateScenarios, mergeThresholds,
  reportThresholds, sloThresholds, completeCheckThreshold, summary, TREND_STATS,
} from './lib/common.js';

const RATE = envInt('RATE', 200);
const DURATION = envInt('DURATION', 120);
const WARMUP = envInt('WARMUP', 30);
const MODEL = envStr('MODEL', 'fake-fast');
const IS_PACED = MODEL === 'fake-realistic' || MODEL === 'fake-slow';
const DEFAULT_P99 = IS_PACED ? 3500 : 500;

export const options = {
  scenarios: constantRateScenarios('run', RATE, DURATION, WARMUP, IS_PACED ? 2.5 : 0.1),
  thresholds: mergeThresholds(
    reportThresholds('phase:main'),
    sloThresholds('phase:main', DEFAULT_P99),
    completeCheckThreshold('complete answer'),
  ),
  summaryTrendStats: TREND_STATS,
};

export function run() {
  chat(GATEWAY, MODEL, true);
}

export const handleSummary = summary({
  kind: 'constant',
  unit: 'req/s',
  target: RATE,
  warmup_seconds: WARMUP,
  main_seconds: DURATION,
  dialect: 'chat',
  model: MODEL,
  stream: true,
  default_p99_ms: DEFAULT_P99,
});
