#!/usr/bin/env bash
# Open Gateway Bench driver. See README.md.
#
#   ./run.sh check  [-p PROFILE] [-t TARGET] [-m relay|governance]
#                                                verify host, cores, limits
#   ./run.sh build  [-t TARGET]                  build/pull gateway, fake, k6
#   ./run.sh up     [-p PROFILE] [-t TARGET] [-m relay|governance] [--monitoring] [--replicas N]
#                                                start the stack (fresh DB)
#   ./run.sh logs   [-t TARGET]                  the gateway's recent log
#   ./run.sh down                                stop everything, drop volumes
#   ./run.sh run SCENARIO [-p PROFILE] [-t TARGET] [-m relay|governance] [--repeat N]
#                [--monitoring] [--replicas N] [--no-fresh] [-g k6|native] [-e KEY=VALUE ...]
#                                                one scenario, N repetitions
#   ./run.sh suite [-p PROFILE] [-t TARGET] [-m relay|governance] [--repeat N]
#                [--monitoring] [--replicas N] [--with-extended] [--with-soak] [--with-baseline]
#   ./run.sh campaign [SCENARIO ...] -m relay|governance [-p PROFILE] [-t "t1 t2 ..."]
#                [--repeat N] [--with-baseline] [-g k6|native] [-e KEY=VALUE ...]
#                                                interleaved randomized multi-target trials (strict tier)
#   ./run.sh report  RESULT_DIR                  re-render a run's report
#   ./run.sh compare RESULT_DIR_A RESULT_DIR_B   A (baseline) vs B (candidate)
#   ./run.sh index                               rewrite results/README.md
#   ./run.sh chart series|bars OUTFILE --metric M [--title T] RESULT_DIR ...
#                                                SVG chart
#   ./run.sh publish [RUN_DIR ...]               publish runs to the website
#                                                (results/ when no dir is given)
#
# A run lands in results/<PROFILE>/<TARGET>/<UTC time>_<scenario>_<target>_<profile>/.
# SCENARIO is a file name prefix under scenarios/ or scenarios/extended/ ("00", "01", "08", …).
# PROFILE is a name under profiles/ (small, medium, large, x3-2c-big, …) or a path to an
# .env file; default "small".
# TARGET is the system under test, a directory under targets/ (einfachllm);
# default "einfachllm".

set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# The driver sits at the repository root, so the tree it records in meta.json
# (commit, branch, dirty flag) is the same directory it lives in. This was
# "$HERE/.." when the driver lived in <repo>/loadtest/, which recorded a git
# commit of null for every run.
REPO="$HERE"
RESULTS="$HERE/results"
STATE="$HERE/.state"
MASTER_KEY="${EINFACHLLM_MASTER_KEY:-loadtest-master-key-0123456789abcdef}"
GATEWAY_PORT="${GATEWAY_PORT:-8000}"
FAKE_PORT="${FAKE_PORT:-9000}"
export EINFACHLLM_MASTER_KEY="$MASTER_KEY" GATEWAY_PORT FAKE_PORT

PROFILE="small"
PROFILE_FILE=""
TARGET="einfachllm"
TARGET_SET=0
GATEWAY_MODE="${GATEWAY_MODE:-}"
MODE_EXPLICIT=0
[[ -n "$GATEWAY_MODE" ]] && MODE_EXPLICIT=1
PROFILE_OVERRIDES=""
GENERATOR=k6
REPEAT=1
MONITORING=0
FRESH=1
WITH_SOAK=0
WITH_EXTENDED=0
WITH_BASELINE=0
REPLICAS="${GATEWAY_REPLICAS:-1}"
LAST_COLD_START_MS="null"
K6_ENV=()
# The environment actually passed to the current run: the CLI -e values plus
# the target's hooks. Kept separate so a suite's second scenario does not
# inherit the first scenario's target env twice.
RUN_K6_ENV=()

die() { echo "error: $*" >&2; exit 1; }
log() { echo "==> $*" >&2; }

need() { command -v "$1" >/dev/null 2>&1 || die "'$1' is required but not installed"; }

# "1.5g" / "512m" -> MiB. Docker accepts decimals, so bash arithmetic (integer
# only) is not enough here.
mem_to_mib() {
  local v="${1,,}" num mult
  case "$v" in
    *g) num="${v%g}"; mult=1024 ;;
    *m) num="${v%m}"; mult=1 ;;
    *) die "memory '$1' must end in m or g" ;;
  esac
  [[ "$num" =~ ^[0-9]+([.][0-9]+)?$ ]] || die "memory '$1' is not a number"
  awk -v n="$num" -v m="$mult" 'BEGIN { printf "%d", n * m }'
}

now_ms() {
  python3 -c 'import time; print(int(time.time() * 1000))'
}

