# shellcheck shell=bash
# Target "agentgateway", sourced by run.sh. Contract for every target:
#   TARGET_HEALTH_PATH     GET path answering 200 once the gateway serves
#   TARGET_START_TIMEOUT   seconds to wait for it after `compose up`
#   TARGET_METRICS_PATH    Prometheus text to snapshot around a run ("" = none)
#   target_build           build or pull the gateway image
#   target_mint_key        print a fresh API key for the load-test traffic
#   target_version         print a one-line version/image description
#
# agentgateway has no /metrics on the proxy port: its Prometheus endpoint is the
# stats listener on :15020, which is only reachable inside the container. There
# is no per-target overhead header either (LLM latency is visible in request_logs
# for the governance tier), so TARGET_METRICS_PATH stays empty and reports show
# end-to-end rate and latency only.
#
# Relay vs governance is the presence of config.database: relay writes zero rows
# per request, governance writes one request_logs row per LLM request. The
# per-request write is exactly what the strict tier split keys on.

TARGET_HEALTH_PATH=/health
# First boot migrates the request_logs schema when a database is configured.
TARGET_START_TIMEOUT=120
TARGET_METRICS_PATH=""
TARGET_SUPPORTED_MODES="relay governance"
TARGET_MEM_VAR=AGENTGATEWAY_MEM
TARGET_MEM_DEFAULT=512m

if [[ "${GATEWAY_MODE:-}" == "governance" ]]; then
  export AGENTGATEWAY_CONFIG_FILE=config-governance.yaml
  TARGET_FAILOVER_CONFIG_ENV=( AGENTGATEWAY_CONFIG_FILE config-governance-failover.yaml )
  TARGET_TIER=governance
  TARGET_STAT_SERVICES="gateway postgres fake-llm"
else
  export AGENTGATEWAY_CONFIG_FILE=config.yaml
  TARGET_FAILOVER_CONFIG_ENV=( AGENTGATEWAY_CONFIG_FILE config-failover.yaml )
  TARGET_TIER=relay
  TARGET_STAT_SERVICES="gateway fake-llm"
fi

target_build() {
  # Pinned by digest in compose.yaml; nothing to compile locally.
  compose pull gateway
}

# Fixed, non-secret key from the config (strict virtual-key auth). There is no
# unauthenticated mint API to call per run, as with Bifrost and Kong.
target_mint_key() {
  echo "agw-loadtest-key-0123456789"
}

target_mint_keys() {
  echo '["agw-loadtest-key-0123456789"]'
}

target_query_usage() {
  local row
  row="$(compose exec -T postgres psql -U einfachllm -d einfachllm -At -c \
    'SELECT COUNT(*), COALESCE(SUM(input_tokens),0), COALESCE(SUM(output_tokens),0), COALESCE(SUM(cost),0) FROM request_logs;' 2>/dev/null | head -n1 || true)"
  python3 - "$row" <<'PY'
import json, sys
raw = sys.argv[1].strip()
parts = raw.split("|") if raw else []
if len(parts) >= 3:
    rows, pt, ct = int(parts[0]), int(parts[1]), int(parts[2])
    out = {
        "supported": True,
        "table": "request_logs",
        "rows": rows,
        "prompt_tokens": pt,
        "completion_tokens": ct,
        "total_tokens": pt + ct,
    }
    if len(parts) >= 4:
        try:
            out["cost"] = float(parts[3])
        except ValueError:
            pass
    print(json.dumps(out))
else:
    print(json.dumps({"supported": False}))
PY
}

target_version() {
  echo "agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, ${TARGET_TIER} tier"
}
