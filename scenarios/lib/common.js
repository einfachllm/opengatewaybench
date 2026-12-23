// Shared helpers for the Open Gateway Bench k6 scenarios.
//
// Every scenario reads its knobs from environment variables (k6 -e KEY=VAL,
// passed by run.sh), so a result directory's meta.json fully describes the
// run. Metrics of interest are tagged `phase:main` (warm-up traffic is tagged
// `phase:warmup` and excluded) and, for the stepped scenarios, `step:N` with
// `stage:hold|ramp`; thresholds on those tagged sub-metrics make k6 put them
// in the summary, which tools/report.py reads.

import http from 'k6/http';
import exec from 'k6/execution';
import { check } from 'k6';
import { Counter, Trend } from 'k6/metrics';

export const GATEWAY = __ENV.GATEWAY_URL || 'http://gateway:8000';
export const FAKE = __ENV.FAKE_URL || 'http://fake-llm:9000';
const API_KEY = __ENV.API_KEY || '';

export function envInt(name, dflt) {
  const v = __ENV[name];
  if (v === undefined || v === '') return dflt;
  const n = parseInt(v, 10);
  if (Number.isNaN(n)) throw new Error(`${name} must be an integer, got ${v}`);
  return n;
}

export function envFloat(name, dflt) {
  const v = __ENV[name];
  if (v === undefined || v === '') return dflt;
  const n = parseFloat(v);
  if (Number.isNaN(n)) throw new Error(`${name} must be a number, got ${v}`);
  return n;
}

export function envStr(name, dflt) {
  const v = __ENV[name];
  return v === undefined || v === '' ? dflt : v;
}

export function envBool(name, dflt) {
  const v = __ENV[name];
  if (v === undefined || v === '') return dflt;
  return v === '1' || v.toLowerCase() === 'true';
}

function parseJsonEnv(name) {
  try {
    return JSON.parse(envStr(name, '{}'));
  } catch (err) {
    throw new Error(`${name} must be a JSON object: ${err}`);
  }
}

const extraHeaders = parseJsonEnv('EXTRA_HEADERS');
const messagesExtraHeaders = parseJsonEnv('MESSAGES_EXTRA_HEADERS');
const responsesExtraHeaders = parseJsonEnv('RESPONSES_EXTRA_HEADERS');

// Optional multi-key pool loaded once in the init context for multi-tenant
// cardinality runs (Scenario 06). Mounted read-only at /state/api_keys.json.
let keyPool = API_KEY ? [API_KEY] : [];
let zipfCdf = [1.0];
const KEYS_FILE = envStr('API_KEYS_FILE', '');
if (KEYS_FILE) {
  try {
    const parsed = JSON.parse(open(KEYS_FILE));
    if (Array.isArray(parsed) && parsed.length > 0) {
      keyPool = parsed;
    }
  } catch (err) {
    throw new Error(`Failed to read API_KEYS_FILE (${KEYS_FILE}): ${err}`);
  }
}

if (keyPool.length > 1) {
  const skew = envFloat('ZIPF_SKEW', 1.1);
  const weights = [];
  let sum = 0;
  for (let i = 1; i <= keyPool.length; i++) {
    const w = 1.0 / Math.pow(i, skew);
    weights.push(w);
    sum += w;
  }
  zipfCdf = [];
  let acc = 0;
  for (let i = 0; i < weights.length; i++) {
    acc += weights[i] / sum;
    zipfCdf.push(acc);
  }
  zipfCdf[zipfCdf.length - 1] = 1.0;
}

function detUnit(vu, iter) {
  let x = (Math.imul(vu + 1, 0x9e3779b1) ^ Math.imul(iter + 1, 0x85ebca6b)) >>> 0;
  x ^= x >>> 16;
  x = Math.imul(x, 0x7feb352d) >>> 0;
  x ^= x >>> 15;
  x = Math.imul(x, 0x846ca68b) >>> 0;
  x ^= x >>> 16;
  return (x >>> 0) / 4294967296.0;
}

export function pickApiKey() {
  if (keyPool.length <= 1) return API_KEY;
  const u = detUnit(exec.vu.idInTest, exec.vu.iterationInScenario);
  let lo = 0;
  let hi = zipfCdf.length - 1;
  while (lo < hi) {
    const mid = (lo + hi) >>> 1;
    if (u <= zipfCdf[mid]) hi = mid;
    else lo = mid + 1;
  }
  return keyPool[lo];
}

export function keyPoolSize() {
  return keyPool.length;
}

