# Changelog

Every change to the harness, the targets and the published dataset. The format
follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/); this project
does not yet have versioned releases, so entries are grouped by date and the
harness behaviour a published number depends on is called out explicitly.

A result is only comparable within the harness revision and the pinned target
digest that produced it: `meta.json` records both, and `tools/publish.py`
refuses a run that cannot be traced to a commit or a digest. When a change here
invalidates earlier runs, the entry says so.

## Unreleased

### Added

- The site shows Streaming and Messages (`13`, `17`) as p99 above the same level
  without a gateway, plus the error rate where a level exceeded 1% errors.
  `ramp.error_rate` in the dataset holds the failed share per level and
  repetition. No gateway run was repeated.
- `publish` accepts ramps with `-t baseline` and stores them as `ramp_baselines`:
  `./run.sh run 13 -t baseline -p capacity --repeat 2 -e GATEWAY_URL=http://fake-llm:9000`.
  At 6,500 streams two of four such runs missed the 3 s SLO, so the rig, not only
  a gateway, limits that level. No published result changes: no gateway failed
  only there.
- **agentgateway target** (`cr.agentgateway.dev/agentgateway@sha256:d6298255…`,
  v1.8.1), a single Rust process. It serves OpenAI Chat Completions, Anthropic
  Messages and OpenAI Responses natively and translates to the `custom` upstream
  (fake-llm) format, so one model entry answers all three dialects. Dual tier:
  `config.yaml` (no database, zero per-request writes) is relay;
  `config-governance.yaml` sets `config.database`, which writes one
  `request_logs` row per LLM request (tokens, cost, TTFT/TPOT) and is
  governance. Prompt bodies are never stored. Inbound virtual keys are strict;
  a `/health` directResponse route gives run.sh a readiness probe. No per-request
  timing header and no proxy-port `/metrics`, so reports use end-to-end rate and
  latency and the governance tier reconciles `request_logs`.
- `CHANGELOG.md` and a matching site page so readers can see what changed and
  when.

### Published data (2026-12-24)

- Scenario `17` (streamed Anthropic Messages) is published for all targets;
  litellm governance only.
- Governance records carry `lost_records` (missing usage rows per repetition);
  the site marks a result with `**` when the mean is above 0.1%.
- `publish` averages a level's p99 only over repetitions that got answers. k6
  reports 0 when no request succeeded, which made a crashed gateway look fast.

### Methodology change (2026-12-23)

- **New scenario `17-messages-stream-concurrency`:** the ramp of `13` through
  Anthropic `POST /v1/messages`. litellm runs governance only (its Rust server);
  its `fake-realistic` now maps to an upstream model with the same timing.
- `CONTRIBUTING.md`: how to run the same harness and send results.
- **Five published scenarios instead of eight:** `00`, `03`, `04`, `12`, `13`,
  all on `capacity`, two repetitions. `publish` refuses the rest
  (`PUBLISHED_SCENARIOS`). Earlier data is not comparable.
- `03` ramps 500 to 25,000 req/s in ten uneven steps (`LEVELS`); `04` is now a
  ramp (500 to 10,000 req/s) and `fake-tools` answers
  without delay; `13` goes from 500 to 6,500 streams with a 3 s SLO.
- The `capacity` profile gives `fake-llm` 5 cores instead of 2: at 2 it, not the
  gateway, was the limit at about 2,200 paced streams.
- The site shows one table per tier: highest level per test, plus CPU and RAM
  while 1,000 req/s is held. Results of the older scenarios were removed.
- einfachllm was repeated on v0.5.1. On v0.5.0 it reached 3,500 req/s in `04`
  and lost 7,259 usage records in one of two runs.
- Bifrost ran out of memory (5 GB) and exited at 3,500 req/s in `04` in every
  run. `publish` now accepts a run whose gateway crashed when the pin can be
  verified from the commit that ran.
- Ramps stop after three steps from the first miss (`STOP_AFTER_FAILED`).
- `LEVELS` is implemented for k6 only; `-g native` still uses the old step plan, so
  do not mix the two generators.
- **`12` now tests failover on every gateway that has it.** Before, only
  einfachllm and litellm had a fallback chain; on the others `fake-failover`
  reached a healthy upstream and would have passed without failing over. kong OSS
  has no model failover and is N/A.

### Fixed

- **kong was limited to one nginx worker on every profile.** It now runs one per
  gateway core. Every earlier kong result on a profile with more than one gateway
  core understates it and has to be repeated.
- **LiteLLM relay runs were not relay runs.** `disable_spend_logs` and
  `disable_error_logs` sat under `litellm_settings`, where the proxy ignores
  them; they are `general_settings` keys. Observed on v1.115.0: one
  `LiteLLM_SpendLogs` row per request in relay mode, none after the move. The
  earlier published litellm relay cells used the same config, so read them as
  governance-like until they are re-run.
