# Portkey AI Gateway (OSS)

**Image:** `portkeyai/gateway@sha256:97f094d9…` (Portkey AI Gateway OSS
v1.15.2), pinned by digest. Node/Hono, single process, no Portkey cloud
involved.

**Setup:** Portkey OSS resolves the upstream **from client headers**, not from
the body's `model` like the other targets:

- `x-portkey-provider: openai`
- `x-portkey-custom-host: http://fake-llm:9000/v1`

`run.sh` injects these both into the smoke check via `TARGET_SMOKE_HEADERS` and
into k6 via `TARGET_K6_ENV` (which the scenarios read as `EXTRA_HEADERS`). The
frozen upstream host is allowlisted through `TRUSTED_CUSTOM_HOSTS`. This is
provenance, not a result: at the other targets the path is resolved
server-side from the body's `model`.

**Controls available in this build:** routing and provider abstraction. The
OSS build has **no inbound auth**: it does not check a client key, and the
bearer is forwarded as the upstream provider key, which `fake-llm` ignores.
Managed virtual keys, budgets and guardrails are Portkey-cloud features, so
they are recorded as not available or not verified in an OSS self-host.

**Overhead:** no timing header is exposed, so the overhead columns stay empty.
Compare end-to-end rate and latency only.

**Anthropic Messages:** Portkey serves `/v1/messages` with the `anthropic`
provider and forwards the Anthropic body to the client-supplied custom host;
`08-messages-nonstream` sends those provider headers, while the chat scenario
keeps `openai`. The OSS build is a pass-through here, not a format translator.

**Deviations:** measured as a pure OSS self-hosted instance without inbound
auth, with provider and upstream supplied by client headers.
