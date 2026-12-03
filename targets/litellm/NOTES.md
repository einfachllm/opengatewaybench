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