// Custom metrics: gateway timing headers, SSE streaming dynamics, and HTTP status breakdown.
export const gatewayOverhead = new Trend('gateway_overhead_ms', true);
export const upstreamTtfb = new Trend('upstream_ttfb_ms', true);
export const streamTtft = new Trend('stream_ttft_ms', true);
export const streamTpot = new Trend('stream_tpot_ms', true);
export const streamDelivery = new Trend('stream_delivery_ms', true);
export const streamClumped = new Counter('stream_clumped_responses');
export const status2xx = new Counter('status_2xx');
export const status429 = new Counter('status_429');
export const status4xx = new Counter('status_4xx_other');
export const status5xx = new Counter('status_5xx');
export const statusNet = new Counter('status_network_error');

const PROMPT_BYTES = envInt('PROMPT_BYTES', 512);
const MAX_TOKENS = envInt('MAX_TOKENS', 256);
const PROMPT = 'lorem ipsum dolor sit amet '.repeat(Math.ceil(PROMPT_BYTES / 27)).slice(0, PROMPT_BYTES);

export function chatBody(model, stream) {
  const body = {
    model,
    stream,
    max_tokens: MAX_TOKENS,
    messages: [
      { role: 'system', content: 'You are a load-test target.' },
      { role: 'user', content: PROMPT },
    ],
  };
  if (stream) body.stream_options = { include_usage: true };
  return JSON.stringify(body);
}

export function messagesBody(model, stream) {
  return JSON.stringify({
    model,
    stream,
    max_tokens: MAX_TOKENS,
    system: 'You are a load-test target.',
    messages: [{ role: 'user', content: PROMPT }],
  });
}

export function responsesBody(model, stream) {
  return JSON.stringify({
    model,
    stream,
    max_output_tokens: MAX_TOKENS,
    instructions: 'You are a load-test target.',
    input: PROMPT,
  });
}

// Build a realistic large agentic payload (multi-turn conversation + N JSON
// Schema tool definitions) sized close to targetBytes, allocated once in init.
export function buildAgenticBody(model, stream, targetBytes = 65536, toolCount = 24) {
  const tools = [];
  for (let i = 0; i < toolCount; i++) {
    tools.push({
      type: 'function',
      function: {
        name: `workspace_tool_${String(i).padStart(2, '0')}`,
        description: `Execute structured domain operation #${i} with schema validation, filtering, pagination, and audit metadata.`,
        parameters: {
          type: 'object',
          additionalProperties: false,
          required: ['query', 'limit'],
          properties: {
            query: { type: 'string', description: 'Primary search or execution expression for the tool.' },
            limit: { type: 'integer', minimum: 1, maximum: 100, default: 10 },
            filters: {
              type: 'object',
              properties: {
                region: { type: 'string', enum: ['eu-central', 'us-east', 'ap-northeast'] },
                include_archived: { type: 'boolean', default: false },
                tags: { type: 'array', items: { type: 'string' } },
              },
            },
          },
        },
      },
    });
  }

  const messages = [
    {
      role: 'system',
      content: 'You are an autonomous software engineering agent operating over a multi-service repository with strict tool schemas.',
    },
  ];
  const draft = JSON.stringify({ model, stream, max_tokens: MAX_TOKENS, tools, messages });
  const remaining = Math.max(512, targetBytes - draft.length);
  const turns = 8;
  const perTurn = Math.max(64, Math.floor(remaining / turns) - 48);
  const chunk = 'const status = await service.verifyIntegrity(context, payload); '.repeat(Math.ceil(perTurn / 64)).slice(0, perTurn);
  for (let t = 0; t < turns; t++) {
    messages.push({
      role: t % 2 === 0 ? 'user' : 'assistant',
      content: `[turn ${t + 1}] ${chunk}`,
    });
  }
  messages.push({ role: 'user', content: 'Run workspace_tool_00 to verify the benchmark state.' });
  const body = { model, stream, max_tokens: MAX_TOKENS, tools, messages };
  if (stream) body.stream_options = { include_usage: true };
  return JSON.stringify(body);
}

const TIMEOUT = envStr('REQUEST_TIMEOUT', '120s');

export function headerValue(headers, name) {
  const wanted = name.toLowerCase();
  for (const [key, value] of Object.entries(headers || {})) {
    if (key.toLowerCase() === wanted) return value;
  }
  return undefined;
}

