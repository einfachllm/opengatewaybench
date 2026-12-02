// LiteLLM extra: non-streamed Anthropic Messages requests at a constant rate.
//
// Same load shape and prompt as scenario 01, but sends the Anthropic
// `/v1/messages` body instead of OpenAI `/v1/chat/completions`. That route is
// where LiteLLM's Rust migration is furthest along (the Dec 2026 milestone),
// so it is measured separately from the cross-target chat scenario.
//
// Target-specific on purpose: it is not picked up by `./run.sh suite`, which
// only runs numbered cross-target scenarios. Run it explicitly:
//   ./run.sh run litellm-messages -t litellm --repeat 3
//
// LiteLLM's config enables use_chat_completions_url_for_anthropic_messages,
// because fake-llm implements /chat/completions but not the Responses API that
// this route uses by default for openai/ deployments.
//
// Knobs: RATE (req/s, default 200), DURATION (s, default 120), WARMUP (s,
// default 30), MODEL (default fake-fast), PROMPT_BYTES, MAX_TOKENS, MAX_VUS,
// SLO_P99_MS (default 500), SLO_ERROR_RATE.

import http from 'k6/http';
import { check } from 'k6';
import {
  GATEWAY, envInt, envFloat, envStr, constantRateScenarios,
  mergeThresholds, reportThresholds, sloThresholds, summary, TREND_STATS,
  gatewayOverhead, upstreamTtfb, status2xx, status429, status4xx, status5xx,
  statusNet, headerValue,
} from './lib/common.js';

const RATE = envInt('RATE', 200);
const DURATION = envInt('DURATION', 120);
const WARMUP = envInt('WARMUP', 30);
const MODEL = envStr('MODEL', 'fake-fast');
const API_KEY = envStr('API_KEY', '');
const MAX_TOKENS = envInt('MAX_TOKENS', 256);
const PROMPT_BYTES = envInt('PROMPT_BYTES', 512);
const PROMPT = 'lorem ipsum dolor sit amet '.repeat(Math.ceil(PROMPT_BYTES / 27)).slice(0, PROMPT_BYTES);
// `complete message` also fails for a non-2xx response, so its pass rate is
// bounded by the configured HTTP error budget, not a separate fixed 99%.
const COMPLETE_RATE = 1 - envFloat('SLO_ERROR_RATE', 0.01);
const STARTED_EPOCH_MS = Date.now();

export const options = {
  scenarios: constantRateScenarios('run', RATE, DURATION, WARMUP),
  thresholds: mergeThresholds(
    reportThresholds('phase:main'),
    sloThresholds('phase:main', 500),
    // A 200 with the wrong body is not a successful message. k6 checks do not
    // affect the exit code unless a threshold says so.
    { 'checks{check:"complete message",phase:main}': [`rate>=${COMPLETE_RATE}`] },
  ),
  summaryTrendStats: TREND_STATS,
};

function parseServerTiming(value) {
  const out = {};
  if (!value) return out;
  for (const part of value.split(',')) {
    const m = part.trim().match(/^([a-z]+);dur=([0-9.]+)$/);
    if (m) out[m[1]] = parseFloat(m[2]);
  }
  return out;
}

function messages() {
  // Anthropic clients authenticate with x-api-key; LiteLLM also accepts the
  // OpenAI-style bearer, so send both to keep the request unambiguous.
  const headers = {
    'Content-Type': 'application/json',
    'anthropic-version': '2023-06-01',
    Authorization: `Bearer ${API_KEY}`,
    'x-api-key': API_KEY,
  };
  const body = JSON.stringify({
    model: MODEL,
    max_tokens: MAX_TOKENS,
    system: 'You are a load-test target.',
    messages: [{ role: 'user', content: PROMPT }],
  });
  const res = http.post(`${GATEWAY}/v1/messages`, body, {
    headers,
    timeout: envStr('REQUEST_TIMEOUT', '120s'),
    responseCallback: http.expectedStatuses({ min: 200, max: 299 }),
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
  }
  check(res, {
    'status is 2xx': (r) => r.status >= 200 && r.status < 300,
    'complete message': (r) => {
      if (r.status < 200 || r.status >= 300 || !r.body) return false;
      try {
        const parsed = JSON.parse(r.body);
        return parsed.type === 'message' && Array.isArray(parsed.content) && parsed.content.length > 0;
      } catch (err) {
        return false;
      }
    },
  });
  return res;
}

export function run() {
  messages();
}

export const handleSummary = summary({
  kind: 'constant',
  unit: 'req/s',
  target: RATE,
  main_seconds: DURATION,
  warmup_seconds: WARMUP,
  started_epoch_ms: STARTED_EPOCH_MS,
  model: MODEL,
  stream: false,
  endpoint: '/v1/messages',
  default_p99_ms: 500,
});
