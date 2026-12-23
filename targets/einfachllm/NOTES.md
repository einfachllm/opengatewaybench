# einfachllm

**Image:** `ghcr.io/einfachllm/einfachllm@sha256:0fbc9c91…` (v0.5.1), single
process, Postgres behind it. The gateway migrates and seeds on boot; a key is
minted with `POST /admin/keys` against the target's master key.

**Setup:** `config/einfachllm.yaml` seeds an organization, a team and a service
user, maps every rig model onto `fake-llm`, and fixes the prices used for cost
accounting. The load balancer (nginx) owns the published port and a Redis
service backs exact cross-pod rate-limit counters, so `--replicas N` measures
the path a real client takes.

**Controls available in this build:** per-key model allowlists, regional
ceiling (`allow_non_eu`), rpm/tpm/successful-rpm rate policies (Redis, exact
across pods), money budgets on org/team/member/model/alias/provider, input
guardrails (regex, presidio or lakera), and an opt-in exact-match response
cache (`cache_policy` on a team/key; `x-einfachllm-cache` and
`einfachllm_response_cache_total{result}` report hit/miss). **None is enabled
for scenario 01** — a relay run must measure the relay, not a limit. Do not
attach a cache policy to the load-test team: the fixed lorem prompt would make
every request a hit; a cache scenario would need its own keys.

**Version pin:** v0.5.1 is `ghcr.io/einfachllm/einfachllm@sha256:0fbc9c91…`.
It fixes allocator contention on requests with many tools, which capped v0.5.0
at about 4,150 req/s in scenario 04.
The previous pin, v0.4.0 (`8cfb0bc3…`), lacked the spend-ledger/sink fixes
`b3efa5d`, `63e9848` and `8ce8a1a`. Those hashes share no history with the
v0.4.1 and v0.5.0 tags on GitHub, so whether v0.5.0 and later contain the fixes is
**not verified**; re-run 15/16 before saying the sink lag is gone.

**Overhead:** `Server-Timing: gateway` (arrival until the upstream request is
sent) and `upstream` (time to first byte) are exposed; only this target's
reports carry those columns.

**Anthropic Messages:** the gateway serves `/v1/messages` natively and
translates it to the configured OpenAI upstream; `08-messages-nonstream`
measures that path separately from OpenAI chat.
