# shellcheck shell=bash
# Target "portkey", sourced by run.sh. Contract for every target:
#   TARGET_HEALTH_PATH     GET path answering 200 once the gateway serves
#   TARGET_START_TIMEOUT   seconds to wait for it after `compose up`
#   TARGET_METRICS_PATH    Prometheus text to snapshot around each run ("" = none)
#   target_build           build or pull the gateway image
#   target_mint_key        print a fresh API key for the load-test traffic
#   target_version         print a one-line version/image description
#
# Portkey OSS resolves the upstream from client headers, not from the body's
# `model` like the other targets. run.sh injects them into smoke() via
# TARGET_SMOKE_HEADERS and into k6 via TARGET_K6_ENV (-> EXTRA_HEADERS in
# scenarios/lib/common.js). There is no inbound auth in the OSS build: the
# bearer is forwarded as the upstream provider key, which fake-llm ignores.
# No overhead header; compare end-to-end rate and latency only.

TARGET_HEALTH_PATH=/
TARGET_START_TIMEOUT=60
TARGET_METRICS_PATH=""
TARGET_TIER=relay
TARGET_SUPPORTED_MODES="relay"
TARGET_STAT_SERVICES="gateway fake-llm"
TARGET_MEM_VAR=PORTKEY_MEM
TARGET_MEM_DEFAULT=512m

TARGET_SMOKE_HEADERS=(
  "x-portkey-provider: openai"
  "x-portkey-custom-host: http://fake-llm:9000/v1"
)
TARGET_K6_ENV='EXTRA_HEADERS={"x-portkey-provider":"openai","x-portkey-custom-host":"http://fake-llm:9000/v1"}'
# Native Anthropic Messages requests must use the anthropic provider; with the
# custom host above, Portkey appends /messages and fake-llm answers it. Chat
# requests keep the openai provider from TARGET_K6_ENV.
TARGET_MESSAGES_K6_ENV=(
  'MESSAGES_EXTRA_HEADERS={"x-portkey-provider":"anthropic","x-portkey-custom-host":"http://fake-llm:9000/v1"}'
)

# Portkey reads the fallback chain from the request's config header.
TARGET_FAILOVER_K6_ENV=(
  'EXTRA_HEADERS={"x-portkey-config":"{\"strategy\":{\"mode\":\"fallback\"},\"targets\":[{\"provider\":\"openai\",\"api_key\":\"fake\",\"custom_host\":\"http://fake-llm:9000/v1\",\"override_params\":{\"model\":\"fake-flaky\"}},{\"provider\":\"openai\",\"api_key\":\"fake\",\"custom_host\":\"http://fake-llm:9000/v1\",\"override_params\":{\"model\":\"fake-fast\"}}]}"}'
)

target_build() {
  # Pinned by digest in compose.yaml; nothing to compile locally.
  compose pull gateway
}

target_mint_key() {
  # No inbound auth in OSS; a non-empty value keeps run.sh's key file valid.
  echo "portkey-oss-no-auth"
}

target_mint_keys() {
  echo '["portkey-oss-no-auth"]'
}

target_version() {
  echo "portkey v1.15.2 (portkeyai/gateway@sha256:97f094d9…), OSS, no inbound auth"
}
