# shellcheck shell=bash
# Target "new-api", sourced by run.sh. Contract for every target:
#   TARGET_HEALTH_PATH     GET path answering 200 once the gateway serves
#   TARGET_START_TIMEOUT   seconds to wait for it after `compose up`
#   TARGET_METRICS_PATH    Prometheus text to snapshot around each run ("" = none)
#   target_build           build or pull the gateway image
#   target_mint_key        print a fresh API key for the load-test traffic
#   target_version         print a one-line version/image description
#
# New API has no config file: a fresh SQLite database needs one OpenAI-type
# channel pointing at fake-llm and one user token. Both are created here via
# the Admin API after the gateway is up (target_mint_key runs before smoke).
# Caveat: no overhead header is exposed; compare end-to-end rate and latency.

TARGET_HEALTH_PATH=/api/status
TARGET_START_TIMEOUT=120
TARGET_METRICS_PATH=""
TARGET_TIER=governance
TARGET_SUPPORTED_MODES="governance"
# Consume logs and the token cache live in Postgres; the gateway's own CPU is
# only part of what this target costs.
TARGET_STAT_SERVICES="gateway postgres fake-llm"
TARGET_MEM_VAR=NEWAPI_MEM
TARGET_MEM_DEFAULT=1g

target_build() {
  # Pinned by digest in compose.yaml; nothing to compile locally.
  compose pull gateway
}

target_mint_key() {
  local key
  key="$(python3 - <<'PY'
import json, os, time, urllib.error, urllib.request

base = "http://127.0.0.1:" + os.environ.get("GATEWAY_PORT", "8000")
models = "fake-fast,fake-realistic,fake-slow,fake-flaky,fake-limited,fake-tools,fake-brownout,fake-stream-drop"
root_password = "loadtest-password-0123456789"


def call(method, path, body=None, token=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    request = urllib.request.Request(base + path, data=data, method=method, headers=headers)
    with urllib.request.urlopen(request, timeout=20) as response:
        result = json.load(response)
    if not result.get("success", False):
        raise RuntimeError(f"{method} {path}: {result.get('message', result)}")
    return result.get("data")


# The status endpoint is up before the schema/seed has settled.
for _ in range(60):
    try:
        call("GET", "/api/status")
        break
    except (urllib.error.URLError, OSError):
        time.sleep(1)
else:
    raise RuntimeError("new-api never became ready for seeding")

if not call("GET", "/api/status")["setup"]:
    call("POST", "/api/setup", {
        "username": "root",
        "password": root_password,
        "confirmPassword": root_password,
        "SelfUseModeEnabled": True,
        "DemoSiteEnabled": False,
    })

access = call("POST", "/api/user/login", {"username": "root", "password": root_password})["access_token"]

call("POST", "/api/channel/", {
    "mode": "single",
    "channel": {
        "name": "loadtest-fake",
        "type": 1,  # OpenAI-compatible
        "key": "fake-key",
        "base_url": "http://fake-llm:9000",
        "models": models,
        "group": "default",
        "status": 1,
    },
}, access)

# Failover scenario: one retry, and a higher-priority channel that maps the
# model to the flaky upstream before the healthy one.
for label, upstream, priority in (("primary", "fake-flaky", 10), ("fallback", "fake-fast", 0)):
    call("POST", "/api/channel/", {
        "mode": "single",
        "channel": {
            "name": "loadtest-failover-" + label,
            "type": 1,
            "key": "fake-key",
            "base_url": "http://fake-llm:9000",
            "models": "fake-failover",
            "model_mapping": json.dumps({"fake-failover": upstream}),
            "priority": priority,
            "group": "default",
            "status": 1,
        },
    }, access)
call("PUT", "/api/option/", {"key": "RetryTimes", "value": "1"}, access)

name = "loadtest-" + str(int(time.time()))
call("POST", "/api/token/", {
    "name": name,
    "unlimited_quota": True,
    "remain_quota": 0,
    "expired_time": -1,
    "model_limits_enabled": False,
    "group": "default",
}, access)

page = call("GET", "/api/token/", token=access)
items = page["items"] if isinstance(page, dict) and "items" in page else page
token_id = [t["id"] for t in items if t.get("name") == name][-1]
key = call("POST", f"/api/token/{token_id}/key", {}, access)["key"]

# Channel abilities are synced into the in-memory cache asynchronously; a
# request immediately after creation can hit "no available channel".
body = json.dumps({
    "model": "fake-fast",
    "max_tokens": 1,
    "messages": [{"role": "user", "content": "ready"}],
}).encode()
for _ in range(60):
    request = urllib.request.Request(
        base + "/v1/chat/completions", data=body, method="POST",
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + key},
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            if response.status == 200:
                break
    except (urllib.error.URLError, OSError):
        pass
    time.sleep(1)
else:
    raise RuntimeError("new-api never routed to the fake channel")

print(key)
PY
  )" || die "seeding new-api failed"
  # A virtual token with unlimited quota still spends from the root wallet.
  # Remove billing as a test variable, as the other targets do by omitting
  # limit policies.
  compose exec -T postgres psql -U einfachllm -d einfachllm \
    -c "UPDATE users SET quota = 1000000000000 WHERE id = 1;" >/dev/null 2>&1 \
    || die "raising the load-test wallet failed"
  printf '%s\n' "$key"
}

target_mint_keys() {
  local count="${1:-100}"
  python3 - "$GATEWAY_PORT" "$count" <<'PY'
import http.client, json, sys, time

port, count = int(sys.argv[1]), int(sys.argv[2])
root_password = "loadtest-password-0123456789"
conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)

def call(method, path, body=None, token=None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    conn.request(method, path, body=data, headers=headers)
    resp = conn.getresponse()
    raw = resp.read()
    parsed = json.loads(raw)
    if not parsed.get("success", False):
        raise SystemExit(f"{method} {path}: {parsed}")
    return parsed.get("data")

access = call("POST", "/api/user/login", {"username": "root", "password": root_password})["access_token"]
stamp = int(time.time())
names = []
for i in range(count):
    nm = f"ltpool-{stamp}-{i:04d}"
    names.append(nm)
    call("POST", "/api/token/", {
        "name": nm,
        "unlimited_quota": True,
        "remain_quota": 0,
        "expired_time": -1,
        "model_limits_enabled": False,
        "group": "default",
    }, access)

page = call("GET", f"/api/token/?p=1&size={count + 50}", token=access)
items = page["items"] if isinstance(page, dict) and "items" in page else page
by_name = {t.get("name"): t["id"] for t in items}
keys = []
for nm in names:
    tid = by_name[nm]
    keys.append(call("POST", f"/api/token/{tid}/key", {}, access)["key"])
conn.close()
print(json.dumps(keys))
PY
}

target_query_usage() {
  local row
  row="$(compose exec -T postgres psql -U einfachllm -d einfachllm -At -c \
    'SELECT COUNT(*), COALESCE(SUM(prompt_tokens),0), COALESCE(SUM(completion_tokens),0), COALESCE(SUM(prompt_tokens + completion_tokens),0) FROM logs WHERE type = 2;' 2>/dev/null || true)"
  python3 - "$row" <<'PY'
import json, sys
raw = sys.argv[1].strip()
parts = raw.split("|") if raw else []
if len(parts) == 4:
    print(json.dumps({
        "supported": True,
        "table": "logs",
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
  echo "new-api v1.0.0-rc.53 (calciumion/new-api@sha256:23e75ce025da…)"
}
