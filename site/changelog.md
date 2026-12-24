---
title: Changelog
---

# Changelog

What changed in the harness, the targets and the published dataset, newest
first. The canonical file is
[`CHANGELOG.md`](https://github.com/einfachllm/opengatewaybench/blob/main/CHANGELOG.md)
in the repository; this page mirrors it for readers of the site.

A result is only comparable within the harness revision and the pinned target
digest that produced it. `meta.json` records both, and the publish step refuses
a run that cannot be traced to a commit or a digest. When a change invalidates
earlier runs, the entry says so.

## 24 December 2026

- The Streaming and Messages tables show the latency a gateway adds, compared
  with new runs without a gateway, and the error rate where requests failed. The
  gateway measurements are unchanged.
- The runs without a gateway show that 6,500 streams is the limit of our test
  setup, so times at that level are not comparable.
- New test: streamed Anthropic Messages, on all gateways.
- Results are marked with \*\* when a gateway lost usage records.
- A level where a gateway answered nothing no longer counts as 0 ms in the
  response time tables.

## 23 December 2026

- New results for all gateways on their newest releases. Older results were
  removed because they are not comparable.
- Four tests instead of many: streaming, ramp, agentic and failover.
- Kong was repeated: our setup had limited it to one worker process.
- einfachllm was repeated on v0.5.1, which fixes slow agentic requests. On
  v0.5.0 it reached 3,500 agentic req/s and lost 7,259 usage records in one of
  two agentic runs. Its other test levels were the same.

## Earlier changes

### Added

- **agentgateway target** (v1.8.1): serves OpenAI Chat Completions, Anthropic
  Messages and OpenAI Responses and translates to the `custom` upstream. Relay
  writes nothing per request; governance sets `config.database` and writes one
  `request_logs` row per request (tokens, cost, TTFT/TPOT), never prompt bodies.
- This changelog.

- LiteLLM's Messages scenarios (08/09) can now run on v1.112.0's Rust fast
  path (`LITELLM_RUST_FIRST=true`), from a Claude-only config; chat stays on
  Python so its numbers stay comparable. Because the Rust path needs spend
  logging and the relay tier forbids it, litellm's Messages path is
  governance-only.

### Added

- The single-gateway scenarios (`14` budget, `15` team budget, `16` sink
  capacity) are no longer published: one column is not a comparison. They stay
  measured under `results/`.
- `publish` now refuses to drop an already-published cell that is missing from
  the invocation, instead of deleting it silently. `OGB_PUBLISH_ALLOW_PRUNE=1`
  opts in to the removal.

### Fixed

- `run_once` aborted with `cfg_saved: unbound variable` after writing each
  repetition's summary, so campaigns marked complete cells as failed.
- A directory bind mount (`./targets/einfachllm/config:/app/config`) left its
  `600`-mode config unreadable to the container, which failed the whole
  governance tier; bind mounts are now walked and every file made readable.
- Every kong cell failed because a `600`-mode `kong.yaml` was unreadable to the
  container; every litellm cell was OOM-killed at 512 MiB. Bind mounts are now
  made readable and the gateway cap is the larger of the profile and the
  target's minimum.

### Changed

- **Publish provenance is stricter.** A run whose `target_version` says
  `local build` / `built from this checkout` is refused even when Docker
  recorded a `@sha256:` digest, and a repetition set whose reps ran different
  digests or version lines is refused. Previously a locally built gateway
  tagged with a digest was publishable under the pinned release.
- The README states 12 extended scenarios (`05..16`), describes the streaming
  and Messages/Responses paths instead of "v0.1 relay only", and documents that
  publish prunes any scenario it was not given in the same invocation.
- `site/public/data/targets.json` pins einfachllm `v0.4.0` (`8cfb0bc3…`) and
  litellm `v1.112.0` (`7e26f198…`), and completes the bifrost digest.

### Added

- `targets/einfachllm/NOTES.md` records the v0.4.0 pin (`f42a103`) and the
  post-release spend-ledger/sink fixes (`b3efa5d`, `63e9848`, `8ce8a1a`) that
  are **not** in the image.
- A guard in `targets/einfachllm/config/einfachllm.yaml`: no `cache_policy` on
  the loadtest team, because the fixed prompt would make every request a hit.

## 2026-12-06

### Added

- Scenarios `14-budget-limits`, `15-team-budget`, `16-sink-capacity`
  (einfachllm only) and per-replica sink observability: every replica's
  `/metrics` is scraped for queue depth, dropped rows and stranded spend; the
  sink is drained before the post-run snapshot and sampled during the run.

### Changed

- Capacity and budget profiles were sized so gateway, generator and Postgres
  never share a core.

## 2026-12-05

### Added

- Strict capability tiers: a campaign requires `-m relay` or `-m governance`;
  relay means zero per-request DB writes, governance means a per-request usage
  row in Postgres.
- Core (`00..04`) vs extended (`05..16`) scenario split.
- einfachllm `v0.4.0` pinned by digest and the core relay/governance runs
  published against it; tier filter on the leaderboard, mobile bar list.

### Fixed

- Kong's agentic payload was rejected by body introspection, not proxied; the
  limit was raised and the scenario re-run. GoModel Messages published in the
  governance tier.

## 2026-12-04

### Added

- GoModel target (v0.2.9) and `13-chat-stream-concurrency`, whose load unit is
  streams, not req/s.

### Fixed

- GoModel is measured in the governance tier (two DB rows per request).

## 2026-12-03

### Added

- Rig baseline (`00`), capacity ramp (`03`), agentic payloads (`04`) and
  extended scenarios `05..12`.
- Anthropic Messages ingress badges (`translated` vs `passthrough`), stack
  totals in headlines, correct multi-repetition metadata, and the test plan.

## 2026-12-02

### Added

- The harness (`check`, `build`, `up`, `run`, `suite`, `report`, `compare`,
  `index`, `chart`, `publish`), resource profiles, the first targets, the
  Messages scenario and the results website with a generated dataset.

### Fixed

- Fairness and reporting defects: measured window anchored to the real start,
  correct resource accounting, no unsourced claims, no feature matrix that
  scores a missing capability as zero.
