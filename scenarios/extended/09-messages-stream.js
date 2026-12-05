// Scenario 09: SSE streaming Anthropic Messages requests (`POST /v1/messages`).
//
// Streaming counterpart to scenario 08 (`stream: true`). Exercises Anthropic
// event-stream framing (`message_start` -> `content_block_delta` ->
// `message_delta` -> `message_stop`), measuring whether gateways that translate
// OpenAI SSE chunks into Anthropic SSE events add per-chunk CPU/latency overhead
// or buffer the stream (`stream_ttft_ms`, `stream_tpot_ms`, `stream_clumped_responses`).
//
// Knobs: RATE (req/s, default 200), DURATION (s, default 120), WARMUP (s,
// default 30), MODEL (default fake-fast), MESSAGES_PATH (default /v1/messages),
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
const MESSAGES_PATH = envStr('MESSAGES_PATH', '/v1/messages');
const IS_PACED = MODEL === 'fake-realistic' || MODEL === 'fake-slow';
const DEFAULT_P99 = IS_PACED ? 3500 : 500;

export const options = {
  scenarios: constantRateScenarios('run', RATE, DURATION, WARMUP, IS_PACED ? 2.5 : 0.1),
  thresholds: mergeThresholds(
    reportThresholds('phase:main'),
    sloThresholds('phase:main', DEFAULT_P99),
    completeCheckThreshold('complete message'),
  ),
  summaryTrendStats: TREND_STATS,
};

export function run() {
  dialectRequest(GATEWAY, 'messages', MODEL, true, { checkName: 'complete message' });
}

export const handleSummary = summary({
  kind: 'constant',
  unit: 'req/s',
  target: RATE,
  warmup_seconds: WARMUP,
  main_seconds: DURATION,
  dialect: 'messages',
  endpoint: MESSAGES_PATH,
  model: MODEL,
  stream: true,
  default_p99_ms: DEFAULT_P99,
});
