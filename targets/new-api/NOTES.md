# New API

**Image:** `calciumion/new-api@sha256:23e75ce025da…` (New API v1.0.0-rc.53),
pinned by digest. One Go process with its own user/channel/token store.

**Setup:** New API has no config file: a fresh database needs one OpenAI-type
channel pointing at `fake-llm` and one user token. Both are created by
`target_mint_key` through the Admin API after the gateway is up (it runs before
the smoke check): setup via `/api/setup`, then a channel and a token. Every
repetition starts from a fresh volume, so the seed happens on a clean database.

**Controls available in this build:** virtual keys/tokens, per-channel routing,
and quota accounting. **None of the policy controls is enabled for scenario
01** — a relay run measures the relay, not a limit.

**Deviations — recorded because they are test preconditions, not product
features:**

- The **default global API rate limit (360 requests / 180 s per IP) is
  disabled**: left on, it would cap a 200 req/s run at ~2 req/s and the result
  would describe the limit, not the relay.
- **SQLite is swapped for Postgres**: SQLite serialised the consume logs and
  capped the run near 80 req/s.
- The **root wallet is raised by SQL**: otherwise the run produced ~64% 4xx
  responses with "Insufficient user quota".
- Upstream model metadata syncing is disabled to keep the run hermetic.

**Overhead:** no timing header is exposed, so the overhead columns stay empty.
Compare end-to-end rate and latency only.

**Anthropic Messages:** New API accepts `/v1/messages` and converts it to the
OpenAI-type channel above; `08-messages-nonstream` measures that path.

**Request logging:** this build writes about four stdout lines per request and
has no setting to turn that off, unlike the other targets. Its numbers include
that cost.
