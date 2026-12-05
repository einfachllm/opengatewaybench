# shellcheck shell=bash
# Target "bifrost", sourced by run.sh. Contract for every target:
#   TARGET_HEALTH_PATH     GET path answering 200 once the gateway serves
#   TARGET_START_TIMEOUT   seconds to wait for it after `compose up`
#   TARGET_METRICS_PATH    Prometheus text to snapshot around each run ("" = none)
#   target_build           build or pull the gateway image
#   target_mint_key        print a fresh API key for the load-test traffic
#   target_version         print a one-line version/image description
#
# Bifrost's /metrics is behind dashboard auth (it answers 403 until a
# setup_token and an admin account exist), so there is nothing to snapshot
# without opening the dashboard. No overhead header either: compare
# end-to-end rate and latency.
#
# The virtual key is a fixed, non-secret value in config.json - like Kong's
# JWT secret - because Bifrost has no unauthenticated API to mint one per run.

TARGET_HEALTH_PATH=/health
# First boot runs the config-store migrations (~15 s); be generous.
TARGET_START_TIMEOUT=180
TARGET_METRICS_PATH=""
TARGET_SUPPORTED_MODES="relay governance"
TARGET_MEM_VAR=BIFROST_MEM
TARGET_MEM_DEFAULT=512m
# Bifrost exposes Anthropic's native Messages API under /anthropic_passthrough,
# not /v1/messages (which is 405 for POST).
TARGET_MESSAGES_K6_ENV=(
  'MESSAGES_PATH=/anthropic_passthrough/v1/messages'
  'MESSAGES_EXTRA_HEADERS={"Authorization":"Bearer sk-bf-anthropic-0123456789","x-bf-vk":"sk-bf-anthropic-0123456789","x-api-key":"sk-bf-anthropic-0123456789"}'
)

if [[ "${GATEWAY_MODE:-}" == "governance" ]]; then
  export BIFROST_CONFIG_FILE=config-governance.json
  TARGET_TIER=governance
  TARGET_STAT_SERVICES="gateway postgres fake-llm"
else
  export BIFROST_CONFIG_FILE=config.json
  TARGET_TIER=relay
  TARGET_STAT_SERVICES="gateway fake-llm"
fi

target_build() {
  # Pinned by digest in compose.yaml; nothing to compile locally.
  compose pull gateway
}

target_mint_key() {
  python3 - "$HERE/targets/bifrost/$BIFROST_CONFIG_FILE" <<'PY'
import json, sys
config = json.load(open(sys.argv[1]))
print(config["governance"]["virtual_keys"][0]["value"])
PY
}

target_mint_keys() {
  python3 - "$HERE/targets/bifrost/$BIFROST_CONFIG_FILE" <<'PY'
import json, sys
config = json.load(open(sys.argv[1]))
print(json.dumps([config["governance"]["virtual_keys"][0]["value"]]))
PY
}

target_version() {
  local log_desc="SQLite config store, request logging off"
  [[ "$TARGET_TIER" == "governance" ]] && log_desc="Postgres config+logs store, content logging off"
  echo "bifrost v2.7.0 OSS (maximhq/bifrost@sha256:5d36913f…), single process, virtual-key auth, ${log_desc}"
}
