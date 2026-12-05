// Scenario 10: non-streamed OpenAI Responses API (`POST /v1/responses`).
//
// Evaluates the modern OpenAI `/v1/responses` contract (used by Codex CLI and
// OpenAI Agents SDKs) at a constant arrival rate, exposing gateways that pass
// `/v1/responses` natively vs those that translate through `/v1/chat/completions`
// or lack support.
//
// Knobs: RATE (req/s, default 200), DURATION (s, default 120), WARMUP (s,
// default 30), MODEL (default fake-fast), RESPONSES_PATH (default /v1/responses),
// SLO_P99_MS (default 500).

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

export const options = {
  scenarios: constantRateScenarios('run', RATE, DURATION, WARMUP),
  thresholds: mergeThresholds(
    reportThresholds('phase:main'),
    sloThresholds('phase:main', 500),
    completeCheckThreshold('complete response'),
  ),
  summaryTrendStats: TREND_STATS,
};

export function run() {
  dialectRequest(GATEWAY, 'responses', MODEL, false, { checkName: 'complete response' });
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
  stream: false,
  default_p99_ms: 500,
});