resolve_profile() {
  if [[ -f "$PROFILE" ]]; then
    PROFILE_FILE="$(cd "$(dirname "$PROFILE")" && pwd)/$(basename "$PROFILE")"
    PROFILE="$(basename "$PROFILE" .env)"
  elif [[ -f "$HERE/profiles/$PROFILE.env" ]]; then
    PROFILE_FILE="$HERE/profiles/$PROFILE.env"
  else
    die "unknown profile '$PROFILE' (profiles/: $(cd "$HERE/profiles" && ls ./*.env | sed 's|^\./||; s|\.env$||' | tr '\n' ' '))"
  fi
  # Load it into this shell too: check() and meta.json read the values. A
  # variable already set in the environment wins over the file (as it does
  # for docker compose), e.g. `GATEWAY_MEM=2g ./run.sh run 01 -t einfachllm`.
  local key overrides=()
  while IFS='=' read -r key _; do
    [[ "$key" =~ ^[A-Z0-9_]+$ ]] || continue
    if [[ -n "${!key+x}" ]]; then overrides+=("$key=${!key}"); fi
  done <"$PROFILE_FILE"
  set -a
  # shellcheck disable=SC1090
  source "$PROFILE_FILE"
  local kv
  for kv in "${overrides[@]}"; do export "$kv"; done
  set +a
  PROFILE_OVERRIDES="${overrides[*]}"
  if ((${#overrides[@]})); then
    log "profile values overridden from the environment: ${overrides[*]}"
  fi
}

reset_target_hooks() {
  unset TARGET_HEALTH_PATH TARGET_START_TIMEOUT TARGET_METRICS_PATH TARGET_LB_SERVICE
  unset TARGET_STAT_SERVICES TARGET_MEM_VAR TARGET_MEM_DEFAULT TARGET_TIER TARGET_SUPPORTED_MODES
  unset TARGET_K6_ENV TARGET_MESSAGES_K6_ENV TARGET_RESPONSES_K6_ENV TARGET_SMOKE_HEADERS
  unset TARGET_MESSAGES_CONFIG_ENV TARGET_FAILOVER_CONFIG_ENV TARGET_FAILOVER_K6_ENV TARGET_SCENARIO_MODES
  unset -f target_build target_pre_up target_mint_key target_mint_keys target_query_usage target_version 2>/dev/null || true
}

# The effective gateway memory cap: the LARGER of the profile's GATEWAY_MEM and
# the target's own minimum (TARGET_MEM_DEFAULT, or an explicit override of
# TARGET_MEM_VAR). Letting the profile win unconditionally shrank litellm to
# 512 MiB, where the Python proxy is OOM-killed; a *-big profile that raises
# GATEWAY_MEM above the target minimum still wins. Both compose and check() use
# this, so the applied cap is the one that was validated and recorded.
target_gateway_mem() {
  local profile_mem="${GATEWAY_MEM:-}" target_mem="" p m
  if [[ -n "${TARGET_MEM_VAR:-}" ]]; then
    target_mem="${!TARGET_MEM_VAR:-${TARGET_MEM_DEFAULT:-}}"
  fi
  if [[ -z "$target_mem" || -z "$profile_mem" ]]; then
    printf '%s' "${target_mem:-$profile_mem}"
    return 0
  fi
  p="$(mem_to_mib "$profile_mem")"; m="$(mem_to_mib "$target_mem")"
  if ((m > p)); then printf '%s' "$target_mem"; else printf '%s' "$profile_mem"; fi
}

# Resolve and export GATEWAY_MEM before any compose call, so the target compose
# file's ${GATEWAY_MEM:-...} applies exactly the cap check() validated.
resolve_gateway_mem() {
  local resolved
  resolved="$(target_gateway_mem)"
  [[ -n "$resolved" ]] && export GATEWAY_MEM="$resolved"
}

target_supports_mode() {
  local want="$1" supported="${TARGET_SUPPORTED_MODES:-${TARGET_TIER:-}}" m
  for m in $supported; do
    [[ "$m" == "$want" ]] && return 0
  done
  return 1
}

# A target may restrict one scenario to a subset of the tiers it otherwise
# supports, because the target's implementation of that path differs by tier.
# TARGET_SCENARIO_MODES is a list of `<scenario-substring>:<mode>[,<mode>]`
# entries; a scenario whose basename contains the substring may only run in the
# listed tier(s). Returns 0 when allowed (or unrestricted), 1 when not.
target_allows_scenario_mode() {
  local scenario_name="$1" mode="${2:-}" entry pat modes m
  [[ -n "${TARGET_SCENARIO_MODES+x}" ]] || return 0
  for entry in "${TARGET_SCENARIO_MODES[@]}"; do
    pat="${entry%%:*}"
    modes="${entry#*:}"
    [[ "$scenario_name" == *"$pat"* ]] || continue
    for m in ${modes//,/ }; do
      [[ "$m" == "$mode" ]] && return 0
    done
    return 1
  done
  return 0
}

# The target's hooks (targets/<name>/target.sh): health path, start timeout,
# build, key minting, version line. Sourced after the profile, so a target
# can derive settings from it (e.g. a worker count from GATEWAY_CPUS).
resolve_target() {
  reset_target_hooks
  if [[ "$TARGET" == "baseline" ]]; then
    TARGET_HEALTH_PATH=/health
    TARGET_START_TIMEOUT=60
    TARGET_METRICS_PATH=""
    TARGET_TIER=baseline
    TARGET_SUPPORTED_MODES="baseline"
    TARGET_STAT_SERVICES="fake-llm k6"
    target_build() { compose build fake-llm; }
    target_mint_key() { echo "baseline-no-gateway"; }
    target_mint_keys() { echo '["baseline-no-gateway"]'; }
    target_version() { echo "fake-llm direct baseline (no gateway)"; }
    return 0
  fi
  [[ -f "$HERE/targets/$TARGET/target.sh" && -f "$HERE/targets/$TARGET/compose.yaml" ]] \
    || die "unknown target '$TARGET' (targets/: $(cd "$HERE/targets" && ls -d ./*/ | sed 's|^\./||; s|/$||' | tr '\n' ' '))"
  export GATEWAY_MODE
  # shellcheck disable=SC1090
  source "$HERE/targets/$TARGET/target.sh"
  if [[ -n "$GATEWAY_MODE" ]] && ! target_supports_mode "$GATEWAY_MODE"; then
    die "target '$TARGET' does not support --mode $GATEWAY_MODE (supported: ${TARGET_SUPPORTED_MODES:-${TARGET_TIER:-none}})"
  fi
}

target_compose_files() {
  local -a files=(-f "$HERE/compose.yaml")
  if [[ "$TARGET" != "baseline" ]]; then
    files+=(-f "$HERE/targets/$TARGET/compose.yaml")
    if [[ "${TARGET_TIER:-}" == "governance" && -f "$HERE/targets/$TARGET/compose-governance.yaml" ]]; then
      files+=(-f "$HERE/targets/$TARGET/compose-governance.yaml")
    fi
    if ((REPLICAS > 1)) && [[ -f "$HERE/targets/$TARGET/compose-lb.yaml" ]]; then
      files+=(-f "$HERE/targets/$TARGET/compose-lb.yaml")
    elif ((REPLICAS <= 1)) && [[ -f "$HERE/targets/$TARGET/compose-single.yaml" ]]; then
      files+=(-f "$HERE/targets/$TARGET/compose-single.yaml")
    fi
  fi
  printf '%s\n' "${files[@]}"
}

compose() {
  local profiles=() files=()
  [[ "$MONITORING" == 1 ]] && profiles+=(--profile monitoring)
  mapfile -t files < <(target_compose_files)
  docker compose "${files[@]}" \
    --project-directory "$HERE" --env-file "$PROFILE_FILE" "${profiles[@]}" "$@"
}

# The same invocation as a string, for tools/python drivers that shell out.
compose_string() {
  local files=() out="docker compose" f
  mapfile -t files < <(target_compose_files)
  for f in "${files[@]}"; do
    out+=" $(printf '%q' "$f")"
  done
  printf '%s --project-directory %q --env-file %q --profile tools' \
    "$out" "$HERE" "$PROFILE_FILE"
}

# --- cpusets -------------------------------------------------------------

# "0-3,8" -> "0 1 2 3 8"
expand_cpuset() {
  local out=() part a b i
  IFS=',' read -ra parts <<<"$1"
  for part in "${parts[@]}"; do
    if [[ "$part" =~ ^([0-9]+)-([0-9]+)$ ]]; then
      a="${BASH_REMATCH[1]}"; b="${BASH_REMATCH[2]}"
      ((a <= b)) || die "bad cpuset range '$part'"
      for ((i = a; i <= b; i++)); do out+=("$i"); done
    elif [[ "$part" =~ ^[0-9]+$ ]]; then
      out+=("$part")
    else
      die "bad cpuset '$1'"
    fi
  done
  echo "${out[*]}"
}

check() {
  need docker
  need curl
  need python3
  docker compose version >/dev/null 2>&1 || die "docker compose v2 plugin is required"
  docker info >/dev/null 2>&1 || die "the docker daemon is not reachable"

  local ncpu mem_kb
  ncpu="$(nproc --all)"
  mem_kb="$(awk '/MemTotal/ {print $2}' /proc/meminfo)"
  log "host: $ncpu logical CPUs, $((mem_kb / 1024)) MiB RAM; profile '$PROFILE' ($PROFILE_FILE); target $(target_version)"

  local svc var cpus ok=1
  declare -A owner=()
  for svc in GATEWAY PG FAKE K6 MON; do
    var="${svc}_CPUSET"
    [[ -n "${!var:-}" ]] || die "$var is not set in $PROFILE_FILE"
    for cpus in $(expand_cpuset "${!var}"); do
      ((cpus < ncpu)) || die "$var=${!var} names CPU $cpus, but this host has only 0-$((ncpu - 1))"
      if [[ -n "${owner[$cpus]:-}" ]]; then
        if [[ "$svc" == GATEWAY || "${owner[$cpus]}" == GATEWAY ]]; then
          echo "  FAIL: CPU $cpus is shared by GATEWAY and ${owner[$cpus]/GATEWAY/$svc}: the system under test must have its cores to itself" >&2
          ok=0
        elif [[ "$svc" == K6 || "${owner[$cpus]}" == K6 ]]; then
          echo "  warn: CPU $cpus is shared by ${owner[$cpus]} and $svc (k6 should have its cores to itself)" >&2
        fi
      else
        owner[$cpus]="$svc"
      fi
    done
  done
  ((ok)) || die "fix the cpusets in $PROFILE_FILE"

  if ((REPLICAS > 1)) && [[ -z "${TARGET_LB_SERVICE:-}" ]]; then
    die "target '$TARGET' has no load balancer (TARGET_LB_SERVICE unset in targets/$TARGET/target.sh); --replicas needs one"
  fi
  local gw_set gw_cores
  gw_set="$(expand_cpuset "$GATEWAY_CPUSET")"
  gw_cores="$(wc -w <<<"$gw_set")"
  if awk -v r="$REPLICAS" -v c="$GATEWAY_CPUS" -v n="$gw_cores" 'BEGIN { exit !(r * c > n) }'; then
    log "warning: ${REPLICAS} replica(s) x ${GATEWAY_CPUS} CPU exceed the ${gw_cores} core(s) in GATEWAY_CPUSET; the replicas share cores and get throttled"
  fi
  for svc in GATEWAY K6; do
    var="${svc}_CPUSET"
    local freqs=() cpu fpath fval
    for cpu in $(expand_cpuset "${!var}"); do
      fpath="/sys/devices/system/cpu/cpu${cpu}/cpufreq/cpuinfo_max_freq"
      if [[ -r "$fpath" ]]; then
        fval="$(<"$fpath")"
        [[ "$fval" =~ ^[0-9]+$ ]] && freqs+=("$((fval / 1000))")
      fi
    done
    if ((${#freqs[@]} > 1)); then
      local fmin fmax
      fmin="$(printf '%s\n' "${freqs[@]}" | sort -n | head -n 1)"
      fmax="$(printf '%s\n' "${freqs[@]}" | sort -n | tail -n 1)"
      if ((fmin != fmax)); then
        log "warning: $var=${!var} mixes asymmetric CPU cores (${fmin} MHz .. ${fmax} MHz); use a *-big profile on big.LITTLE hosts to keep cores homogeneous"
      fi
    fi
  done

  # Memory: the sum of all hard caps must fit, with headroom for the host.
  to_mib() { mem_to_mib "$1"; }
  local gw_mem
  gw_mem="$(target_gateway_mem)"
  local total=$(( $(to_mib "$gw_mem") * REPLICAS + $(to_mib "$PG_MEM") + $(to_mib "$FAKE_MEM") + $(to_mib "$K6_MEM") ))
  [[ "$MONITORING" == 1 ]] && total=$((total + 1792))
  if ((total > mem_kb / 1024 - 512)); then
    die "the memory caps add up to ${total} MiB; this host has $((mem_kb / 1024)) MiB (keep >= 512 MiB for the host)"
  fi
  log "limits: gateway ${GATEWAY_CPUS} CPU x ${REPLICAS} replica(s) on [${GATEWAY_CPUSET}] / ${gw_mem} each; postgres ${PG_CPUS} on [${PG_CPUSET}] / ${PG_MEM}; fake ${FAKE_CPUS} on [${FAKE_CPUSET}] / ${FAKE_MEM}; k6 ${K6_CPUS} on [${K6_CPUSET}] / ${K6_MEM}; total ${total} MiB"
  # The containers ask for CONTAINER_NOFILE open files; runc cannot grant more
  # than the docker daemon's own hard limit.
  local want="${CONTAINER_NOFILE:-65536}" daemon_pid daemon_max
  daemon_pid="$(pgrep -xo dockerd 2>/dev/null || true)"
  if [[ -n "$daemon_pid" && -r "/proc/$daemon_pid/limits" ]]; then
    daemon_max="$(awk '/Max open files/ {print $5}' "/proc/$daemon_pid/limits")"
    if [[ "$daemon_max" =~ ^[0-9]+$ ]] && ((want > daemon_max)); then
      die "CONTAINER_NOFILE=$want exceeds the docker daemon's open-file limit ($daemon_max): raise LimitNOFILE for docker.service or export CONTAINER_NOFILE=$daemon_max (this caps concurrent connections)"
    fi
  fi
}

# --- stack lifecycle -----------------------------------------------------

build() {
  log "building images: gateway ($(target_version)), fake-llm, k6"
  resolve_gateway_mem
  target_build
  compose build fake-llm
  compose --profile tools pull k6
  make_bind_mounts_readable
}

# Bind-mounted config files (kong.yaml, litellm config, target compose configs)
# are read by a container that usually runs as a different, unprivileged UID.
# Git stores them 644, but a developer's umask (e.g. 0077) makes a fresh
# checkout 600, and then Kong answers "Permission denied" and never turns
# healthy. Ask compose for the exact bind sources it will mount and grant
# read access, so the harness does not depend on the caller's umask.
make_bind_mounts_readable() {
  local paths
  # Every bind source compose will mount, and -- for a DIRECTORY bind like
  # ./targets/einfachllm/config:/app/config -- every regular file under it.
  # Only touching the source itself missed the directory case: the directory was
  # readable but the 600-mode config inside it was not, so einfachllm answered
  # `could not read /app/config/einfachllm.yaml: Permission denied` and never
  # turned healthy.
  paths="$(compose config --format json 2>/dev/null \
    | python3 -c 'import json, os, sys
try:
    cfg = json.load(sys.stdin)
except ValueError:
    sys.exit(0)
seen = set()
for svc in (cfg.get("services") or {}).values():
    for vol in svc.get("volumes") or []:
        if vol.get("type") == "bind" and vol.get("source"):
            seen.add(vol["source"])
for src in sorted(seen):
    print(src)
    if os.path.isdir(src):
        for root, _dirs, names in os.walk(src):
            for name in names:
                full = os.path.join(root, name)
                if os.path.isfile(full) and not os.path.islink(full):
                    print(full)' 2>/dev/null || true)"
  [[ -n "$paths" ]] || return 0
  local path mode
  while IFS= read -r path; do
    [[ -e "$path" ]] || continue
    # A container that runs as a different, unprivileged UID needs group/other
    # read on files and search on directories. Keep the owner's write bits.
    if [[ -d "$path" ]]; then
      mode="$(stat -c '%a' "$path")"
      [[ "$mode" =~ [1-7]$ ]] || { chmod a+rx "$path" 2>/dev/null \
        || log "warning: could not make directory $path searchable for the container"; }
      continue
    fi
    mode="$(stat -c '%a' "$path")"
    [[ "$mode" =~ [4-7]$ ]] && continue
    chmod a+r "$path" 2>/dev/null \
      || log "warning: could not make $path world-readable for the container"
  done <<<"$paths"
}

wait_gateway() {
  local i max_polls=$((TARGET_START_TIMEOUT * 10))
  local url="http://127.0.0.1:$GATEWAY_PORT$TARGET_HEALTH_PATH"
  [[ "$TARGET" == "baseline" ]] && url="http://127.0.0.1:$FAKE_PORT/health"
  for ((i = 0; i < max_polls; i++)); do
    if curl -fsS "$url" >/dev/null 2>&1; then return 0; fi
    sleep 0.1
  done
  [[ "$TARGET" != "baseline" ]] && { compose logs --tail 50 gateway >&2 || true; }
  die "the target ($TARGET) did not become healthy within $TARGET_START_TIMEOUT s"
}

# A fresh database and fresh fake counters for every repetition: usage rows
# from an earlier run would make the next one slower, so each starts equal.
fresh_stack() {
  log "fresh stack: removing all containers and the database volume"
  compose down -v --remove-orphans >/dev/null 2>&1 || true
  up_stack
}

up_stack() {
  local t0 t1
  resolve_gateway_mem
  # A bind-mounted config the container cannot read fails as an unhealthy
  # target, not as a clear permission error, so fix modes before every start.
  make_bind_mounts_readable
  if [[ "$TARGET" == "baseline" ]]; then
    log "starting baseline stack (profile $PROFILE, fake-llm only)"
    t0="$(now_ms)"
    compose up -d --wait fake-llm >/dev/null
    wait_gateway
    t1="$(now_ms)"
    LAST_COLD_START_MS=$((t1 - t0))
    return 0
  fi

  log "starting the stack (profile $PROFILE, target $TARGET, tier ${TARGET_TIER:-default}, $REPLICAS gateway replica(s))"
  # Bring up sidecar dependencies first so cold_start_ms measures the gateway
  # itself rather than Postgres initdb or fake-llm startup.
  local -a deps=()
  local s
  for s in ${TARGET_STAT_SERVICES:-gateway postgres fake-llm}; do
    case "$s" in
      postgres | fake-llm | redis) deps+=("$s") ;;
    esac
  done
  if ((${#deps[@]})); then
    compose up -d --wait "${deps[@]}" >/dev/null
  fi
  # Some targets need a one-shot step against the database before the gateway
  # starts (e.g. Prisma migrations or single-replica schema seeding).
  if declare -F target_pre_up >/dev/null; then
    target_pre_up
  fi

  t0="$(now_ms)"
  if [[ -n "${TARGET_LB_SERVICE:-}" ]]; then
    compose up -d --wait --scale "gateway=$REPLICAS"
    # nginx resolves the replica set once at startup. Restart it after the
    # replicas are healthy so every replica ends up in the upstream pool.
    compose restart "$TARGET_LB_SERVICE" >/dev/null
  else
    compose up -d --scale "gateway=$REPLICAS" gateway
  fi
  wait_gateway
  t1="$(now_ms)"
  LAST_COLD_START_MS=$((t1 - t0))

  if [[ "$MONITORING" == 1 ]]; then
    compose up -d prometheus grafana stats-exporter >/dev/null
    log "monitoring: Grafana http://127.0.0.1:3000 (dashboard 'einfachllm load test'), Prometheus http://127.0.0.1:9090"
  fi
}

mint_key() {
  local key
  key="$(target_mint_key)"
  [[ -n "$key" ]] || die "no key in the mint response"
  mkdir -p "$STATE"
  # Never stored in a result directory.
  printf '%s' "$key" >"$STATE/api_key"
  chmod 600 "$STATE/api_key"
  echo "$key"
}

mint_key_pool() {
  local count="${1:-200}" json_keys
  mkdir -p "$STATE"
  if declare -F target_mint_keys >/dev/null; then
    json_keys="$(target_mint_keys "$count")"
  else
    local single
    single="$(target_mint_key)"
    json_keys="$(python3 -c 'import json,sys; print(json.dumps([sys.argv[1]]))' "$single")"
  fi
  printf '%s\n' "$json_keys" >"$STATE/api_keys.json"
  chmod 644 "$STATE/api_keys.json"
  local actual
  actual="$(python3 -c 'import json,sys; print(len(json.load(open(sys.argv[1]))))' "$STATE/api_keys.json")"
  log "multi-tenant pool: minted $actual key(s) -> .state/api_keys.json"
}

smoke() {
  [[ "$TARGET" == "baseline" ]] && return 0
  local key="$1" model code
  local -a hdr_args=()
  if declare -p TARGET_SMOKE_HEADERS >/dev/null 2>&1; then
    hdr_args=("${TARGET_SMOKE_HEADERS[@]}")
  fi
  # Not fake-flaky itself: it injects HTTP 503 errors by design.
  for model in fake-fast fake-realistic fake-slow fake-limited fake-failover; do
    local -a args=(-s -o /dev/null -w '%{http_code}' -X POST
      "http://127.0.0.1:$GATEWAY_PORT/v1/chat/completions")
    if ((${#hdr_args[@]})); then
      local h
      for h in "${hdr_args[@]}"; do args+=(-H "$h"); done
    fi
    args+=(-H "Authorization: Bearer $key" -H 'Content-Type: application/json'
      -d "{\"model\":\"$model\",\"max_tokens\":4,\"messages\":[{\"role\":\"user\",\"content\":\"smoke\"}]}")
    code="$(curl "${args[@]}")"
    [[ "$code" == 200 ]] || die "smoke request to model '$model' answered $code"
  done
  log "smoke: every load-test model answers 200 (cold start ${LAST_COLD_START_MS} ms)"
}

# --- one run -------------------------------------------------------------

# The gateway's Prometheus text, when the target exposes it without auth.
snapshot_metrics() {
  [[ -n "${TARGET_METRICS_PATH:-}" ]] || return 0
  curl -fsS "http://127.0.0.1:$GATEWAY_PORT$TARGET_METRICS_PATH" >"$1" || true
}

# Replica IDs of a service as a space-separated list (scaled services have one
# per replica; `compose ps -q` returns all of them).
gateway_replica_ids() {
  compose ps -q gateway 2>/dev/null | tr '\n' ' '
}

# Scrape the usage-sink gauges from EVERY gateway replica's /metrics and emit a
# per-pod JSON array. This is what lets the report distinguish rows that are
# merely QUEUED (sink_queue_depth > 0, not yet flushed) from rows actually
# DROPPED (sink_dropped_total), instead of lumping both into "lost".
#
# The image has a shell but no curl/wget, so we do not exec into it: instead
# resolve each replica's container IP and scrape :8000 directly from the host.
# The published $GATEWAY_PORT only reaches the LB (or pod 1) in a multi-replica
# run, so the per-pod IP is essential.
scrape_sink_metrics() {
  local out="$1" ids id idx=0
  [[ -n "${TARGET_METRICS_PATH:-}" ]] || { printf '[]\n' >"$out"; return 0; }
  ids="$(gateway_replica_ids)"
  [[ -n "${ids// /}" ]] || { printf '[]\n' >"$out"; return 0; }
  local -a pods=()
  for id in $ids; do
    idx=$((idx + 1))
    local ip text
    ip="$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$id" 2>/dev/null || true)"
    text=""
    if [[ -n "$ip" ]]; then
      text="$(curl -fsS --max-time 5 "http://$ip:8000$TARGET_METRICS_PATH" 2>/dev/null || true)"
    fi
    pods+=("$(python3 - "$idx" "$id" "$text" <<'PY' 2>/dev/null || echo '{}'
import json, re, sys
idx, cid, text = sys.argv[1], sys.argv[2], sys.argv[3]
def val(pat):
    m = re.search(pat, text)
    return float(m.group(1)) if m else None
print(json.dumps({
    "replica": int(idx),
    "id": cid[:12],
    "usage_queue_depth": val(r'einfachllm_sink_queue_depth\{sink="usage"\}\s+([0-9.eE+-]+)'),
    "usage_dropped_total": val(r'einfachllm_sink_dropped_total\{sink="usage"\}\s+([0-9.eE+-]+)'),
    "stranded_spend": val(r'einfachllm_stranded_spend\s+([0-9.eE+-]+)'),
}))
PY
)")
  done
  python3 - "${pods[@]}" <<'PY' >"$out"
import json, sys
out = []
for raw in sys.argv[1:]:
    try:
        out.append(json.loads(raw))
    except Exception:
        pass
print(json.dumps(out))
PY
}

# Sample the summed usage-sink queue depth across all replicas every ~1 s while
# a run is in flight, so a ramp can show WHERE the sink starts falling behind
# (depth climbing) vs keeping up. Writes one JSON line per sample:
#   {"ts": <epoch>, "queue_depth": sum, "dropped": sum, "stranded_spend": sum,
#    "replicas": N}
sample_sink_series() {
  local out="$1"
  [[ -n "${TARGET_METRICS_PATH:-}" ]] || return 0
  : >"$out"
  while true; do
    local tmp ts json
    tmp="$(mktemp)"
    scrape_sink_metrics "$tmp" 2>/dev/null || { rm -f "$tmp"; sleep 1; continue; }
    ts="$(date -u +%s.%N)"
    json="$(python3 - "$tmp" "$ts" <<'PY' 2>/dev/null || true
import json, sys
try:
    pods = json.load(open(sys.argv[1]))
except Exception:
    pods = []
ts = float(sys.argv[2])
depth = sum(p.get("usage_queue_depth") or 0 for p in pods if isinstance(p.get("usage_queue_depth"), (int, float)))
dropped = sum(p.get("usage_dropped_total") or 0 for p in pods if isinstance(p.get("usage_dropped_total"), (int, float)))
stranded = sum(p.get("stranded_spend") or 0 for p in pods if isinstance(p.get("stranded_spend"), (int, float)))
if pods:
    print(json.dumps({"ts": ts, "queue_depth": depth, "dropped": dropped,
                      "stranded_spend": stranded, "replicas": len(pods)}))
PY
)"
    rm -f "$tmp"
    [[ -n "$json" ]] && printf '%s\n' "$json" >>"$out"
    sleep 1
  done
}

# Poll every gateway replica's usage queue_depth until the summed depth reaches
# 0 (fully flushed) or a bounded deadline passes. Writes a small JSON trace of
# the drain so the report can show how long the backlog took to clear.
drain_usage_sink() {
  # Default 300 s: a deep backlog at 5 pods drains at only ~500 rows/s
  # aggregate (~100/pod — the sink is throughput-bound), so 100k queued takes
  # ~200 s. A shorter default would time out and understate what actually
  # flushed. Override with USAGE_DRAIN_TIMEOUT.
  local out="$1" deadline_secs="${USAGE_DRAIN_TIMEOUT:-300}" i max iters
  max="$deadline_secs"; iters=$((max * 2))   # ~2 samples/s
  local -a trace=()
  for ((i = 0; i < iters; i++)); do
    local tmp
    tmp="$(mktemp)"
    scrape_sink_metrics "$tmp" || true
    local depth
    depth="$(python3 - "$tmp" <<'PY' 2>/dev/null || echo "-1"
import json, sys
try:
    pods = json.load(open(sys.argv[1]))
except Exception:
    print(-1); raise SystemExit
ds = [p.get("usage_queue_depth") for p in pods if isinstance(p.get("usage_queue_depth"), (int, float))]
print(int(sum(ds)) if ds else 0)
PY
)"
    local el
    el="$(python3 -c "print(round($i/2,1))")"
    trace+=("{\"t_s\":$el,\"queue_depth\":$depth}")
    rm -f "$tmp"
    if [[ "$depth" == "0" ]]; then break; fi
    sleep 0.5
  done
  python3 - "${trace[@]}" <<'PY' >"$out" 2>/dev/null || printf '[]\n' >"$out"
import json, sys, json as _j
pts = []
for raw in sys.argv[1:]:
    try:
        pts.append(_j.loads(raw))
    except Exception:
        pass
print(json.dumps({"drained": (pts[-1]["queue_depth"] == 0) if pts else None,
                  "final_queue_depth": pts[-1]["queue_depth"] if pts else None,
                  "samples": pts}))
PY
}

# Write usage-after.json once the usage rows have settled. Most targets expose no
# queue depth, and several write rows in periodic batches, so a single query right
# after the load reports rows that are merely late as lost. Poll until the tokens
# match the fake upstream, or the row count has not moved for USAGE_STABLE_SECS,
# or USAGE_SETTLE_TIMEOUT passes.
settle_usage_rows() {
  local dir="$1" state="" start=$SECONDS last_change=$SECONDS prev="" rows done_flag
  while :; do
    target_query_usage >"$dir/usage-after.json" || true
    state="$(python3 - "$dir" <<'PY' 2>/dev/null || echo "0 1"
import json, os, sys
d = sys.argv[1]
def load(name):
    try:
        return json.load(open(os.path.join(d, name)))
    except Exception:
        return {}
before, after = load("usage-before.json"), load("usage-after.json")
fb, fa = load("fake-stats-before.json"), load("fake-stats-after.json")
if not after.get("supported"):
    print(0, 1); raise SystemExit
got = after.get("total_tokens", 0) - before.get("total_tokens", 0)
want = (fa.get("totals") or {}).get("total_tokens", 0) - (fb.get("totals") or {}).get("total_tokens", 0)
print(after.get("rows", 0), 1 if got >= want else 0)
PY
)"
    read -r rows done_flag <<<"$state"
    [[ "$done_flag" == 1 ]] && break
    [[ "$rows" != "$prev" ]] && { prev="$rows"; last_change=$SECONDS; }
    ((SECONDS - last_change >= ${USAGE_STABLE_SECS:-20})) && break
    ((SECONDS - start >= ${USAGE_SETTLE_TIMEOUT:-180})) && { log "warn: usage rows still arriving after ${USAGE_SETTLE_TIMEOUT:-180}s"; break; }
    sleep 2
  done
}

resolve_scenario() {
  local matches=() ext_matches=()
  mapfile -t matches < <(cd "$HERE/scenarios" && ls -1 "$1"*.js 2>/dev/null || true)
  if ((${#matches[@]} == 1)); then
    echo "${matches[0]}"
    return 0
  fi
  if ((${#matches[@]} == 0)) && [[ -d "$HERE/scenarios/extended" ]]; then
    mapfile -t ext_matches < <(cd "$HERE/scenarios/extended" && ls -1 "$1"*.js 2>/dev/null || true)
    if ((${#ext_matches[@]} == 1)); then
      echo "extended/${ext_matches[0]}"
      return 0
    fi
    matches=("${ext_matches[@]}")
  fi
  die "scenario '$1' matches ${#matches[@]} files in scenarios/ or scenarios/extended/ (${matches[*]:-none})"
}

# The scenario prefixes that exist, in file-name order: the suite runs the
# core scenarios (scenarios/[0-9]*.js) by default, and adds scenarios/extended/
# only when --with-extended is passed. Baseline (00-*) needs --with-baseline,
# and soak (05-*) needs --with-soak.
suite_scenarios() {
  local f name d
  local -a dirs=("$HERE/scenarios")
  [[ "$WITH_EXTENDED" == 1 ]] && dirs+=("$HERE/scenarios/extended")
  {
    for d in "${dirs[@]}"; do
      for f in "$d"/[0-9]*.js; do
        [[ -f "$f" ]] || continue
        name="$(basename "$f" .js)"
        [[ "$WITH_BASELINE" != 1 && "$name" == 00-* ]] && continue
        [[ "$WITH_SOAK" != 1 && "$name" == 05-* ]] && continue
        echo "${name:0:2}"
      done
    done
    if [[ "$WITH_SOAK" == 1 && "$WITH_EXTENDED" != 1 ]]; then
      for f in "$HERE"/scenarios/extended/05-*.js; do
        [[ -f "$f" ]] || continue
        name="$(basename "$f" .js)"
        echo "${name:0:2}"
      done
    fi
  } | sort -u
}

capture_idle_stats() {
  local out="$1" ids ts
  local -a svcs
  read -ra svcs <<<"${TARGET_STAT_SERVICES:-gateway postgres fake-llm}"
  ids="$(compose ps -q "${svcs[@]}" 2>/dev/null | tr '\n' ' ')"
  [[ -n "${ids// /}" ]] || return 0
  ts="$(date -u +%s.%N)"
  # shellcheck disable=SC2086
  docker stats --no-stream --format '{{json .}}' $ids 2>/dev/null \
    | sed "s/^{/{\"ts\":$ts,/" >"$out" || true
}

sample_stats() {
  # docker stats every ~1 s for the stack's containers, one JSON line each,
  # stamped with the host's UTC time. `compose ps` hides one-off containers,
  # so the running `compose run` containers (k6) are added by their project
  # label: a saturating load generator has to be visible in the report.
  local out="$1" ids proj
  local -a svcs
  read -ra svcs <<<"${TARGET_STAT_SERVICES:-gateway postgres fake-llm}"
  ids="$(compose ps -q "${svcs[@]}" | tr '\n' ' ')"
  proj="$(docker inspect -f '{{index .Config.Labels "com.docker.compose.project"}}' ${ids%% *} 2>/dev/null || true)"
  [[ -n "$proj" ]] || proj="einfachllm-loadtest"
  while true; do
    local ts oneoffs
    ts="$(date -u +%s.%N)"
    oneoffs="$(docker ps -q --filter "label=com.docker.compose.project=$proj" \
      --filter "label=com.docker.compose.oneoff=True" 2>/dev/null | tr '\n' ' ')"
    # shellcheck disable=SC2086
    docker stats --no-stream --format '{{json .}}' $ids $oneoffs 2>/dev/null \
      | sed "s/^{/{\"ts\":$ts,/" >>"$out" || true
    sleep 1
  done
}

container_limits() {
  local svc cid img_id img_size
  local -a svcs ids
  read -ra svcs <<<"${TARGET_STAT_SERVICES:-gateway postgres fake-llm}"
  for svc in "${svcs[@]}"; do
    mapfile -t ids < <(compose ps -q "$svc")
    ((${#ids[@]})) || continue
    for cid in "${ids[@]}"; do
      img_id="$(docker inspect --format '{{.Image}}' "$cid" 2>/dev/null || true)"
      img_size="$(docker image inspect --format '{{.Size}}' "$img_id" 2>/dev/null || echo null)"
      [[ "$img_size" =~ ^[0-9]+$ ]] || img_size="null"
      docker inspect --format "{\"service\":\"$svc\",\"image\":\"{{.Config.Image}}\",\"image_id\":\"{{.Image}}\",\"image_size_bytes\":$img_size,\"cpuset\":\"{{.HostConfig.CpusetCpus}}\",\"nano_cpus\":{{.HostConfig.NanoCpus}},\"memory\":{{.HostConfig.Memory}},\"memory_swap\":{{.HostConfig.MemorySwap}}}" "$cid"
    done
  done
}

write_meta() {
  local dir="$1" scenario="$2" rep="$3" exit_code="$4" started="$5" finished="$6"
  container_limits >"$dir/limits.jsonl"
  { printf '%s\n' "${RUN_K6_ENV[@]}"; printf 'GENERATOR=%s\n' "$GENERATOR"
    # Which target config file this run mounted, so a Rust-path measurement is
    # distinguishable from a Python-path one in the recorded metadata.
    [[ -n "${TARGET_CONFIG_FILE_ENV:-}" ]] && printf '%s=%s\n' "$TARGET_CONFIG_FILE_ENV" "$TARGET_CONFIG_FILE_VALUE"
  } >"$dir/.params"
  python3 - "$dir/meta.json" <<PY
import json, os, platform, subprocess, sys

def sh(*cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return None

def cpu_model():
    # /proc/cpuinfo's "model name" field is x86-only. On ARM the useful name
    # (Cortex-X925 / Cortex-A725) is in lscpu's model column, and a
    # heterogeneous host has more than one.
    try:
        out = subprocess.run(["lscpu", "-J"], capture_output=True, text=True, check=True,
                             env=dict(os.environ, LC_ALL="C")).stdout
        rows = json.loads(out).get("lscpu") or []
        names = []
        for row in rows:
            field = row.get("field", "").lower().rstrip(":")
            if field == "model name":
                # lscpu -J repeats the field once per socket; keep unique names.
                value = row.get("data", "").strip()
                if value and value not in names:
                    names.append(value)
        if names:
            return " / ".join(names)
    except Exception:
        pass
    try:
        for line in open("/proc/cpuinfo"):
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor() or None


def cpu_topology():
    """Per-CPU model and maximum frequency, so P/E-core placement is not hidden."""
    base = ["lscpu", "-e=CPU,NODE,SOCKET,CORE,MAXMHZ,MINMHZ"]
    env = dict(os.environ, LC_ALL="C")
    # MODELNAME is newer than the other columns; older util-linux rejects the
    # whole query if it is present. Keep the topology columns in that case.
    for columns in ([base[0], base[1] + ",MODELNAME"], base):
        try:
            out = subprocess.run(columns + ["-J"], capture_output=True,
                                 text=True, check=True, env=env).stdout
            return json.loads(out).get("cpus") or []
        except Exception:
            continue
    return []


def cpu_governors():
    try:
        values = set()
        for name in os.listdir("/sys/devices/system/cpu"):
            if not name.startswith("cpu") or not name[3:].isdigit():
                continue
            path = "/sys/devices/system/cpu/%s/cpufreq/scaling_governor" % name
            try:
                values.add(open(path).read().strip())
            except OSError:
                pass
        return sorted(values)
    except OSError:
        return []

profile = {}
for line in open("$PROFILE_FILE"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        profile[k.strip()] = v.strip()
overridden = {}
for kv in """$PROFILE_OVERRIDES""".split():
    k, _, v = kv.partition("=")
    overridden[k] = v
profile.update(overridden)

params = {}
for kv in open("$dir/.params").read().splitlines():
    if kv:
        k, _, v = kv.partition("=")
        params[k] = v

cold_start_ms = $LAST_COLD_START_MS

meta = {
    "scenario": "$scenario",
    "repetition": $rep,
    "profile": "$PROFILE",
    "profile_values": profile,
    "profile_overrides": overridden,
    "target": "$TARGET",
    "tier": "${TARGET_TIER:-unknown}",
    "mode_requested": "${GATEWAY_MODE:-default}",
    "target_version": """$(target_version)""",
    "replicas": $REPLICAS,
    "cold_start_ms": cold_start_ms,
    "params": params,
    "k6_exit_code": $exit_code,
    "thresholds_passed": $exit_code == 0,
    "started_utc": "$started",
    "finished_utc": "$finished",
    "git": {
        "commit": sh("git", "-C", "$REPO", "rev-parse", "HEAD"),
        "branch": sh("git", "-C", "$REPO", "rev-parse", "--abbrev-ref", "HEAD"),
        "dirty": bool(sh("git", "-C", "$REPO", "status", "--porcelain")),
    },
    "host": {
        "hostname": platform.node(),
        "kernel": platform.release(),
        "cpu_model": cpu_model(),
        "cpu_topology": cpu_topology(),
        "cpu_governors": cpu_governors(),
        "logical_cpus": os.cpu_count(),
        "mem_total_mib": int(open("/proc/meminfo").read().split("MemTotal:")[1].split()[0]) // 1024,
        "docker": sh("docker", "version", "--format", "{{.Server.Version}}"),
    },
    "containers": [json.loads(l) for l in open("$dir/limits.jsonl") if l.strip()],
    "monitoring": $MONITORING == 1,
}
json.dump(meta, open(sys.argv[1], "w"), indent=2, sort_keys=True)
PY
  rm -f "$dir/limits.jsonl" "$dir/.params"
}

run_once() {
  local scenario_file="$1" run_dir="$2" rep="$3"
  local dir="$run_dir/r$rep" rel key kv
  local -a run_env=("${K6_ENV[@]}")
  local scenario_name
  scenario_name="$(basename "$scenario_file")"
  [[ -n "${TARGET_K6_ENV+x}" ]] && run_env+=("${TARGET_K6_ENV[@]}")
  # Scenarios that exercise Anthropic Messages or OpenAI Responses may need a
  # different ingress path or provider headers than OpenAI chat completions.
  [[ "$scenario_name" == *messages* && -n "${TARGET_MESSAGES_K6_ENV+x}" ]] \
    && run_env+=("${TARGET_MESSAGES_K6_ENV[@]}")
  # A target may need a different config file for Messages than for chat (the
  # Rust fast path of LiteLLM only admits a Claude-only config). The value names
  # a compose variable that selects the mounted file; it is cleared for every
  # other scenario so 01/02/04 keep their own config.
  unset TARGET_CONFIG_FILE_ENV TARGET_CONFIG_FILE_VALUE
  if [[ "$scenario_name" == *messages* && -n "${TARGET_MESSAGES_CONFIG_ENV+x}" ]]; then
    TARGET_CONFIG_FILE_ENV="${TARGET_MESSAGES_CONFIG_ENV[0]}"
    TARGET_CONFIG_FILE_VALUE="${TARGET_MESSAGES_CONFIG_ENV[1]}"
  fi
  # Failover: some gateways take the fallback chain from the request, and some
  # need a config whose retry policy would slow down every other scenario.
  [[ "$scenario_name" == *failover* && -n "${TARGET_FAILOVER_K6_ENV+x}" ]] \
    && run_env+=("${TARGET_FAILOVER_K6_ENV[@]}")
  if [[ "$scenario_name" == *failover* && -n "${TARGET_FAILOVER_CONFIG_ENV+x}" ]]; then
    TARGET_CONFIG_FILE_ENV="${TARGET_FAILOVER_CONFIG_ENV[0]}"
    TARGET_CONFIG_FILE_VALUE="${TARGET_FAILOVER_CONFIG_ENV[1]}"
  fi
  [[ "$scenario_name" == *responses* && -n "${TARGET_RESPONSES_K6_ENV+x}" ]] \
    && run_env+=("${TARGET_RESPONSES_K6_ENV[@]}")
  mkdir -p "$dir"
  rel="${dir#"$RESULTS"/}"

  # Select the target's config file for this scenario (see
  # TARGET_MESSAGES_CONFIG_ENV) and restore the caller's value at the end of
  # run_once. A campaign runs chat and messages scenarios back to back, so a
  # leaked override would mount the Messages config for the next chat run.
  local cfg_var="${TARGET_CONFIG_FILE_ENV:-}" cfg_prev="" cfg_saved=0
  if [[ -n "$cfg_var" ]]; then
    cfg_prev="${!cfg_var-}"
    cfg_saved=1
    export "$cfg_var=$TARGET_CONFIG_FILE_VALUE"
  fi
  if [[ "$FRESH" == 1 ]]; then fresh_stack; else up_stack; fi
  key="$(mint_key)"
  smoke "$key"

  local keys_count=0
  [[ "$scenario_name" == 06-* ]] && keys_count=200
  # Scenario 15 is a team-budget test: many keys in ONE team, sharing a budget.
  # Default to 200 keys so the pool is populated without an explicit KEYS_COUNT.
  [[ "$scenario_name" == 15-* ]] && keys_count=200
  for kv in "${K6_ENV[@]}"; do
    [[ "$kv" == KEYS_COUNT=* ]] && keys_count="${kv#KEYS_COUNT=}"
  done
  if ((keys_count > 0)) && [[ "$TARGET" != "baseline" ]]; then
    # Scenario 15 mints into the budget team so its keys share that team's
    # budget; every other scenario stays on the default `loadtest` team.
    if [[ "$scenario_name" == 15-* ]]; then
      GATEWAY_TEAM=budgetteam GATEWAY_USER=budget-svc mint_key_pool "$keys_count"
    else
      mint_key_pool "$keys_count"
    fi
    run_env+=("API_KEYS_FILE=/state/api_keys.json")
  fi

  capture_idle_stats "$dir/idle_stats.jsonl"
  curl -fsS "http://127.0.0.1:$FAKE_PORT/stats" >"$dir/fake-stats-before.json"
  snapshot_metrics "$dir/metrics-before.prom"
  scrape_sink_metrics "$dir/sink-before.json" || true
  if declare -F target_query_usage >/dev/null; then
    target_query_usage >"$dir/usage-before.json" || true
  fi

  sample_stats "$dir/stats.jsonl" &
  local sampler=$!
  sample_sink_series "$dir/sink-samples.jsonl" &
  local sink_sampler=$!
  local started finished code=0
  started="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  log "running $scenario_file (repetition $rep, profile $PROFILE, target $TARGET, tier ${TARGET_TIER:-default}, generator $GENERATOR) -> results/$rel"
  if [[ "$GENERATOR" == native ]]; then
    local -a native_args=(--scenario "$(basename "$scenario_file")" --dir "$dir" --compose "$(compose_string)" --key "$key")
    for kv in "${run_env[@]}"; do native_args+=(-e "$kv"); done
    [[ -n "${TARGET_LB_SERVICE:-}" && "$REPLICAS" -gt 1 ]] \
      && native_args+=(-e "GATEWAY_URL=http://${TARGET_LB_SERVICE}:8000")
    set +e
    python3 "$HERE/tools/native_gen.py" "${native_args[@]}" 2>&1 | tee "$dir/generator.log"
    code="${PIPESTATUS[0]}"
    set -e
  else
    local -a k6_args=(run --quiet -e "API_KEY=$key" -e "SUMMARY_PATH=/results/$rel/summary.json" --tag "testid=$rel")
    # With more than one replica, traffic goes to the LB, as it does in a real
    # deployment.
    [[ -n "${TARGET_LB_SERVICE:-}" && "$REPLICAS" -gt 1 ]] \
      && k6_args+=(-e "GATEWAY_URL=http://${TARGET_LB_SERVICE}:8000")
    for kv in "${run_env[@]}"; do k6_args+=(-e "$kv"); done
    [[ "$MONITORING" == 1 ]] && k6_args+=(-o experimental-prometheus-rw)
    k6_args+=("/scenarios/$scenario_file")
    set +e
    compose --profile tools run --rm -T k6 "${k6_args[@]}" 2>&1 | tee "$dir/k6.log"
    code="${PIPESTATUS[0]}"
    set -e
  fi
  finished="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  kill "$sampler" 2>/dev/null || true
  wait "$sampler" 2>/dev/null || true
  kill "$sink_sampler" 2>/dev/null || true
  wait "$sink_sampler" 2>/dev/null || true

  curl -fsS "http://127.0.0.1:$FAKE_PORT/stats" >"$dir/fake-stats-after.json" || true
  snapshot_metrics "$dir/metrics-after.prom"
  # Per-replica sink state captured the instant load stopped (pre-drain): this
  # is where a "missing" usage row is attributed to still-QUEUED (depth>0) vs
  # DROPPED (dropped delta) vs genuinely absent. sink-after.json = pre-drain.
  scrape_sink_metrics "$dir/sink-after.json" || true
  if declare -F target_query_usage >/dev/null; then
    # Drain the usage sink before reconciling token totals: poll the summed
    # per-replica queue_depth down to 0 (bounded), rather than a fixed sleep
    # that a real backlog outruns. Neither below affects measurement integrity:
    # the sampler and k6 are already stopped, so latency & CPU stats are frozen.
    drain_usage_sink "$dir/sink-drain.json"
    settle_usage_rows "$dir"
    # Post-drain scrape: depth should now be ~0; rows written = delta of
    # usage-before/after, which should reconcile with fake-llm ground truth.
    scrape_sink_metrics "$dir/sink-after-drain.json" || true
  fi
  if [[ "$TARGET" != "baseline" ]]; then
    compose logs --no-color --since "$started" gateway >"$dir/gateway.log" 2>&1 || true
  else
    : >"$dir/gateway.log"
  fi
  RUN_K6_ENV=("${run_env[@]}")
  write_meta "$dir" "$scenario_name" "$rep" "$code" "$started" "$finished"

  # 99 = thresholds crossed (an SLO miss: a result, not a failure of the rig).
  if [[ "$code" != 0 && "$code" != 99 ]]; then
    echo "  warn: k6 exited $code (not a threshold miss); see $dir/k6.log" >&2
  fi
  [[ -f "$dir/summary.json" ]] || die "$GENERATOR wrote no summary ($dir/k6.log, $dir/generator.log)"
  python3 "$HERE/tools/report.py" rep "$dir" >/dev/null

  # Put the caller's config selection back (see the export above).
  if ((cfg_saved)); then
    if [[ -n "$cfg_prev" ]]; then export "$cfg_var=$cfg_prev"; else unset "$cfg_var"; fi
  fi
}

make_run_id() {
  local ts="$1" scenario_file="$2" target="$3" tier="$4"
  local sbase
  sbase="$(basename "$scenario_file" .js)"
  local id="${ts}_${sbase}_${target}_${PROFILE}"
  if [[ "$MODE_EXPLICIT" == 1 && "$target" != "baseline" && -n "$tier" ]]; then
    id+="_${tier}"
  fi
  ((REPLICAS > 1)) && id+="_x${REPLICAS}"
  echo "$id"
}

run_scenario() {
  local name="$1" scenario_file
  scenario_file="$(resolve_scenario "$name")"
  (
    if [[ "$scenario_file" == 00-* && "$TARGET_SET" == 0 ]]; then
      TARGET="baseline"
      resolve_target
    fi
    # Enforce a target's per-scenario tier restriction for a direct `run` too,
    # not only for a campaign.
    if ! target_allows_scenario_mode "$(basename "$scenario_file")" "${GATEWAY_MODE:-${TARGET_TIER:-}}"; then
      die "target '$TARGET' restricts $(basename "$scenario_file") to mode(s): $(for e in "${TARGET_SCENARIO_MODES[@]}"; do [[ "$(basename "$scenario_file")" == *"${e%%:*}"* ]] && echo "${e#*:}"; done | paste -sd, -) (requested ${GATEWAY_MODE:-${TARGET_TIER:-none}})"
    fi
    local ts run_id run_dir rep
    ts="$(date -u +%Y%m%dT%H%M%SZ)"
    run_id="$(make_run_id "$ts" "$scenario_file" "$TARGET" "${TARGET_TIER:-}")"
    run_dir="$RESULTS/$PROFILE/$TARGET/$run_id"
    mkdir -p "$run_dir"
    for ((rep = 1; rep <= REPEAT; rep++)); do
      run_once "$scenario_file" "$run_dir" "$rep"
    done
    python3 "$HERE/tools/report.py" run "$run_dir"
    log "report: $run_dir/report.md"
  )
}

discover_all_targets() {
  (cd "$HERE/targets" && ls -d ./*/ | sed 's|^\./||; s|/$||' | sort)
}

run_campaign() {
  local -a pos_scenarios=() rest_opts=()
  while (($#)); do
    case "$1" in
      -*) break ;;
      *) pos_scenarios+=("$1"); shift ;;
    esac
  done
  parse_opts "$@"
  resolve_profile
  [[ "$GENERATOR" == native && "$MONITORING" == 1 ]] && die "the native generator has no Prometheus remote write; drop --monitoring"
  [[ -n "$GATEWAY_MODE" ]] || die "campaign requires an explicit strict tier: pass -m relay or -m governance"

  ((${#pos_scenarios[@]} == 0)) && pos_scenarios=("01")
  local -a targets=()
  if [[ "$TARGET_SET" == 0 || "$TARGET" == "all" ]]; then
    local cand
    for cand in $(discover_all_targets); do
      if ( TARGET="$cand"; resolve_target >/dev/null 2>&1 ); then
        targets+=("$cand")
      fi
    done
    log "campaign ($GATEWAY_MODE tier): auto-selected compatible targets: ${targets[*]}"
  else
    IFS=', ' read -ra targets <<<"$TARGET"
  fi
  ((${#targets[@]})) || die "no targets selected for campaign (mode=$GATEWAY_MODE)"

  local t s sfile
  for t in "${targets[@]}"; do
    ( TARGET="$t"; resolve_target; check )
  done

  local -a sfiles=()
  local has_baseline=0
  for s in "${pos_scenarios[@]}"; do
    sfile="$(resolve_scenario "$s")"
    [[ "$sfile" == 00-* ]] && has_baseline=1
    sfiles+=("$sfile")
  done
  if [[ "$WITH_BASELINE" == 1 && "$has_baseline" == 0 ]]; then
    sfiles=("$(resolve_scenario "00")" "${sfiles[@]}")
  fi

  local campaign_ts
  campaign_ts="$(date -u +%Y%m%dT%H%M%SZ)"
  declare -A run_dirs=()
  local -a pairs=() all_dirs=()
  for sfile in "${sfiles[@]}"; do
    if [[ "$sfile" == 00-* ]]; then
      local b_id b_dir
      b_id="$(make_run_id "$campaign_ts" "$sfile" "baseline" "baseline")"
      b_dir="$RESULTS/$PROFILE/baseline/$b_id"
      mkdir -p "$b_dir"
      run_dirs["$sfile|baseline"]="$b_dir"
      pairs+=("$sfile|baseline")
      all_dirs+=("$b_dir")
    else
      for t in "${targets[@]}"; do
        local tier r_id r_dir
        tier="$(TARGET="$t"; resolve_target; printf '%s' "${TARGET_TIER:-}")"
        if ! ( TARGET="$t"; resolve_target >/dev/null 2>&1
               target_allows_scenario_mode "$(basename "$sfile")" "${GATEWAY_MODE:-}" ); then
          log "campaign: skipping $t on $(basename "$sfile") (target restricts this scenario to another tier)"
          continue
        fi
        r_id="$(make_run_id "$campaign_ts" "$sfile" "$t" "$tier")"
        r_dir="$RESULTS/$PROFILE/$t/$r_id"
        mkdir -p "$r_dir"
        run_dirs["$sfile|$t"]="$r_dir"
        pairs+=("$sfile|$t")
        all_dirs+=("$r_dir")
      done
    fi
  done

  log "campaign: ${#pairs[@]} (scenario, target) cell(s) x $REPEAT interleaved round(s) on profile '$PROFILE' (tier: $GATEWAY_MODE)"
  local schedule_log="$RESULTS/$PROFILE/campaign_${campaign_ts}.jsonl"
  mkdir -p "$(dirname "$schedule_log")"

  local rep pair cur_sfile cur_target cur_dir
  for ((rep = 1; rep <= REPEAT; rep++)); do
    local -a shuffled=()
    mapfile -t shuffled < <(python3 - "$rep" "${pairs[@]}" <<'PY'
import random, sys
rng = random.Random()
items = list(sys.argv[2:])
rng.shuffle(items)
for it in items:
    print(it)
PY
    )
    log "campaign round $rep/$REPEAT order: ${shuffled[*]}"
    python3 -c 'import json,sys; print(json.dumps({"round": int(sys.argv[1]), "order": sys.argv[2:]}))' \
      "$rep" "${shuffled[@]}" >>"$schedule_log"
    for pair in "${shuffled[@]}"; do
      cur_sfile="${pair%%|*}"
      cur_target="${pair#*|}"
      cur_dir="${run_dirs[$pair]}"
      # Run each cell in a subshell so one target's failure (e.g. a load
      # generator that cannot reach the top step) does not abort the whole
      # campaign: record it and continue to the remaining targets.
      if ! (
        TARGET="$cur_target"
        resolve_target
        FRESH=1
        run_once "$cur_sfile" "$cur_dir" "$rep"
      ); then
        log "warn: ${cur_target} ${cur_sfile##*/} rep ${rep} failed; continuing campaign"
        printf '%s\n' "{\"round\": $rep, \"target\": \"$cur_target\", \"scenario\": \"$(basename "$cur_sfile" .js)\", \"status\": \"failed\"}" >>"$schedule_log"
      fi
    done
  done

  # Tear down the last target stack so no container lingers after the campaign.
  ( TARGET="${targets[0]}"; resolve_target; MONITORING=1; compose --profile tools down -v --remove-orphans >/dev/null 2>&1 || true )

  # Render baseline reports first so gateway reports pick up net_p50_ms / net_p99_ms!
  for cur_dir in "${all_dirs[@]}"; do
    [[ "$cur_dir" == */baseline/* ]] || continue
    python3 "$HERE/tools/report.py" run "$cur_dir"
    log "baseline report: $cur_dir/report.md"
  done
  for cur_dir in "${all_dirs[@]}"; do
    [[ "$cur_dir" == */baseline/* ]] && continue
    python3 "$HERE/tools/report.py" run "$cur_dir"
    log "report: $cur_dir/report.md"
  done
  log "campaign complete; interleaved schedule recorded in $schedule_log"
}

# --- argument parsing ----------------------------------------------------

parse_opts() {
  while (($#)); do
    case "$1" in
      -p | --profile) PROFILE="${2:?}"; shift 2 ;;
      -t | --target) TARGET="${2:?}"; TARGET_SET=1; shift 2 ;;
      -m | --mode)
        GATEWAY_MODE="${2:?}"; MODE_EXPLICIT=1; shift 2
        [[ "$GATEWAY_MODE" == relay || "$GATEWAY_MODE" == governance ]] \
          || die "--mode must be 'relay' or 'governance'"
        export GATEWAY_MODE ;;
      --repeat) REPEAT="${2:?}"; shift 2; [[ "$REPEAT" =~ ^[1-9][0-9]*$ ]] || die "--repeat needs a positive integer" ;;
      --replicas) REPLICAS="${2:?}"; shift 2; [[ "$REPLICAS" =~ ^[1-9][0-9]*$ ]] || die "--replicas needs a positive integer" ;;
      --monitoring) MONITORING=1; shift ;;
      -g | --generator) GENERATOR="${2:?}"; shift 2
        [[ "$GENERATOR" == k6 || "$GENERATOR" == native ]] || die "--generator must be k6 or native" ;;
      --no-fresh) FRESH=0; shift ;;
      --with-extended) WITH_EXTENDED=1; shift ;;
      --with-soak) WITH_SOAK=1; shift ;;
      --with-baseline) WITH_BASELINE=1; shift ;;
      -e) [[ "${2:-}" == *=* ]] || die "-e needs KEY=VALUE"; K6_ENV+=("$2"); shift 2 ;;
      *) die "unknown option '$1'" ;;
    esac
  done
}

usage() { sed -n '2,25p' "$0" | sed 's/^# \{0,1\}//'; }

cmd="${1:-}"
[[ -n "$cmd" ]] || { usage; exit 1; }
shift

case "$cmd" in
  check)
    parse_opts "$@"; resolve_profile; resolve_target; check ;;
  build)
    parse_opts "$@"; resolve_profile; resolve_target; need docker; build ;;
  up)
    parse_opts "$@"; resolve_profile; resolve_target; check; fresh_stack; mint_key >/dev/null
    log "API key in $STATE/api_key; gateway ($TARGET) http://127.0.0.1:$GATEWAY_PORT" ;;
  logs)
    parse_opts "$@"; resolve_profile; resolve_target
    compose logs --no-color --tail 200 gateway ;;
  down)
    # Every target shares the project name and the service names, so one
    # target's compose file brings down whichever is running.
    parse_opts "$@"; resolve_profile; resolve_target; MONITORING=1
    compose --profile tools down -v --remove-orphans ;;
  run)
    scenario="${1:-}"; [[ -n "$scenario" ]] || die "run needs a scenario (e.g. 01)"; shift
    parse_opts "$@"; resolve_profile
    if [[ "$scenario" == 00* && "$TARGET_SET" == 0 ]]; then
      TARGET="baseline"
    fi
    resolve_target
    [[ "$TARGET" == "baseline" ]] || check
    [[ "$GENERATOR" == native && "$MONITORING" == 1 ]] && die "the native generator has no Prometheus remote write; drop --monitoring"
    run_scenario "$scenario" ;;
  suite)
    parse_opts "$@"; resolve_profile; resolve_target; check
    ((${#K6_ENV[@]} == 0)) || die "suite runs every scenario with its defaults; use 'run' for -e overrides"
    # Derived from scenarios/*.js, never a fixed list: a scenario that exists
    # runs, and one that does not is not silently skipped.
    mapfile -t list < <(suite_scenarios)
    ((${#list[@]})) || die "no scenarios found in $HERE/scenarios"
    log "suite: ${#list[@]} scenario(s): ${list[*]}"
    for s in "${list[@]}"; do run_scenario "$s"; done ;;
  campaign)
    run_campaign "$@" ;;
  report)
    [[ -n "${1:-}" ]] || die "report needs a result directory"
    python3 "$HERE/tools/report.py" run "$1" ;;
  compare)
    [[ -n "${1:-}" && -n "${2:-}" ]] || die "compare needs two result directories"
    python3 "$HERE/tools/report.py" compare "$1" "$2" ;;
  publish)
    # The website reads exactly these files: the dataset is derived from the
    # raw result directories, so a page cannot show a number that no run
    # produced. Runs that are not publishable are listed with the reason.
    pub_runs=()
    if (($#)); then
      pub_runs=("$@")
    else
      while IFS= read -r d; do pub_runs+=("$d"); done \
        < <(find "$RESULTS" -name report.md -printf '%h\n' 2>/dev/null | sort -u)
    fi
    ((${#pub_runs[@]})) || die "no run directories to publish (run a scenario first)"
    python3 "$HERE/tools/publish.py" --raw "$HERE/site/public/raw" "${pub_runs[@]}" ;;
  index)
    python3 "$HERE/tools/charts.py" index "$RESULTS" ;;
  chart)
    kind="${1:-}"
    [[ "$kind" == "series" || "$kind" == "bars" ]] || die "chart needs a kind: chart series|bars OUTFILE ..."
    shift
    [[ -n "${1:-}" ]] || die "chart needs an output path (e.g. results/charts/x.svg)"
    python3 "$HERE/tools/charts.py" "$kind" "$@" ;;
  -h | --help | help)
    usage ;;
  *)
    usage; exit 1 ;;
esac
