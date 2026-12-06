// Scenario 15: team budget across many API keys (advanced, einfachllm-only).
//
// Every key the team mints shares ONE lifetime budget (`team-budget-15` on the
// `budgetteam` team, 0.50 EUR). This drives load across a pool of distinct keys
// (minted into that team by run.sh) so the spend ledger must hold the ceiling
// across key fan-out, concurrency and, with `--replicas N`, across pods.
//
// The question this answers: does the soft budget hold? Overspend =
// served_count * cost_per_request - budget. If in-flight holds work, overspend
// stays bounded by ~(concurrency x cost), not by thousands.
//
// Two shapes, chosen by env:
//   A. High churn   — MODEL=fake-fast (0 ms), high RATE. Serves thousands/s
//     until ~33k requests are spent (~0.50 / 0.0000198), then 429s; only a
//     few requests are in flight at once.
//   B. Deep concurrency — MODEL=fake-realistic (300 ms TTFB + 20 ms/token),
//     RATE tuned so RATE x latency ≈ 100+ requests are in flight, stressing
//     the in-flight budget holds. `curl`-free: the executor's VU pool supplies
//     the concurrency.
//
// This is open-loop (constant arrival rate) so the *offered* rate is fixed and
// a limited gateway shows up as 429s (not a quietly lowered rate). 429s are
// expected once the budget trips; every 429 is classified by error.type, and
// `insufficient_quota` is the budget doing its job.
//
// Knobs: RATE (req/s, default 5000), DURATION (s, default 30), WARMUP (s,
// default 0), MODEL (default fake-fast), BUDGET_EUR (default 0.50),
// COST_PER_REQ_EUR (default 0.0000198, measured for fake-fast / 512-byte prompt at 0.10/0.20 per 1M),
// KEYS_COUNT (passed through to run.sh, default 200), SLO_P99_MS,
// SLO_ERROR_RATE.

import { Counter } from 'k6/metrics';
import {
  GATEWAY, envInt, envFloat, envStr, chat, keyPoolSize,
  constantRateScenarios, mergeThresholds, reportThresholds, sloThresholds,
  summary, TREND_STATS,
} from '../lib/common.js';

const RATE = envInt('RATE', 5000);
const DURATION = envInt('DURATION', 30);
const WARMUP = envInt('WARMUP', 0);
const MODEL = envStr('MODEL', 'fake-fast');
const BUDGET_EUR = envFloat('BUDGET_EUR', 0.50);
const COST_PER_REQ_EUR = envFloat('COST_PER_REQ_EUR', 0.0000198);
const SLO_P99_MS = envInt('SLO_P99_MS', 500);

// 429 count and the budget-caused subset, as Counter metrics (aggregated
// across VUs; a module `let` would be per-VU and read 0 in handleSummary).
const budget429 = new Counter('budget_429');

export const options = {
  // A higher expectSeconds keeps the pre-allocated VU pool large enough that
  // an artificially gated budget check (all VUs arriving at once) cannot be
  // starved of VUs.
  scenarios: constantRateScenarios('run', RATE, DURATION, WARMUP, 0.2),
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
  if (type === 'insufficient_quota') budget429.add(1);
}

export function run() {
  // `chat` picks a distinct key from the minted pool per iteration (Zipf), so
  // requests fan out across many keys that all share the team budget. It also
  // records status_2xx / status_429 itself; here we only add the budget split.
  const res = chat(GATEWAY, MODEL, false, { allow429: true, checkName: 'served or limited' });
  if (res.status === 429) classify429(res);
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
    team_budget_test: true,
    budget_eur: BUDGET_EUR,
    cost_per_req_eur: COST_PER_REQ_EUR,
    key_pool_size: keyPoolSize(),
    budget_429: 0,
    default_p99_ms: SLO_P99_MS,
  });
  return (data) => {
    const out = inner(data);
    const path = __ENV.SUMMARY_PATH;
    if (path && out[path]) {
      const parsed = JSON.parse(out[path]);
      if (parsed.loadtest_plan) {
        parsed.loadtest_plan.budget_429 = counterCount(data, 'budget_429');
      }
      out[path] = JSON.stringify(parsed, null, 2);
    }
    return out;
  };
})();
