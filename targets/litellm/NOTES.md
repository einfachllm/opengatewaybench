# LiteLLM

**Image:** `litellm/litellm@sha256:ce00096d…` (v1.111.0), the standalone proxy
from Docker Hub, single process. Virtual keys need Postgres, so the target
shares the rig's Postgres; a `migrations` service runs Prisma before the proxy
starts.

**Setup:** `config.yaml` maps every rig model onto `fake-llm` with
`LITELLM_LOCAL_MODEL_COST_MAP` set, so no cost map is fetched at startup or
per call. Keys are minted with `POST /key/generate`.

**Controls available in this build:** virtual-key budgets and `rpm`/`tpm`
limits (Postgres), and guardrails as `pre_call` hooks; in the OSS build a
guardrail is global (key-level `guardrails` answers 403 without a license).
**None is enabled for scenario 01.** At the offered 200 req/s this proxy
saturates its core and queues, so the run needs the generator's 2 GiB
(`K6_MEM` in the profile): with 1 GiB k6 itself is OOM-killed before it can
write a summary. The gateway's numbers do not depend on the generator's memory.

**Limits differ from the profile:** the proxy runs with 5 GiB
(`LITELLM_MEM`), not the profile's 512 MiB gateway budget - a Python proxy does
not fit the relay profile. `meta.json` records the limits Docker actually
applied, and the profile's memory pre-check counts the smaller budget, so read
the applied values rather than the requested ones.

**Overhead:** `x-litellm-overhead-duration-ms` measures all processing outside
the provider call — a different metric from einfachllm's `Server-Timing`. The
report names it per target; compare end-to-end latency and rate.
