// Scenario 00: rig baseline — direct traffic to fake-llm (bypassing the gateway).
//
// Measures the test harness's own floor (k6 + Docker bridge + kernel + fake-llm)
// on the exact same profile and cores, so tools/report.py and tools/publish.py
// compute net gateway-added latency (Δp50 / Δp99) for every target without
// relying on incompatible vendor timing headers.
//
// Knobs: RATE (req/s, default 200), DURATION (s, default 120), WARMUP (s,
// default 30), DIALECT (chat|messages|responses, default chat), MODEL (default
// fake-fast), STREAM (default false), SLO_P99_MS (default 100).

import {
  dialectRequest, FAKE, envInt, envStr, envBool, constantRateScenarios,
  mergeThresholds, reportThresholds, sloThresholds, completeCheckThreshold,
  summary, TREND_STATS,
} from './lib/common.js';

const RATE = envInt('RATE', 200);
const DURATION = envInt('DURATION', 120);
const WARMUP = envInt('WARMUP', 30);
const DIALECT = envStr('DIALECT', 'chat');
const MODEL = envStr('MODEL', 'fake-fast');
const STREAM = envBool('STREAM', false);

export const options = {
  scenarios: constantRateScenarios('run', RATE, DURATION, WARMUP),
  thresholds: mergeThresholds(
    reportThresholds('phase:main'),
    sloThresholds('phase:main', 100),
    completeCheckThreshold('complete answer'),
  ),
  summaryTrendStats: TREND_STATS,
};

export function run() {
  dialectRequest(FAKE, DIALECT, MODEL, STREAM);
}

export const handleSummary = summary({
  kind: 'constant',
  unit: 'req/s',
  target: RATE,
  warmup_seconds: WARMUP,
  main_seconds: DURATION,
  dialect: DIALECT,
  model: MODEL,
  stream: STREAM,
  baseline: true,
  default_p99_ms: 100,
});
