# Backlog

The state of the benchmark, so the next run is planned from a file and not from
memory. `CHANGELOG.md` records what changed; this file records what is measured,
what is stale, and what is still open.

Legend: **done** = 3 repetitions on the pinned digest, publishable.
**partial** = fewer than 3 reps, or one target/profile only.
**stale** = measured on an older target version. **never** = no run exists.
**invalid** = only local-build runs (refused by `publish.py`).

## Scenarios

Core (`scenarios/00..04`), `small` profile, 3 reps, all targets:

| id | state | notes |
|---|---|---|
| `00-baseline-fake` | done | floor for net latency; refresh whenever the core set is re-run |
| `01-chat-nonstream` | in progress | 3-rep v0.4.0 runs exist for the 2026-12-05 set; a fresh campaign is running |
| `02-chat-stream` | in progress | same |
| `03-ramp-to-break` | deferred | the Dec 5 `capacity` set has 1 rep per target. `03` is **not** being run for now (decision 2026-12-07). On `small` the 2 GiB k6 generator is OOM-killed (exit 137) by any target that queues (portkey), and 1 core caps every target at ~544 req/s, so `small` cannot show a real knee. Do not publish a `small` `03` as the ramp number |
| `04-agentic-payloads` | in progress | same as 01/02 |

Extended (`scenarios/extended/05..16`):

| id | state | notes |
|---|---|---|
| `05-soak` | invalid | only `r5-high` local-build runs; needs 1 h/rep on the pinned digest |
| `06-multi-tenant` | never | needs a Postgres token-accounting reconciliation run |
| `07-rate-limits` | never | needs the litellm `fake-limited` config |
| `08-messages-nonstream` | stale | site has v0.3.0 einfachllm; `results/` only has gomodel. **litellm: governance-only** (its Rust path needs spend logging, which relay forbids); a relay campaign skips it |
| `09-messages-stream` | never | litellm: governance-only, as `08` |
| `10-responses-nonstream` | done (governance) | 3 reps for all six governance targets (agentgateway, bifrost, einfachllm, gomodel, litellm, new-api). litellm is Python-only (`reason=route`; Rust covers `/v1/messages`). Not yet run in relay |
| `11-responses-stream` | done (governance) | 3 reps, same six targets; litellm Python-only, as `10`. Not yet run in relay |
| `12-failover-chaos` | never | |
| `13-chat-stream-concurrency` | never | load unit is streams, not req/s |
| `14-budget-limits` | not published | einfachllm only — a single-column comparison is not a comparison, so it is in `SINGLE_TARGET_SCENARIOS` and stays off the site. Runs stay under `results/` |
| `15-team-budget` | not published | einfachllm only, as `14`. Useful internally for the sink/budget story, not for a gateway comparison |
| `16-sink-capacity` | not published | einfachllm only, as `14`/`15` |

## Targets

| target | version | state |
|---|---|---|
| `einfachllm` | v0.4.0 `8cfb0bc3…` | core done on 2026-12-05; extended 14..16 partial. Multi-pod 15/16 measure v0.4.0's sink lag (see `results/BUG-usage-sink-deadlock.md`), not the post-release fixes |
| `litellm` | v1.112.0 `7e26f198…` | core done; needs 5 GiB, restored after PR #25. `LITELLM_RUST_FIRST=true` serves Messages (08/09) in Rust from a Claude-only config; chat (01/02/04) stays on Python |
| `bifrost` | v2.7.0 `5d36913f…` | core done, both tiers |
| `kong` | 3.9.5 `e9b87ddd…` | core done; EOL 2025-12-12 |
| `new-api` | v1.0.0-rc.52 | core done (governance only) |
| `portkey` | v1.15.2 `97f094d9…` | core done (relay only) |
| `gomodel` | v0.2.9 `4ba44c41…` | core done, both tiers |
| `agentgateway` | v1.8.1 `d6298255…` | new; core runs in the current campaign |

## Open issues

- **einfachllm sink fan-out.** At 200 keys the async usage sink backlogs from
  4,000 req/s and overspends the budget (23–311%) on v0.4.0. The fixes are
  upstream post-release commits (`b3efa5d`, `63e9848`, `8ce8a1a`). Publish
  multi-pod 15/16 only as a v0.4.0 limitation, or wait for a 0.4.1 that
  contains them.
- **Published dataset is stale.** `site/public/data` still shows the 2026-12-05
  core set plus a v0.3.0 Messages cell. Republish after the campaign finishes,
  in one invocation (publish prunes scenarios it is not given).
- **Publish provenance.** `publish.py` refuses local-build labels and mixed-rep
  digests; keep it that way when adding targets.
- **Rate limits are off** in both tiers except litellm's `fake-limited` config
  used by scenario 07, so 01/02/04 are pure throughput.
- **`03-ramp-to-break` is deferred.** It is not being run. If it is resumed, it
  must use `-p capacity` (8 GiB k6, 8 cores): the `small` profile's 2 GiB / 1-core
  generator is OOM-killed (exit 137) by a queuing target (portkey), and 1 core
  pins every target at ~544 req/s. `01/02/04` are fine on `small`.

## Suggested order

1. Finish the running relay+governance core campaign (01/02/04; `03` excluded), publish core + Messages.
2. Re-run `08` on the pinned digest, then `09..13`.
3. `05` soak, `06`, `07` on the `capacity`/`r5` profiles.
4. 3 reps for `14..16`; decide 0.4.0-vs-0.4.1 for the multi-pod story.

## `large` 03 cell is not a knee measurement (2026-12-09)

The `large` ramp used the default step plan (`START_RATE=100 STEP_RATE=100
STEPS=10`), so its top step was 1,000 req/s. The fast gateways met the SLO all
the way to that ceiling, so their `best_step_target` of 1,000 is just the last
configured step, not a measured break point — identical values across nine
gateways are the tell. `publish.py` therefore excludes `("03-ramp-to-break.js",
"large")` via `NON_RAMP_CELLS`; the runs stay under `results/` and `site/raw/`
as reference.

The published ramp is the `capacity` cell, which uses `500/1000/8` (500..7,500
req/s). Even there, the fastest gateways (agentgateway, bifrost, gomodel,
einfachllm, kong) sustain the full 7,500 with p99 < 25 ms, so their knee is
above the plan ceiling — `site/results.md` shows a "Knee not reached" caveat for
them. Only litellm, new-api and portkey break inside the plan.

One repetition per gateway on `capacity` is intentional. To measure knees for
the fast gateways, raise the plan (e.g. `STEPS=20`) *and* the generator, since
k6's 8 cores cap out around 7,500-8,000 req/s and would become the bottleneck.