- **agentgateway and kong logged every request to stdout** while other targets
  ran with access logs off. agentgateway ignores `LOG_LEVEL` (it reads
  `RUST_LOG`), and kong's access log needs `KONG_PROXY_ACCESS_LOG=off`. Both are
  now silent; earlier runs of these two include the logging cost. new-api has no
  such switch and still logs.
- **Late usage rows were counted as lost.** The harness queried the usage table
  once, right after the load, for targets that expose no queue depth. It now
  polls until the tokens match the upstream or the row count stops moving
  (`USAGE_STABLE_SECS`, `USAGE_SETTLE_TIMEOUT`). At 20 req/s litellm went from a
  reported 12-17% loss to 0%. Earlier litellm loss figures are not reliable.
- **Ramps no longer claim an SLO pass.** `slo_passed` was derived from k6
  thresholds, which always pass on a stepped scenario, so it was `true` even for
  a ramp with 53% errors. It is now `null` for stepped runs, new campaign
  reports print `n/a (ramp)`, and the published `03` data is corrected. The
  result of a ramp is `best_step_target`; no measured number changed. Raw
  `report.md` files published earlier keep their old `pass` label.
- The "Knee not reached" note on the results page called the highest step an
  upper bound; it is a lower bound.
- `BACKLOG.md`: bifrost governance does break inside the `capacity` ramp (at
  6,500 req/s), ~544 req/s on `small` is a ramp average rather than a cap, and
  k6 was not near its CPU quota at 7,500 req/s.

### Changed

- **Pins moved to the newest stable releases (2026-12-23):** einfachllm v0.5.1,
  litellm v1.115.0, bifrost v2.9.2, new-api v1.0.0-rc.53, gomodel v0.2.14, and
  the rebuilt kong 3.9.5 image. agentgateway v1.8.1 and portkey v1.15.2 were
  already current. Runs on the old digests are not comparable with new ones.
- bifrost and gomodel now report usage accounting in the governance tier.
- **Publish provenance is stricter.** `tools/publish.py` now refuses a run whose
  `target_version` says `local build` / `built from this checkout` even when
  Docker recorded a content digest, and refuses a repetition set whose reps ran
  different image digests or version lines. Previously a locally built gateway
  tagged with a `@sha256:` digest was publishable under the pinned release.
  Any run published before this change that carries a local-build label is not
  a release measurement.
- `README.md` now states 12 extended scenarios (`05..16`), describes the
  non-streamed, SSE, Anthropic Messages and OpenAI Responses paths instead of
  the stale "v0.1 relay only" note, and documents that `publish` prunes any
  scenario it was not given in the same invocation.
- `site/public/data/targets.json` (hand-maintained, not generated) pins
  einfachllm `v0.4.0` (`8cfb0bc3…`) and litellm `v1.112.0` (`7e26f198…`) and
  completes the bifrost digest; every entry now equals its `compose.yaml`.

- `targets/einfachllm/NOTES.md` records the v0.4.0 pin (`f42a103`) and the
  post-release spend-ledger/sink fixes (`b3efa5d`, `63e9848`, `8ce8a1a`) that
  are **not** in the image, so multi-pod budget/sink runs are read as v0.4.0
  behaviour.
- A guard note in `targets/einfachllm/config/einfachllm.yaml`: no `cache_policy`
  may be attached to the loadtest team, because the fixed lorem prompt would
  turn a throughput run into a cache-hit test.
- `BACKLOG.md`: the current state of every scenario and target (done, needs a
  re-run, never run) and the known open issues, so the next run is planned from
  a file instead of from memory.

- **LiteLLM Rust fast path for the Messages scenarios.** `LITELLM_RUST_FIRST=true`
  (default on) puts v1.112.0's `litellm-gateway` Rust binary in front of Python.
  It admits only `POST /v1/messages` for Claude-on-Anthropic deployments whose
  config declares `master_key` and contains no unsupported setting; everything
  else is forwarded to Python, and `x-litellm-gateway` names the server.
  Scenarios 08/09 therefore mount a new Claude-only
  `targets/litellm/config-rust-messages.yaml` and are served in Rust; 01/02/04
  keep their existing configs and stay on Python, so the chat numbers remain
  comparable with the Dec 5 run.
- **LiteLLM's Messages path is governance-only.** The Rust path needs spend
  logging on, and the relay tier needs it off, so the two are mutually
  exclusive. A new `TARGET_SCENARIO_MODES` hook enforces it: a relay campaign
  skips litellm for 08/09 and a direct `run -m relay` refuses, instead of
  reporting a tier the target cannot honour.
- `run.sh` records which target config a run mounted in `meta.json`, so a
  Rust-path measurement is distinguishable from a Python-path one.

### Added

- **Single-target scenarios are no longer published.** `14-budget-limits`,
  `15-team-budget` and `16-sink-capacity` only ever ran on einfachllm, and a
  one-column set sitting next to the cross-target cells invites a ranking that
  means nothing. `publish` now keeps them off the site via
  `SINGLE_TARGET_SCENARIOS`; the runs stay under `results/` and can be
  published again by removing the id from that set once they cover more than
  one gateway.
