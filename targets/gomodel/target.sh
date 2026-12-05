# shellcheck shell=bash
# Target "gomodel", sourced by run.sh. Contract for every target:
#   TARGET_HEALTH_PATH     GET path answering 200 once the gateway serves
#   TARGET_START_TIMEOUT   seconds to wait for it after `compose up`
#   TARGET_METRICS_PATH    Prometheus text to snapshot around a run ("" = none)
#   TARGET_TIER            fairness tier this target is measured in
#   target_build           build or pull the gateway image
#   target_mint_key        print a fresh API key for the load-test traffic
#   target_mint_keys       optional: print a JSON array of N fresh keys
#   target_version         print a one-line version/image description
#
# GoModel is an OpenAI-compatible Go gateway (/v1) with a native Anthropic
# Messages route (/v1/messages) that translates to the configured OpenAI
# provider. Managed keys are issued by POST /admin/auth-keys with the master
# key; there is no inbound auth when the master key is unset, but the rig sets
# one so keys are real.
#
# Caveat for reading reports: this build exposes Prometheus metrics (opt-in via
# METRICS_ENABLED) but no Server-Timing/duration header on responses, so the
# gateway-overhead columns stay empty. Compare end-to-end rate and latency.

TARGET_HEALTH_PATH=/health
TARGET_START_TIMEOUT=180
TARGET_METRICS_PATH=/metrics
TARGET_SUPPORTED_MODES="relay governance"

if [[ "${GATEWAY_MODE:-}" == "relay" ]]; then
  export GOMODEL_STORAGE_TYPE=sqlite
  export GOMODEL_LOGGING_ENABLED=false
  export GOMODEL_USAGE_ENABLED=false
  TARGET_TIER=relay
  TARGET_STAT_SERVICES="gateway fake-llm"
else
  export GOMODEL_STORAGE_TYPE=postgresql
  export GOMODEL_LOGGING_ENABLED=true
  export GOMODEL_USAGE_ENABLED=true
  TARGET_TIER=governance
  TARGET_STAT_SERVICES="gateway postgres fake-llm"
fi

target_build() {
  # Pinned by digest in compose.yaml; nothing to compile locally.
  compose pull gateway
}

target_mint_key() {
  local resp
  resp="$(curl -fsS -X POST "http://127.0.0.1:$GATEWAY_PORT/admin/auth-keys" \
    -H "Authorization: Bearer $MASTER_KEY" -H 'Content-Type: application/json' \
    -d "{\"name\":\"loadtest-$(date -u +%Y%m%dT%H%M%SZ)\",\"user_path\":\"/loadtest\"}")" \
    || die "minting a GoModel key failed (did the gateway start with GOMODEL_MASTER_KEY set?)"
  python3 -c 'import json,sys; print(json.load(sys.stdin)["value"])' <<<"$resp"
}

target_mint_keys() {
  local count="${1:-100}"
  python3 - "$GATEWAY_PORT" "$MASTER_KEY" "$count" <<'PY'
import http.client, json, sys, time

port, master_key, count = int(sys.argv[1]), sys.argv[2], int(sys.argv[3])
conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
headers = {"Authorization": f"Bearer {master_key}", "Content-Type": "application/json"}
stamp = int(time.time())
keys = []
for i in range(count):
    body = json.dumps({"name": f"lt-{stamp}-{i:04d}", "user_path": "/loadtest"})
    conn.request("POST", "/admin/auth-keys", body=body, headers=headers)
    resp = conn.getresponse()
    raw = resp.read()
    if resp.status >= 300:
        raise SystemExit(f"POST /admin/auth-keys #{i} -> {resp.status}: {raw.decode(errors='replace')}")
    keys.append(json.loads(raw)["value"])
conn.close()
print(json.dumps(keys))
PY
}

target_version() {
  local mode_desc="Postgres usage+metadata logs on, bodies off"
  [[ "$TARGET_TIER" == "relay" ]] && mode_desc="SQLite auth only, logging+usage off"
  echo "GoModel v0.2.9 (enterpilot/gomodel@sha256:4ba44c41…), single Go binary, ${mode_desc}"
}
