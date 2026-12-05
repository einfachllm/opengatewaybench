// Scenario 11: SSE streaming OpenAI Responses API (`POST /v1/responses`).
//
// Streaming counterpart to scenario 10 (`stream: true`), exercising semantic
// SSE events (`response.created` -> `response.output_text.delta` ->
// `response.completed`) and measuring TTFT, TPOT, and chunk-clumping behavior.
//
// Knobs: RATE (req/s, default 200), DURATION (s, default 120), WARMUP (s,
// default 30), MODEL (default fake-fast), RESPONSES_PATH (default /v1/responses),
// SLO_P99_MS (default 500 on fake-fast, 3500 on fake-realistic).

import {
  dialectRequest, GATEWAY, envInt, envStr, constantRateScenarios,
  mergeThresholds, reportThresholds, sloThresholds, completeCheckThreshold,
  summary, TREND_STATS,
} from '../lib/common.js';

const RATE = envInt('RATE', 200);
const DURATION = envInt('DURATION', 120);
const WARMUP = envInt('WARMUP', 30);
const MODEL = envStr('MODEL', 'fake-fast');
const RESPONSES_PATH = envStr('RESPONSES_PATH', '/v1/responses');
const IS_PACED = MODEL === 'fake-realistic' || MODEL === 'fake-slow';
const DEFAULT_P99 = IS_PACED ? 3500 : 500;

export const options = {
  scenarios: constantRateScenarios('run', RATE, DURATION, WARMUP, IS_PACED ? 2.5 : 0.1),
  thresholds: mergeThresholds(
    reportThresholds('phase:main'),
    sloThresholds('phase:main', DEFAULT_P99),
    completeCheckThreshold('complete response'),
  ),
  summaryTrendStats: TREND_STATS,
};

export function run() {
  dialectRequest(GATEWAY, 'responses', MODEL, true, { checkName: 'complete response' });
}

export const handleSummary = summary({
  kind: 'constant',
  unit: 'req/s',
  target: RATE,
  warmup_seconds: WARMUP,
  main_seconds: DURATION,
  dialect: 'responses',
  endpoint: RESPONSES_PATH,
  model: MODEL,
  stream: true,
  default_p99_ms: DEFAULT_P99,
});
