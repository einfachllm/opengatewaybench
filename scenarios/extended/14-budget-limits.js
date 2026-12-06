// Scenario 14: budget + rate-limit interaction under concurrency and
// multi-pod (advanced, einfachllm-only).
//
// `fake-budget` carries BOTH a money budget (`budget-14`, calendar_month) and
// an rpm limit (`limit-14`) at model scope. This drives a constant arrival rate
// just above the rpm ceiling so the path crosses both limits, and classifies
// every 429 by its OpenAI `error.type`:
//   - `insufficient_quota`  -> the budget tripped (money)
//   - `rate_limit_exceeded` -> the rpm tripped (throughput)
// so the report says which ceiling dominates and whether soft budget
// enforcement leaks (served above the money ceiling) — locally and, with
// `--replicas N`, across pods (Postgres spend ledger + Redis counters).
//
// This is open-loop (constant arrival rate), NOT a VU flood: a closed-loop pool
// on a 0ms upstream fires thousands of req/s and turns the run into a 429
// avalanche that measures almost nothing. With RATE a little above the rpm
// ceiling, the gateway serves at the cap and rejects the surplus, so the
// budget accrues steadily and trips within the window. Concurrency (in-flight
// holds) still happens through the VU pool the executor allocates; raise
// PRE_VUS/MAX_VUS and RATE together to push harder.
//
// Knobs: RATE (req/s, default 10 = 600/min vs a 200/min cap), DURATION
// (s, default 90), WARMUP (s, default 0), MODEL (default fake-budget),
// BUDGET_EUR (default 0.003), LIMIT_PER_MIN (default 200), PRE_VUS, MAX_VUS,
// SLO_P99_MS, SLO_ERROR_RATE.

import http from 'k6/http';
import { check } from 'k6';
import { Counter } from 'k6/metrics';
import {
  GATEWAY, envInt, envFloat, envStr, chatBody, constantRateScenarios,
  mergeThresholds, reportThresholds, sloThresholds, summary, TREND_STATS,
  status2xx, status429,
} from '../lib/common.js';

const RATE = envInt('RATE', 10);
const DURATION = envInt('DURATION', 90);
const WARMUP = envInt('WARMUP', 0);
const MODEL = envStr('MODEL', 'fake-budget');
const BUDGET_EUR = envFloat('BUDGET_EUR', 0.003);
const LIMIT_PER_MIN = envInt('LIMIT_PER_MIN', 200);
const SLO_P99_MS = envInt('SLO_P99_MS', 500);
const TIMEOUT = envStr('TIMEOUT', '30s');

// 429s split by cause, as Counter metrics (aggregated across VUs and readable
// in handleSummary; a module-level `let` is per-VU and reads 0 there).
const budget429 = new Counter('budget_429');
const ratelimit429 = new Counter('ratelimit_429');

export const options = {
  scenarios: constantRateScenarios('run', RATE, DURATION, WARMUP),
  thresholds: mergeThresholds(
    reportThresholds('phase:main'),
    sloThresholds('phase:main', SLO_P99_MS),
  ),
  summaryTrendStats: TREND_STATS,
};

function classify429(res) {
  let type = '';
  try {
    const body = typeof res.body === 'string' ? JSON.parse(res.body) : res.body;
    type = (body && body.error && body.error.type) || '';
  } catch (e) {
    type = '';
  }
  if (type === 'insufficient_quota') { budget429.add(1); return; }
  // `rate_limit_exceeded`, or a 429 with an unrecognized/absent type: a
  // throughput-limit rejection, not a fault.
  ratelimit429.add(1);
}

export function run() {
  const payload = chatBody(MODEL, false);
  const res = http.post(`${GATEWAY}/v1/chat/completions`, payload, {
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${__ENV.API_KEY || ''}`,
    },
    timeout: TIMEOUT,
    responseCallback: http.expectedStatuses({ min: 200, max: 299 }, 429),
  });
  if (res.status === 0) {
    // network error; http_req_failed catches it
  } else if (res.status < 300) {
    status2xx.add(1);
  } else if (res.status === 429) {
    status429.add(1);
    classify429(res);
  }
  check(res, {
    'served or limited': (r) => (r.status >= 200 && r.status < 300) || r.status === 429,
  });
}

function counterCount(data, name) {
  const v = data.metrics[name] && data.metrics[name].values;
  return v ? v.count : 0;
}

export const handleSummary = (() => {
  const inner = summary({
    kind: 'constant',
    unit: 'req/s',
    target: RATE,
    main_seconds: DURATION,
    warmup_seconds: WARMUP,
    dialect: 'chat',
    model: MODEL,
    stream: false,
    budget_test: true,
    budget_eur: BUDGET_EUR,
    limit_per_min: LIMIT_PER_MIN,
    budget_429: 0,
    ratelimit_429: 0,
    default_p99_ms: SLO_P99_MS,
  });
  // summary() deep-copies the plan; patch the per-cause counts into the
  // serialized summary after inner(data) writes it.
  return (data) => {
    const out = inner(data);
    const path = __ENV.SUMMARY_PATH;
    if (path && out[path]) {
      const parsed = JSON.parse(out[path]);
      if (parsed.loadtest_plan) {
        parsed.loadtest_plan.budget_429 = counterCount(data, 'budget_429');
        parsed.loadtest_plan.ratelimit_429 = counterCount(data, 'ratelimit_429');
      }
      out[path] = JSON.stringify(parsed, null, 2);
    }
    return out;
  };
})();
