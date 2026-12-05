# Bifrost

**Image:** `maximhq/bifrost@sha256:5d36913f…` (Bifrost OSS v2.7.0), pinned by
index digest. One Go process behind the rig's fake upstream.

**Setup:** Unlike the Portkey OSS build, Bifrost authenticates inbound traffic:
the load carries the virtual key from `config.json`, and a request without it
gets 401. Governance — and with it auth — needs a config store, so this is not
file-only mode. `config.json` seeds a SQLite store under `/tmp` inside the
container, dropped with the container on every fresh run; `/app/data` is
mounted read-only. Request logging is off, so the request path writes no
database row (verified: `config.db` is unchanged after 500 requests).

The virtual key is pinned to the `openai` provider, which is also what lets the
rig's bare model names resolve; Bifrost otherwise wants `provider/model`. The
provider key lists the six fake models because Bifrost builds its model catalog
from the upstream's `/v1/models`, and the fake serves only four profiles —
`fake-limited` and `fake-failover` fall back to the default profile upstream
but must be listed to resolve.

**Controls available in this build:** virtual-key auth (enforced on inference),
and a config store that governance features build on. **None of the optional
governance controls is enabled for scenario 01** — a relay run measures the
relay, not a policy.

**Overhead:** `/metrics` is behind dashboard auth (it answers 403 until a
`setup_token` and an admin account exist), and there is no overhead header, so
no timing column is recorded. Compare end-to-end rate and latency only.

**Anthropic Messages:** Bifrost v2.7.0 exposes Anthropic passthrough at
`/anthropic_passthrough/v1/messages` (the newer `/anthropic/v1/messages` path
is not in this image). The config declares a second provider, `anthropic`,
pointing at the same fake upstream, and a second virtual key pinned to it;
`08-messages-nonstream` uses that key and path. Bifrost relays the Anthropic
body unchanged, so this is pass-through rather than translation.

**Tiers (`--mode relay|governance`):**
- **`relay` (default):** `config.json` with SQLite config store (`/tmp/config.db`)
  and `enable_logging: false` / `logs_store.enabled: false` (zero DB writes on
  the request path).
- **`governance`:** `config-governance.json` backed by the rig's Postgres for
  both `config_store` and `logs_store`, with `enable_logging: true` and
  `disable_content_logging: true` (metadata only, matching the other governance
  targets).