function parseServerTiming(value) {
  const out = {};
  if (!value) return out;
  for (const part of value.split(',')) {
    const m = part.trim().match(/^([a-z]+);dur=([0-9.]+)$/);
    if (m) out[m[1]] = parseFloat(m[2]);
  }
  return out;
}

function countSseDataFrames(body) {
  if (!body) return 0;
  let count = 0;
  let idx = 0;
  while (true) {
    const found = body.indexOf('data: ', idx);
    if (found === -1) break;
    if (!body.startsWith('data: [DONE]', found)) count++;
    idx = found + 6;
  }
  return count;
}

function verifyBodyComplete(dialect, stream, body) {
  if (!body) return false;
  if (!stream) {
    if (dialect === 'messages') {
      return body.includes('"type":"message"') || body.includes('"type": "message"');
    }
    if (dialect === 'responses') {
      return body.includes('"object":"response"') || body.includes('"object": "response"');
    }
    return body.includes('"choices"');
  }
  if (dialect === 'messages') {
    return body.includes('message_stop');
  }
  if (dialect === 'responses') {
    return body.includes('response.completed') || body.includes('response.output_text.done');
  }
  return body.includes('data: [DONE]') || body.includes('"finish_reason"');
}

// Unified request driver across `chat`, `messages`, and `responses` dialects
// (stream and non-stream), recording timing headers, SSE TTFT/TPOT, chunk
// clumping on paced streams, and HTTP status breakdown.
export function dialectRequest(base, dialect, model, stream, opts = {}) {
  const key = opts.apiKey !== undefined ? opts.apiKey : pickApiKey();
  const headers = { 'Content-Type': 'application/json', ...extraHeaders };
  if (base === GATEWAY && key) {
    headers.Authorization = `Bearer ${key}`;
    if (dialect === 'messages') headers['x-api-key'] = key;
  }
  if (dialect === 'messages') {
    headers['anthropic-version'] = '2023-06-01';
    Object.assign(headers, messagesExtraHeaders);
  } else if (dialect === 'responses') {
    Object.assign(headers, responsesExtraHeaders);
  }
  if (opts.headers) Object.assign(headers, opts.headers);

  let path = opts.path;
  if (!path) {
    if (dialect === 'messages') path = envStr('MESSAGES_PATH', '/v1/messages');
    else if (dialect === 'responses') path = envStr('RESPONSES_PATH', '/v1/responses');
    else path = envStr('CHAT_PATH', '/v1/chat/completions');
  }

  let payload = opts.body;
  if (!payload) {
    if (dialect === 'messages') payload = messagesBody(model, stream);
    else if (dialect === 'responses') payload = responsesBody(model, stream);
    else payload = chatBody(model, stream);
  }

  const expected = opts.allow429
    ? http.expectedStatuses({ min: 200, max: 299 }, 429)
    : http.expectedStatuses({ min: 200, max: 299 });

  const res = http.post(`${base}${path}`, payload, {
    headers,
    timeout: TIMEOUT,
    responseCallback: expected,
  });

  if (res.status === 0) statusNet.add(1);
  else if (res.status < 300) status2xx.add(1);
  else if (res.status === 429) status429.add(1);
  else if (res.status < 500) status4xx.add(1);
  else status5xx.add(1);

  if (res.status >= 200 && res.status < 300) {
    const st = parseServerTiming(headerValue(res.headers, 'Server-Timing'));
    if (st.gateway !== undefined) gatewayOverhead.add(st.gateway);
    if (st.upstream !== undefined) upstreamTtfb.add(st.upstream);
    if (st.gateway === undefined) {
      const lt = parseFloat(headerValue(res.headers, 'x-litellm-overhead-duration-ms'));
      if (!Number.isNaN(lt)) gatewayOverhead.add(lt);
    }

    if (stream) {
      const ttft = res.timings.waiting;
      const recv = res.timings.receiving;
      const frames = countSseDataFrames(res.body);
      const tokenChunks = Math.max(1, frames - 2);
      streamTtft.add(ttft);
      streamDelivery.add(recv);
      if (tokenChunks > 1) {
        streamTpot.add(recv / (tokenChunks - 1));
      }
      // On paced upstream profiles (e.g. fake-realistic: 300ms TTFT + 2000ms
      // token pacing), a proxy that buffers the whole SSE stream before
      // flushing turns `waiting` into ~2300ms and `receiving` into <15ms.
      if (tokenChunks >= 10 && ttft > 250 && recv < 15) {
        streamClumped.add(1);
      }
    }
  }

  const checkName = opts.checkName || 'complete answer';
  const checks = opts.allow429
    ? {
        'status is 2xx or 429': (r) => (r.status >= 200 && r.status < 300) || r.status === 429,
        [checkName]: (r) => (r.status === 429 ? true : r.status >= 200 && r.status < 300 && verifyBodyComplete(dialect, stream, r.body)),
      }
    : {
        'status is 2xx': (r) => r.status >= 200 && r.status < 300,
        [checkName]: (r) => r.status >= 200 && r.status < 300 && verifyBodyComplete(dialect, stream, r.body),
      };
  check(res, checks);
  return res;
}

