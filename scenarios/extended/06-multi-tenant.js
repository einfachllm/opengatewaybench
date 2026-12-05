// Scenario 06: multi-tenant virtual-key cardinality & usage-accounting audit.
//
// Sends requests across a Zipf-skewed pool of distinct virtual API keys (minted
// before the run into /state/api_keys.json by run.sh via target_mint_keys) to
// exercise auth-cache misses, per-key rate/budget state, and async spend-log DB
// writes. After load finishes, run.sh snapshots gateway DB token totals and
// reconciles them against fake-llm ground truth (`accounting_loss_rate`).
//
// Knobs: RATE (req/s, default 200), DURATION (s, default 120), WARMUP (s,
// default 30), ZIPF_SKEW (default 1.1), MODEL (default fake-fast), STREAM
// (default false), SLO_P99_MS (default 500).

import {
  chat, GATEWAY, keyPoolSize, envInt, envFloat, envStr, envBool,
  constantRateScenarios, mergeThresholds, reportThresholds, sloThresholds,
  completeCheckThreshold, summary, TREND_STATS,
} from '../lib/common.js';

const RATE = envInt('RATE', 200);
const DURATION = envInt('DURATION', 120);
const WARMUP = envInt('WARMUP', 30);
const ZIPF_SKEW = envFloat('ZIPF_SKEW', 1.1);
const MODEL = envStr('MODEL', 'fake-fast');
const STREAM = envBool('STREAM', false);

export const options = {
  scenarios: constantRateScenarios('run', RATE, DURATION, WARMUP),
  thresholds: mergeThresholds(
    reportThresholds('phase:main'),
    sloThresholds('phase:main', 500),
    completeCheckThreshold('complete answer'),
  ),
  summaryTrendStats: TREND_STATS,
};

export function run() {
  chat(GATEWAY, MODEL, STREAM);
}

export const handleSummary = summary({
  kind: 'constant',
  unit: 'req/s',
  target: RATE,
  warmup_seconds: WARMUP,
  main_seconds: DURATION,
  dialect: 'chat',
  model: MODEL,
  stream: STREAM,
  key_pool_size: keyPoolSize(),
  zipf_skew: ZIPF_SKEW,
  audit_usage: true,
  default_p99_ms: 500,
});
