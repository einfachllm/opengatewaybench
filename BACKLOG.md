# Backlog

The state of the benchmark, so the next run is planned from a file and not from
memory. `CHANGELOG.md` records what changed; this file records what is measured,
what is stale, and what is still open.

Legend: **done** = 3 repetitions on the pinned digest, publishable.
**partial** = fewer than 3 reps, or one target/profile only.
**stale** = measured on an older target version. **never** = no run exists.
**invalid** = only local-build runs (refused by `publish.py`).

## Published set (decided 2026-12-23)

`00`, `03`, `04`, `12`, `13` on `capacity`, 2 repetitions per gateway/tier, on
the pins below. First full campaign: done 2026-12-23 and published. The tables that follow
describe the older, wider set and are kept for history; "done = 3 repetitions"
applies to them only.

## Tests we no longer publish

These stay runnable via `./run.sh run <id>`; `publish` skips them. `01`/`02` are
fixed-rate chat, superseded by the ramps. `08`..`11` check that a dialect works
rather than how fast it is. `05` is for release candidates.

- **`01-chat-nonstream` / `02-chat-stream`**: OpenAI chat at a fixed rate,
  non-streamed and SSE streamed.
- **`05-soak`**: 1-hour constant-rate endurance test split into `SLICES` hold
  windows to surface memory leaks, connection-pool exhaustion, and DB bloat.
- **`06-multi-tenant`**: Zipf-skewed (`s=1.1`) virtual-key pool (200 distinct
  keys minted via `target_mint_keys`) plus post-run **Postgres token-accounting
  reconciliation** against `fake-llm /stats` ground truth (`accounting_loss_rate`).
- **`07-rate-limits`**: Drives 3,000 req/min against a 600 req/min model ceiling
  (`fake-limited`), measuring HTTP 429 enforcement accuracy and multi-replica
  quota overshoot (`quota_overshoot_pct`).
- **`08-messages-nonstream` / `09-messages-stream`**: Anthropic
  `POST /v1/messages` (non-streamed and SSE streamed), badging whether each
  target `translated` to OpenAI or `passthrough`-relayed Anthropic payloads.
- **`10-responses-nonstream` / `11-responses-stream`**: OpenAI
  `POST /v1/responses` (non-streamed and semantic SSE events).
- **`14-budget-limits`** (einfachllm only): a model carrying **both** a money
  budget and an rpm ceiling is driven just above the cap, so the 429s are
  classified by `error.type` — `insufficient_quota` (budget) vs
  `rate_limit_exceeded` (rpm) — proving which ceiling wins and that neither
  leaks.
- **`15-team-budget`** (einfachllm only): many keys in **one team** share a
  lifetime budget; high-churn (`fake-fast`) or deep-concurrency
  (`fake-realistic`) load measures **overspend** (served × cost vs the ceiling)
  — locally and with `--replicas N`, where the Postgres spend ledger must hold
  across pods.
- **`16-sink-capacity`** (einfachllm only): steps the arrival rate and, from the
  per-second per-replica `/metrics` sink series (queue depth, dropped), reports
  the rate at which the async usage sink starts to fall behind (`queue_depth`
  climbing) versus dropping rows — separating a throughput backlog from data
  loss.

## Scenarios

Core (`scenarios/00..04`), `small` profile, 3 reps, all targets:

| id | state | notes |
|---|---|---|
| `00-baseline-fake` | done | floor for net latency; refresh whenever the core set is re-run |
| `01-chat-nonstream` | in progress | 3-rep v0.4.0 runs exist for the 2026-12-05 set; a fresh campaign is running |
| `02-chat-stream` | in progress | same |
| `03-ramp-to-break` | stale | the published `capacity` set (Dec 5-9) has 1 rep per gateway/tier on the old pins; a 20-step campaign (500..19,500 req/s) on the new pins was stopped on 2026-12-23 after 1 relay rep each for bifrost, agentgateway, portkey and gomodel; the rest is open. On `small` the 2 GiB k6 generator is OOM-killed (exit 137) by a target that queues (portkey). Do not read `small` `03` as the ramp number; see the open issue below |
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
| `einfachllm` | v0.5.1 `0fbc9c91…` | **stale**, core measured on v0.4.0; extended 14..16 partial. Multi-pod 15/16 measure v0.4.0's sink lag (see `results/BUG-usage-sink-deadlock.md`), not the post-release fixes |
| `litellm` | v1.115.0 `985c86ad…` | **stale**, core measured on v1.112.0, relay cells with spend logs on by mistake; needs 5 GiB, restored after PR #25. `LITELLM_RUST_FIRST=true` serves Messages (08/09) in Rust from a Claude-only config; chat (01/02/04) stays on Python |
| `bifrost` | v2.9.2 `1d0a243b…` | **stale**, core measured on v2.7.0 |
| `kong` | 3.9.5 `f39e2df1…` | **stale**, core measured on the previous image build; EOL 2025-12-12 |
| `new-api` | v1.0.0-rc.53 | **stale**, core measured on rc.52 (governance only) |
| `portkey` | v1.15.2 `97f094d9…` | core done (relay only) |
| `gomodel` | v0.2.14 `c9117cf5…` | **stale**, core measured on v0.2.9 |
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
- **`03-ramp-to-break` needs the big generator.** It must use
  `-p capacity` (8 GiB k6, 8 cores): the `small` profile's 2 GiB generator is
  OOM-killed (exit 137) by a queuing target (portkey). The ~544 req/s that
  `small` reports is the average over the whole 100..1,000 ramp, not a cap: the
  fast gateways delivered the full 1,000 req/s at the top step. Their p99 still
  climbs to 25-112 ms there while average k6, gateway and fake-llm CPU all stay
  below their quotas; the cause is not established. `01/02/04` are fine on `small`.
- **The `small` `03` cell is still on the site** (nine gateway/tier runs),
  although it should not be read as the ramp number. Decide: remove or caveat.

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
req/s). Even there, agentgateway and gomodel (both tiers), einfachllm
(governance), and bifrost and kong (relay) sustain the full 7,500 with p99
< 25 ms, so their knee is above the plan ceiling — `site/results.md` shows a
"Knee not reached" caveat for them. kong is close to it (p99 24.5 ms at 7,500).
bifrost in governance breaks inside the plan: 5,500 passes, 6,500 misses with
p99 25.4 ms. new-api (best 500) and portkey (best 1,500) also break inside it,
and litellm misses the SLO at the first step in both tiers.

One repetition per gateway on `capacity` is intentional. To measure knees for
the fast gateways, raise the plan (e.g. `STEPS=20`). The generator had headroom
at 7,500 req/s: k6 averaged 209-413% of its 800% CPU quota there across the
gateways that held the rate. Its real ceiling is unmeasured, so check k6 CPU in
`stats.csv` before reading a higher knee as the gateway's.