export function chat(base, model, stream, opts = {}) {
  return dialectRequest(base, 'chat', model, stream, opts);
}

export const TREND_STATS = ['avg', 'min', 'med', 'max', 'p(90)', 'p(95)', 'p(99)', 'p(99.9)', 'count'];

export function reportThresholds(filter) {
  const f = `{${filter}}`;
  return {
    [`http_req_duration${f}`]: ['max>=0'],
    [`http_req_waiting${f}`]: ['max>=0'],
    [`http_req_receiving${f}`]: ['max>=0'],
    [`http_req_failed${f}`]: ['rate>=0'],
    [`http_reqs${f}`]: ['count>=0'],
    [`gateway_overhead_ms${f}`]: ['max>=0'],
    [`upstream_ttfb_ms${f}`]: ['max>=0'],
    [`stream_ttft_ms${f}`]: ['max>=0'],
    [`stream_tpot_ms${f}`]: ['max>=0'],
    [`stream_delivery_ms${f}`]: ['max>=0'],
    [`stream_clumped_responses${f}`]: ['count>=0'],
    [`status_2xx${f}`]: ['count>=0'],
    [`status_429${f}`]: ['count>=0'],
    [`status_4xx_other${f}`]: ['count>=0'],
    [`status_5xx${f}`]: ['count>=0'],
    [`status_network_error${f}`]: ['count>=0'],
  };
}

export function sloThresholds(filter, defaultP99Ms) {
  const f = `{${filter}}`;
  const t = {};
  t[`http_req_failed${f}`] = [`rate<=${envFloat('SLO_ERROR_RATE', 0.01)}`];
  t[`http_req_duration${f}`] = [`p(99)<=${envInt('SLO_P99_MS', defaultP99Ms)}`];
  return t;
}

export function completeCheckThreshold(checkName = 'complete answer') {
  const minRate = 1 - envFloat('SLO_ERROR_RATE', 0.01);
  return { [`checks{check:"${checkName}",phase:main}`]: [`rate>=${minRate}`] };
}

export function mergeThresholds(...maps) {
  const out = {};
  for (const m of maps) {
    for (const [k, v] of Object.entries(m)) out[k] = (out[k] || []).concat(v);
  }
  return out;
}

export function constantRateScenarios(fn, rate, duration, warmup, expectSeconds = 0.05) {
  const maxVUs = envInt('MAX_VUS', 2500);
  const littles = Math.ceil(rate * Math.max(expectSeconds, 0.1) * 2) + 10;
  const preAllocatedVUs = Math.min(maxVUs, envInt('PRE_VUS', littles));
  const scenarios = {};
  if (warmup > 0) {
    scenarios.warmup = {
      executor: 'constant-arrival-rate',
      exec: fn,
      rate,
      timeUnit: '1s',
      duration: `${warmup}s`,
      preAllocatedVUs,
      maxVUs,
      tags: { phase: 'warmup' },
    };
  }
  scenarios.main = {
    executor: 'constant-arrival-rate',
    exec: fn,
    rate,
    timeUnit: '1s',
    duration: `${duration}s`,
    startTime: `${warmup}s`,
    preAllocatedVUs,
    maxVUs,
    tags: { phase: 'main' },
  };
  return scenarios;
}

// The load levels of a ramp: LEVELS ("500,1000,2000") when set, otherwise the
// scenario's own list. Uneven steps keep a ramp short while still covering both
// slow and fast gateways; the result is then "at least this level, and less than
// the next one".
export function rampLevels(defaults) {
  const raw = envStr('LEVELS', '');
  const levels = raw ? raw.split(',').map((x) => Number(x.trim())) : defaults;
  if (!levels.length || levels.some((x, i) => !(x > 0) || (i > 0 && x <= levels[i - 1]))) {
    throw new Error(`LEVELS must be increasing positive numbers, got "${raw}"`);
  }
  return levels;
}

