# Kong Gateway OSS

**Image:** `kong@sha256:e9b87ddd0e60…` (Kong Gateway OSS 3.9.5), pinned by
digest. Kong OSS 3.9.5 is the last open-source release (EOL 2025-12-12).

**Setup:** DB-less declarative config (`kong.yaml`), so there is no Kong
database; the rig's Postgres still starts for the other targets but this one
does not use it. The `ai-proxy` plugin runs in **preserve** mode: the request
body is passed to the deterministic fake LLM unchanged, so every smoke model
works and the measurement is Kong's proxy overhead, not format translation.
`model.name` is intentionally absent — with an explicit `upstream_url` the
plugin would otherwise reject the other four smoke-model names with 400.

Keys are a static HS256 JWT minted by `target.sh` with the Python standard
library and verified by Kong's `jwt` plugin, which reads
`Authorization: Bearer <token>` — exactly what the k6 scenarios send.

**Controls available in this build:** the core routing, auth (`jwt`) and rate
limiting plugins of Kong OSS, and `ai-proxy` in preserve mode. **AI Proxy
Advanced is Enterprise-only**, and Kong AI Gateway 2.x is Konnect-only, so
neither is available here. There is no managed virtual-key/budget feature in
this build; a key is a JWT, not a tenant object. **No policy is enabled for
scenario 01.**

**Overhead:** Kong OSS exposes neither `Server-Timing` nor a timing header, so
the overhead columns stay empty. Compare end-to-end rate and latency only.

**Anthropic Messages:** Kong OSS 3.9 has no client-side Anthropic Messages
route, so `08-messages-nonstream` goes through a dedicated `/v1/messages`
route with `ai-proxy` in **preserve** mode. The Anthropic body is relayed
unchanged to the fake upstream; Kong is not translating it to OpenAI. Kong AI
Gateway 2.x, which can translate, is Konnect-only.

**Deviations:** measured as plain OSS proxying with `ai-proxy` in preserve
mode, not as Kong AI Gateway 2.x.
