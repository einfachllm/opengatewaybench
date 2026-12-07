# LiteLLM

**Image:** `litellm/litellm@sha256:7e26f198…` (v1.112.0), the standalone proxy
from Docker Hub, single process. Virtual keys need Postgres, so the target
shares the rig's Postgres; a `migrations` service runs Prisma before the proxy
starts.

**Setup:** `config.yaml` maps every rig model onto `fake-llm` with
`LITELLM_LOCAL_MODEL_COST_MAP` set, so no cost map is fetched at startup or
per call. Keys are minted with `POST /key/generate`.

**Controls available in this build:** virtual-key budgets and `rpm`/`tpm`
limits (Postgres), and guardrails as `pre_call` hooks; in the OSS build a
guardrail is global (key-level `guardrails` answers 403 without a license).
**None is enabled for either scenario.** At the offered 200 req/s this proxy
saturates its core and queues, so the run needs the generator's 2 GiB
(`K6_MEM` in the profile): with 1 GiB k6 itself is OOM-killed before it can
write a summary. The gateway's numbers do not depend on the generator's memory.
Both the chat and the Messages run land at roughly 44-47 req/s with ~27-29%
failed requests and the gateway pinned at 100% of its core; the Anthropic
bridge is slightly slower, but the single process, not the request shape, is
the limit.

**Limits differ from the profile:** the proxy runs with 5 GiB
(`LITELLM_MEM`), not the profile's 512 MiB gateway budget - a Python proxy does
not fit the relay profile. `./run.sh check` validates that 5 GiB cap against
host RAM (`TARGET_MEM_VAR`), and `meta.json` records the limits Docker actually
applied; read the applied values rather than the profile default.

**Overhead:** `x-litellm-overhead-duration-ms` measures all processing outside
the provider call — a different metric from einfachllm's `Server-Timing`. The
report names it per target; compare end-to-end latency and rate.

**`/v1/messages` routing:** LiteLLM's default is the OpenAI Responses API,
which fake-llm does not implement. `config.yaml` therefore enables the
documented `use_chat_completions_url_for_anthropic_messages` bridge, so the
Anthropic-format request is translated to the same `/chat/completions` upstream
every other target uses. The cross-target `08-messages-nonstream` scenario
measures that path; it is a separate result from the OpenAI chat scenario, not
a replacement for it.

## Rust fast path (v1.112.0)

`LITELLM_RUST_FIRST=true` (the default here) puts the `litellm-gateway` Rust
binary in front of Python on the same port. Every response carries
`x-litellm-gateway: rust` or `x-litellm-gateway: python; reason=…`, which names
what served it and why.

What the Rust path admits in v1.112.0, verified against the pinned image:

- only `POST /v1/messages`, for a **Claude deployment on Anthropic** (Bedrock,
  Vertex AI and Azure AI follow in 1.113);
- only when `general_settings.master_key` is declared **in the config file** —
  the env var alone is refused with `reason=credential`;
- only when nothing in the config is a setting Rust does not honour. Each of
  these alone sends the whole config back to Python with `reason=settings`:
  `use_chat_completions_url_for_anthropic_messages`, `model_info.mode`,
  `disable_budget_reservation: true`, `disable_spend_logs`,
  `disable_error_logs`, and any non-Claude entry in `model_list` (a non-Claude
  model at request time is `reason=model`).

Everything else is forwarded to Python unchanged: `/v1/chat/completions`
(`reason=route`) and any non-Claude deployment on Messages (`reason=model`).

**Consequence for the tiers.** Rust needs spend logging on, and the relay tier
needs it off (`disable_spend_logs: true`), so the two are mutually exclusive:
**litellm's Messages path is governance-only.** `TARGET_SCENARIO_MODES=( 'messages:governance' )`
enforces it — a relay campaign skips litellm for 08/09, and a direct
`run ... -m relay` refuses, rather than reporting a tier it cannot honour.

**Config split.** The chat scenarios (01/02/04) keep `config.yaml` /
`config-relay.yaml` and stay on Python, so their numbers remain comparable with
the Dec 5 run. Scenarios 08/09 mount `config-rust-messages.yaml` (Claude-only,
all model names mapped onto `anthropic/…`, spend logging on) and are served in
Rust. `run_once` switches the mounted file for a `*messages*` scenario only and
restores it afterwards.

Measured on the fake, pinned digest, `/v1/messages`, 32 concurrent clients,
600 requests: **p50 6.2 ms / p99 14.3 ms** including the fake's own time.
