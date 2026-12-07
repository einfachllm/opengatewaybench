# shellcheck shell=bash
# Target "litellm", sourced by run.sh. Contract for every target:
#   TARGET_HEALTH_PATH     GET path answering 200 once the proxy serves
#   TARGET_START_TIMEOUT   seconds to wait for it after `compose up`
#   TARGET_METRICS_PATH    Prometheus text to snapshot around each run ("" = none)
#   target_build           build or pull the gateway image
#   target_mint_key        print a fresh API key for the load-test traffic
#   target_version         print a one-line version/image description
#
# Caveat for reading reports: LiteLLM exposes
# `x-litellm-overhead-duration-ms` (all processing outside the provider
# call), einfachllm exposes `Server-Timing: gateway` (arrival until the
# upstream request is sent). The two overhead columns are not the same
# metric; compare end-to-end latency and rate instead.

TARGET_HEALTH_PATH=/health/liveliness
TARGET_START_TIMEOUT=180
TARGET_METRICS_PATH=""
TARGET_STAT_SERVICES="gateway postgres fake-llm"
# The proxy needs more than the profile's gateway budget; check() must count
# the same value compose applies.
TARGET_MEM_VAR=LITELLM_MEM
TARGET_MEM_DEFAULT=5g
TARGET_SUPPORTED_MODES="relay governance"

if [[ "${GATEWAY_MODE:-}" == "relay" ]]; then
  export LITELLM_CONFIG_FILE=config-relay.yaml
  TARGET_TIER=relay
else
  export LITELLM_CONFIG_FILE=config.yaml
  TARGET_TIER=governance
fi

# Rust fast path (LITELLM_RUST_FIRST=true, default on). In v1.112.0 the Rust
# forwarder admits only POST /v1/messages for Claude-on-Anthropic deployments
# whose config declares general_settings.master_key; every other route and
# model is forwarded to Python, and each response says which served it in
# `x-litellm-gateway` (rust, or python; reason=...).
#
# The Rust path cannot honour use_chat_completions_url_for_anthropic_messages,
# and it refuses a config that contains any non-Claude deployment. The chat and
# Messages scenarios therefore use different files: 01/02/04 keep the
# OpenAI-compatible configs (and stay on Python, so their numbers remain
# comparable with the Dec 5 run), while 08/09 mount a Claude-only config and
# are served in Rust.
#
# Rust also refuses `disable_spend_logs`/`disable_error_logs`, which are exactly
# what the relay tier requires (zero DB rows per request). So the Messages path
# cannot be measured in the relay tier: it is governance-only, and a relay
# campaign skips litellm for 08/09 instead of reporting a tier it cannot honour.
export LITELLM_RUST_FIRST="${LITELLM_RUST_FIRST:-true}"

TARGET_SCENARIO_MODES=( 'messages:governance' )

# The Messages scenarios need a Claude-only config for the Rust path (see
# config-rust-messages.yaml); run_once() switches the mounted file for a
# *messages* scenario only, and restores it afterwards.
TARGET_MESSAGES_CONFIG_ENV=( LITELLM_CONFIG_FILE config-rust-messages.yaml )

export LITELLM_WORKERS="${LITELLM_WORKERS:-$(python3 -c 'import math,os; print(max(1, int(math.floor(float(os.environ.get("GATEWAY_CPUS","1"))))))')}"

LITELLM_ALL_MODELS='["fake-fast","fake-realistic","fake-slow","fake-flaky","fake-limited","fake-failover","fake-tools","fake-brownout","fake-stream-drop","claude-fake"]'

target_build() {
  # Pinned by digest in compose.yaml; nothing to compile locally.
  compose pull gateway
}

target_pre_up() {
  # Virtual-key endpoints need LiteLLM's tables. `run` starts the profiled
  # service even without --profile tools.
  compose run --rm migrations
}

target_mint_key() {
  local resp
  resp="$(curl -fsS -X POST "http://127.0.0.1:$GATEWAY_PORT/key/generate" \
    -H "Authorization: Bearer $MASTER_KEY" -H 'Content-Type: application/json' \
    -d "{\"models\":$LITELLM_ALL_MODELS}")" \
    || die "minting a LiteLLM key failed (did the migrations run?)"
  python3 -c 'import json,sys; print(json.load(sys.stdin)["key"])' <<<"$resp"
}

target_mint_keys() {
  local count="${1:-100}"
  python3 - "$GATEWAY_PORT" "$MASTER_KEY" "$count" "$LITELLM_ALL_MODELS" <<'PY'
import http.client, json, sys

port, master_key, count, models_json = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), sys.argv[4]
models = json.loads(models_json)
conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
headers = {"Authorization": f"Bearer {master_key}", "Content-Type": "application/json"}
body = json.dumps({"models": models})
keys = []
for i in range(count):
    conn.request("POST", "/key/generate", body=body, headers=headers)
    resp = conn.getresponse()
    raw = resp.read()
    if resp.status >= 300:
        raise SystemExit(f"POST /key/generate #{i} -> {resp.status}: {raw.decode(errors='replace')}")
    keys.append(json.loads(raw)["key"])
conn.close()
print(json.dumps(keys))
PY
}

target_query_usage() {
  if [[ "$TARGET_TIER" == "relay" ]]; then
    echo '{"supported": false, "reason": "spend_logs_disabled_in_relay_mode"}'
    return 0
  fi
  local row
  row="$(compose exec -T postgres psql -U einfachllm -d einfachllm -At -c \
    'SELECT COUNT(*), COALESCE(SUM(prompt_tokens),0), COALESCE(SUM(completion_tokens),0), COALESCE(SUM(total_tokens),0) FROM "LiteLLM_SpendLogs";' 2>/dev/null || true)"
  python3 - "$row" <<'PY'
import json, sys
raw = sys.argv[1].strip()
parts = raw.split("|") if raw else []
if len(parts) == 4:
    print(json.dumps({
        "supported": True,
        "table": "LiteLLM_SpendLogs",
        "rows": int(parts[0]),
        "prompt_tokens": int(parts[1]),
        "completion_tokens": int(parts[2]),
        "total_tokens": int(parts[3]),
    }))
else:
    print(json.dumps({"supported": False}))
PY
}

target_version() {
  local mode_desc="spend logs on"
  [[ "$TARGET_TIER" == "relay" ]] && mode_desc="spend logs off"
  echo "litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…), workers=${LITELLM_WORKERS}, ${mode_desc}"
}
