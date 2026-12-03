# einfachllm

**Image:** `ghcr.io/einfachllm/einfachllm@sha256:e09480c3…` (v0.3.0), single
process, Postgres behind it. The gateway migrates and seeds on boot; a key is
minted with `POST /admin/keys` against the target's master key.

**Setup:** `config/einfachllm.yaml` seeds an organization, a team and a service
user, maps every rig model onto `fake-llm`, and fixes the prices used for cost
accounting. The load balancer (nginx) owns the published port and a Redis
service backs exact cross-pod rate-limit counters, so `--replicas N` measures
the path a real client takes.

**Controls available in this build:** per-key model allowlists, regional
ceiling (`allow_non_eu`), rpm/tpm/successful-rpm rate policies (Redis, exact
across pods), money budgets on org/team/member/model/alias/provider, and input
guardrails (regex, presidio or lakera). **None is enabled for scenario 01** —
a relay run must measure the relay, not a limit.

**Overhead:** `Server-Timing: gateway` (arrival until the upstream request is
sent) and `upstream` (time to first byte) are exposed; only this target's
reports carry those columns.

**Anthropic Messages:** the gateway serves `/v1/messages` natively and
translates it to the configured OpenAI upstream; `08-messages-nonstream`
measures that path separately from OpenAI chat.
