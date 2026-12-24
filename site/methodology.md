---
title: Methodology
---

# Methodology

## The tests

| id | test | load | limit |
|---|---|---|---|
| `13` | Streaming | 500 to 6,500 open streams | p99 ≤ 3 s |
| `17` | Streaming, Anthropic Messages | 500 to 6,500 open streams | p99 ≤ 3 s |
| `03` | Ramp: small requests | 500 to 25,000 req/s | p99 ≤ 25 ms |
| `04` | Agentic: 64 KB, 24 tools | 500 to 10,000 req/s | p99 ≤ 50 ms |
| `12` | Failover: main model fails 20% of requests | 500 req/s | none |

- At most 1% of requests may fail, except in `12`. In `03` and `04` a gateway must also reach 95% of the requested rate.
- A ramp stops two levels after the first failed one.
- `13` and `17` also run without a gateway, to show how much delay a gateway adds.

## Governance and relay

- **Governance:** the gateway writes a usage record to Postgres for every request. Prompts and answers are not stored.
- **Relay:** the gateway writes nothing per request.

A gateway that supports both is measured in both.

## Setup

- One machine. Each gateway gets 4 CPU cores and 5 GB of RAM, Postgres 2 cores.
- The model is simulated, so results show the gateway, not a real provider.
- Every test runs twice, each time with fresh containers and an empty database.
- [k6](https://k6.io) creates the load on its own cores.

**Differences between gateways**

- einfachllm also starts a small Redis container for rate limits. Rate limits are off in these tests, and Redis stayed below 2% of one core.
- GoModel writes two rows per request, the others one.
- Portkey's open-source version does not check API keys.

## Rules

1. Every gateway is a published image, pinned by digest.
2. Every gateway is set up as its own docs recommend.
3. Every gateway gets the same requests, load and limits.
4. We make einfachllm, one of the tested gateways. The same rules apply to it.

## More

- [All settings per gateway](https://github.com/einfachllm/opengatewaybench/blob/main/METHODOLOGY.md)
- [Send us your results](https://github.com/einfachllm/opengatewaybench/blob/main/CONTRIBUTING.md)
- [Add a gateway](https://github.com/einfachllm/opengatewaybench#readme)