- **`publish` refuses to silently drop published cells.** A publish invocation
  replaces the whole published set, so publishing one scenario deletes every
  other scenario's data. It now aborts with the list of cells that would
  disappear; `OGB_PUBLISH_ALLOW_PRUNE=1` allows the removal when it is intended.

### Fixed

- **`run_once` aborted every repetition with `cfg_saved: unbound variable`.**
  PR #27 added the restore half of the per-scenario config selection but not
  the block that defines `cfg_saved`, so under `set -u` every rep exited after
  writing its summary and report. A campaign recorded those cells as failed
  even though the measurements were complete. Both halves are now present, and
  the caller's `LITELLM_CONFIG_FILE` is restored after each run.
- **Directory bind mounts were not made readable.** `make_bind_mounts_readable`
  only chmod'ed the bind source itself, so `./targets/einfachllm/config:/app/config`
  left the `600`-mode `einfachllm.yaml` unreadable to the container. The whole
  governance tier failed with `could not read /app/config/einfachllm.yaml:
  Permission denied (os error 13)` and the target never became healthy. It now
  walks a directory bind and makes every regular file readable.
- **Every kong cell failed** in the v0.4.0 campaign: `targets/kong/kong.yaml`
  was mode `600` in the checkout (a `0077` umask), so the Kong container could
  not read its declarative config. `run.sh` now makes the compose bind-mount
  sources readable before every build/up.
- **Every litellm cell was OOM-killed** at the `small` profile's 512 MiB,
  because the profile cap unconditionally overrode the target's documented
  5 GiB. The effective gateway cap is now the larger of the profile's
  `GATEWAY_MEM` and the target's minimum, resolved before compose runs and
  recorded in `meta.json`. (PR #25.)

## 2026-12-06

### Added

- Scenarios `14-budget-limits`, `15-team-budget` and `16-sink-capacity`
  (einfachllm only), and per-replica sink observability: `run.sh` scrapes
  `einfachllm_sink_queue_depth`, `einfachllm_sink_dropped_total` and
  `einfachllm_stranded_spend` from every replica, drains the usage sink before
  the post-run snapshot, and samples the sink series during a run.
- `tools/report.py` reports per-pod queued vs dropped vs stranded rows and the
  per-step backlog of a capacity ramp, separating a throughput backlog from
  data loss.

### Changed

- Capacity and budget profiles (`x3`, `x5`, `r5`, `capacity`) were sized so the
  gateway, load generator and Postgres never share a core.

## 2026-12-05

### Added

- Strict capability tiers: `./run.sh campaign` requires `-m relay` or
  `-m governance`, and a target declares `TARGET_SUPPORTED_MODES`. `relay`
  means zero per-request DB writes; `governance` means a per-request usage row
  in the rig's Postgres.
- Core vs extended split: `scenarios/00..04` are the cross-target core;
  `scenarios/extended/05..16` are specialized and run on demand.
- einfachllm `v0.4.0` pinned by digest (`ghcr.io/einfachllm/einfachllm@sha256:
  8cfb0bc3…`) and the core relay/governance runs published against it.
- Leaderboard tier filter (All / Governance / Relay) and a phone-friendly
  ranked bar list on the site.

### Fixed

- Kong `04-agentic-payloads`: the ai-proxy body-introspection limit was raised
  so the 64 KiB payload is proxied, not rejected; the scenario was re-run.
- GoModel Messages published in the governance tier.

## 2026-12-04

### Added

- GoModel target (`enterpilot/gomodel@sha256:4ba44c41…`, v0.2.9).
- `13-chat-stream-concurrency`: closed-loop streamed concurrency, whose load
  unit is streams, not req/s.

### Fixed

- GoModel is measured in the governance tier (it writes two DB rows per
  request), not as a relay.

## 2026-12-03

### Added

- Methodology priority 1–3: rig baseline (`00`), capacity ramp (`03`), agentic
  payloads (`04`), and extended scenarios `05..12` (soak, multi-tenant DB
  audit, rate limits, Anthropic Messages, OpenAI Responses, failover chaos).
- Stack totals in headlines, Messages ingress-mode badges (`translated` vs
  `passthrough`), and correct multi-repetition metadata.
- The test plan with measured/expected status.

## 2026-12-02

### Added

- Initial harness: `run.sh` driver (`check`, `build`, `up`, `run`, `suite`,
  `report`, `compare`, `index`, `chart`, `publish`), profiles under
  `profiles/*.env`, and the first targets (einfachllm, litellm).
- Anthropic Messages scenario across all targets.
- The results website (VitePress), built on pull requests and deployed from
  `main`; Gateways page, dark theme, and per-target licenses.
- A generated dataset: `tools/publish.py` derives the site data and raw tree
  from result directories and refuses runs that are not publishable.

### Fixed

- Fairness and reporting defects found by the site: measured window anchored to
  the real test start, correct resource accounting, and no unsourced claims.
- Site only lists the targets that were actually measured; removed the
  functionality comparison that scored missing capabilities as zero.
