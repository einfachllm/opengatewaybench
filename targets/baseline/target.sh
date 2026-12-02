# shellcheck shell=bash
# Target "baseline": fake-llm directly, used by scenario 00 to measure the
# harness floor. Not a gateway and deliberately not publishable.

TARGET_HEALTH_PATH=/health
TARGET_START_TIMEOUT=30
TARGET_METRICS_PATH=""
TARGET_STAT_SERVICES="gateway"
# The service called "gateway" *is* the fake, so its /stats is the upstream
# counter run.sh snapshots before and after the run.
TARGET_FAKE_STATS_URL="http://127.0.0.1:${GATEWAY_PORT:-8000}/stats"

target_build() {
  # The base compose already builds this image in `run.sh build`.
  :
}

target_mint_key() {
  echo "baseline-no-auth"
}

target_version() {
  echo "baseline (fake-llm direct, no gateway; local image, not publishable)"
}
