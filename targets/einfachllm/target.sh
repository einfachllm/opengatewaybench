# shellcheck shell=bash
# Target "einfachllm", sourced by run.sh. Contract for every target:
#   TARGET_HEALTH_PATH     GET path answering 200 once the gateway serves
#   TARGET_START_TIMEOUT   seconds to wait for it after `compose up`
#   TARGET_METRICS_PATH    Prometheus text to snapshot around a run ("" = none)
#   target_build           build or pull the gateway image
#   target_mint_key        print a fresh API key for the load-test traffic
#   target_version         print a one-line version/image description

TARGET_HEALTH_PATH=/health
TARGET_START_TIMEOUT=120
TARGET_METRICS_PATH=/metrics
TARGET_TIER=governance
TARGET_SUPPORTED_MODES="governance"
# Single-replica runs expose port 8000 directly (parity with every other
# target: no extra nginx hop or extra core). Multi-replica runs add gateway-lb.
if ((${REPLICAS:-1} > 1)); then
  TARGET_LB_SERVICE=gateway-lb
  TARGET_STAT_SERVICES="gateway postgres fake-llm redis gateway-lb k6"
else
  TARGET_LB_SERVICE=""
  TARGET_STAT_SERVICES="gateway postgres fake-llm redis k6"
fi

target_build() {
  # Pinned by digest in compose.yaml; nothing to compile locally.
  if ((${REPLICAS:-1} > 1)); then
    compose pull gateway redis gateway-lb
  else
    compose pull gateway redis
  fi
}

# Called by run.sh after Postgres is up and before the replicas start: seed the
# fresh database with a single replica, so three concurrent first starts cannot
# race the schema/seed transaction ("tables but no recorded schema version").
target_pre_up() {
  compose up -d --wait gateway
  compose rm -sf gateway >/dev/null
}

# Keys default to the `loadtest` team/user. Scenario 15 selects a different
# team (and that team's budget) via GATEWAY_TEAM / GATEWAY_USER, so a budget
# test never shares a ceiling with the throughput scenarios. These are read at
# CALL time (not source time) so run.sh can switch teams per scenario.
mint_team() { printf '%s' "${GATEWAY_TEAM:-loadtest}"; }
mint_user() { printf '%s' "${GATEWAY_USER:-loadtest-svc}"; }

target_mint_key() {
  local resp team user
  team="$(mint_team)"; user="$(mint_user)"
  resp="$(curl -fsS -X POST "http://127.0.0.1:$GATEWAY_PORT/admin/keys" \
    -H "Authorization: Bearer $MASTER_KEY" -H 'Content-Type: application/json' \
    -d "{\"team_id\":\"$team\",\"user_id\":\"$user\",\"name\":\"loadtest-$(date -u +%Y%m%dT%H%M%SZ)\"}")" \
    || die "minting an API key failed (is the tenancy seeded? see targets/einfachllm/config/einfachllm.yaml)"
  python3 -c 'import json,sys; print(json.load(sys.stdin)["key"])' <<<"$resp"
}

target_mint_keys() {
  local count="${1:-100}"
  python3 - "$GATEWAY_PORT" "$MASTER_KEY" "$count" "$(mint_team)" "$(mint_user)" <<'PY'
import http.client, json, sys, time

port, master_key, count = int(sys.argv[1]), sys.argv[2], int(sys.argv[3])
team, user = sys.argv[4], sys.argv[5]
conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
headers = {"Authorization": f"Bearer {master_key}", "Content-Type": "application/json"}
stamp = int(time.time())
keys = []
for i in range(count):
    body = json.dumps({"team_id": team, "user_id": user, "name": f"lt-{stamp}-{i:04d}"})
    conn.request("POST", "/admin/keys", body=body, headers=headers)
    resp = conn.getresponse()
    raw = resp.read()
    if resp.status >= 300:
        raise SystemExit(f"POST /admin/keys #{i} -> {resp.status}: {raw.decode(errors='replace')}")
    keys.append(json.loads(raw)["key"])
conn.close()
print(json.dumps(keys))
PY
}

target_query_usage() {
  local meta
  meta="$(compose exec -T postgres psql -U einfachllm -d einfachllm -At -c "
    SELECT c1.table_name || '|' || c1.column_name || '|' || c2.column_name
    FROM information_schema.columns c1
    JOIN information_schema.columns c2
      ON c1.table_schema = c2.table_schema AND c1.table_name = c2.table_name
    WHERE c1.table_schema = 'public'
      AND ((c1.column_name = 'prompt_tokens' AND c2.column_name = 'completion_tokens')
        OR (c1.column_name = 'input_tokens' AND c2.column_name = 'output_tokens')
        OR (c1.column_name = 'tokens_in' AND c2.column_name = 'tokens_out'))
      AND c1.table_name NOT LIKE '%daily%'
      AND c1.table_name NOT LIKE '%hourly%'
      AND c1.table_name NOT LIKE '%monthly%'
    ORDER BY
      CASE WHEN c1.table_name IN ('usage_events', 'usage_logs', 'request_logs', 'inference_logs', 'requests', 'spend_logs') THEN 0 ELSE 1 END,
      c1.table_name
    LIMIT 1;
  " 2>/dev/null | head -n1 || true)"
  if [[ -z "$meta" ]]; then
    echo '{"supported": false}'
    return 0
  fi
  local tbl pcol ccol row
  IFS='|' read -r tbl pcol ccol <<<"$meta"
  # Sum cost too when the table exposes it (usage_logs does); it is optional so
  # older/renamed tables still reconcile tokens.
  local cost_sel="0"
  local cost_col
  cost_col="$(compose exec -T postgres psql -U einfachllm -d einfachllm -At -c \
    "SELECT column_name FROM information_schema.columns WHERE table_schema='public' AND table_name='$tbl' AND column_name='cost' LIMIT 1;" 2>/dev/null | head -n1 || true)"
  [[ -n "$cost_col" ]] && cost_sel="COALESCE(SUM(\"cost\"),0)"
  row="$(compose exec -T postgres psql -U einfachllm -d einfachllm -At -c \
    "SELECT COUNT(*), COALESCE(SUM(\"$pcol\"),0), COALESCE(SUM(\"$ccol\"),0), $cost_sel FROM \"$tbl\";" 2>/dev/null | head -n1 || true)"
  python3 - "$tbl" "$row" <<'PY'
import json, sys
tbl, raw = sys.argv[1], sys.argv[2].strip()
parts = raw.split("|") if raw else []
if len(parts) >= 3:
    rows, pt, ct = int(parts[0]), int(parts[1]), int(parts[2])
    out = {
        "supported": True,
        "table": tbl,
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
  echo "einfachllm v0.4.0 (ghcr.io/einfachllm/einfachllm@sha256:8cfb0bc3…)"
}
