# shellcheck shell=bash
# Target "kong", sourced by run.sh. Contract for every target:
#   TARGET_HEALTH_PATH     GET path answering 200 once the gateway serves
#   TARGET_START_TIMEOUT   seconds to wait for it after `compose up`
#   TARGET_METRICS_PATH    Prometheus text to snapshot around each run ("" = none)
#   target_build           build or pull the gateway image
#   target_mint_key        print a fresh API key for the load-test traffic
#   target_version         print a one-line version/image description
#
# Caveat for reading reports: Kong OSS exposes no Server-Timing and no
# x-litellm-overhead-duration-ms. The overhead columns stay empty; compare
# end-to-end latency and rate. This target measures plain Kong proxying with
# ai-proxy in "preserve" mode, not Kong AI Gateway 2.x (Konnect-only).

TARGET_HEALTH_PATH=/health
TARGET_START_TIMEOUT=120
TARGET_METRICS_PATH=""
TARGET_TIER=relay
TARGET_SUPPORTED_MODES="relay"
TARGET_STAT_SERVICES="gateway fake-llm"
TARGET_MEM_VAR=KONG_MEM
TARGET_MEM_DEFAULT=1g

# Kong OSS has no model failover (ai-proxy-advanced is Enterprise-only), so the
# failover scenario is skipped rather than run against a healthy upstream.
TARGET_SCENARIO_MODES=( 'failover:none' )

target_build() {
  # Pinned by digest in compose.yaml; nothing to compile locally.
  compose pull gateway
}

target_mint_key() {
  # Kong's jwt plugin reads Authorization: Bearer <token>, which is exactly
  # what the k6 scenarios send. HS256 with the Python standard library only.
  python3 - <<'PY'
import base64, hashlib, hmac, json, time

def b64(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()

header = b64(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode())
payload = b64(json.dumps({
    "iss": "loadtest-issuer",
    "sub": "loadtest",
    "exp": int(time.time()) + 86400,
}, separators=(",", ":")).encode())
signing_input = f"{header}.{payload}".encode()
signature = b64(hmac.new(b"loadtest-jwt-secret-for-kong-loadtest", signing_input, hashlib.sha256).digest())
print(f"{header}.{payload}.{signature}")
PY
}

target_mint_keys() {
  local count="${1:-100}"
  python3 - "$count" <<'PY'
import base64, hashlib, hmac, json, sys, time

count = int(sys.argv[1])
secret = b"loadtest-jwt-secret-for-kong-loadtest"

def b64(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()

header = b64(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode())
exp = int(time.time()) + 86400
tokens = []
for i in range(count):
    payload = b64(json.dumps({
        "iss": "loadtest-issuer",
        "sub": f"loadtest-{i:04d}",
        "jti": f"tok-{i:04d}",
        "exp": exp,
    }, separators=(",", ":")).encode())
    signing_input = f"{header}.{payload}".encode()
    sig = b64(hmac.new(secret, signing_input, hashlib.sha256).digest())
    tokens.append(f"{header}.{payload}.{sig}")
print(json.dumps(tokens))
PY
}

target_version() {
  echo "kong 3.9.5 OSS (kong@sha256:f39e2df1b00f…), DB-less, ai-proxy preserve"
}