export function levelStages(levels, ramp, hold) {
  const stages = [];
  for (const target of levels) {
    if (ramp > 0) stages.push({ target, duration: `${ramp}s` });
    stages.push({ target, duration: `${hold}s` });
  }
  return stages;
}

export function levelPlan(levels, hold, labelFn) {
  return levels.map((target, step) => ({ step, label: labelFn(target), target, hold_seconds: hold }));
}

export function steppedStages(start, step, steps, ramp, hold) {
  const stages = [];
  for (let i = 0; i < steps; i++) {
    const level = start + i * step;
    if (ramp > 0) stages.push({ target: level, duration: `${ramp}s` });
    stages.push({ target: level, duration: `${hold}s` });
  }
  return stages;
}

export function tagStep(ramp, hold, steps) {
  const elapsed = (Date.now() - exec.scenario.startTime) / 1000;
  const period = ramp + hold;
  const idx = Math.min(steps - 1, Math.max(0, Math.floor(elapsed / period)));
  const within = elapsed - idx * period;
  exec.vu.metrics.tags.step = String(idx);
  exec.vu.metrics.tags.stage = within < ramp ? 'ramp' : 'hold';
}

export function stepThresholds(steps) {
  let t = {};
  for (let i = 0; i < steps; i++) {
    t = mergeThresholds(t, reportThresholds(`step:${i},stage:hold`));
  }
  return t;
}

// End a ramp early once it can teach nothing new. The result of a ramp is the
// first step that misses the SLO, so when that step AND the STOP_AFTER_FAILED - 1
// steps after it have run, the rest only burns time. Each step's SLO becomes an
// aborting threshold that is first evaluated that many steps after it started.
// k6 then exits 99, which run.sh treats as a result. STOP_AFTER_FAILED=0 disables.
export function stepAbortThresholds(steps, ramp, hold, defaultP99Ms) {
  const after = envInt('STOP_AFTER_FAILED', 3);
  const t = {};
  if (after <= 0) return t;
  for (let i = 0; i + after < steps; i++) {
    const f = `{step:${i},stage:hold}`;
    const delayAbortEval = `${(i + after) * (ramp + hold)}s`;
    t[`http_req_failed${f}`] = [{
      threshold: `rate<=${envFloat('SLO_ERROR_RATE', 0.01)}`, abortOnFail: true, delayAbortEval,
    }];
    t[`http_req_duration${f}`] = [{
      threshold: `p(99)<=${envInt('SLO_P99_MS', defaultP99Ms)}`, abortOnFail: true, delayAbortEval,
    }];
  }
  return t;
}

export function stepPlan(start, step, steps, hold, labelFn = null) {
  const out = [];
  for (let i = 0; i < steps; i++) {
    const target = start + i * step;
    out.push({
      step: i,
      label: labelFn ? labelFn(i, target) : String(i),
      target,
      hold_seconds: hold,
    });
  }
  return out;
}

export function summary(plan) {
  const full = Object.assign(
    { slo: { p99_ms: envInt('SLO_P99_MS', plan.default_p99_ms || 1000), error_rate: envFloat('SLO_ERROR_RATE', 0.01) } },
    plan,
  );
  return (data) => writeSummary(data, full);
}

function writeSummary(data, plan) {
  const out = {};
  const path = __ENV.SUMMARY_PATH;
  const runMs = data.state && data.state.testRunDurationMs;
  if (typeof runMs === 'number' && Number.isFinite(runMs)) {
    plan.started_epoch_ms = Date.now() - runMs;
  }
  data.loadtest_plan = plan;
  if (path) out[path] = JSON.stringify(data, null, 2);
  const m = data.metrics;
  const line = (name) => {
    const v = m[name] && m[name].values;
    if (!v) return '';
    return `${name}: ${Object.entries(v)
      .map(([k, x]) => `${k}=${typeof x === 'number' ? Math.round(x * 100) / 100 : x}`)
      .join(' ')}\n`;
  };
  out.stdout =
    '\n==== k6 summary (all phases; see report.md for the measured phase) ====\n' +
    [
      'http_reqs',
      'http_req_duration',
      'http_req_failed',
      'dropped_iterations',
      'gateway_overhead_ms',
      'stream_ttft_ms',
      'stream_tpot_ms',
      'vus_max',
    ]
      .map(line)
      .join('') +
    Object.entries(data.root_group.checks || {})
      .map(([, c]) => `check "${c.name}": ${c.passes} passed, ${c.fails} failed\n`)
      .join('');
  return out;
}
