# Raw run artifacts

The raw data behind the numbers on the site, copied unmodified from each
run directory except for one thing: container and gateway logs are
truncated to their last 400 lines, because a single run can write tens of
megabytes of log lines. Every truncation is recorded in that run's
`TRUNCATED.txt`. The summaries, `meta.json` files and stats are complete.

Each run directory is exactly the layout the harness produces:

```
<run>/report.md            the run's report (median + per repetition)
<run>/figures.json         the same numbers, machine-readable
<run>/rN/summary.json      k6's full summary + the scenario plan
<run>/rN/meta.json         image + digest, commit, host, limits, params
<run>/rN/stats.csv         per-container CPU/memory samples
<run>/rN/k6.log            the generator's output
<run>/rN/gateway.log       the target's own log (tail)
```

## Published runs

- `20261223T151805Z_13-chat-stream-concurrency_agentgateway_capacity_governance` — agentgateway (governance), capacity profile, 2 repetitions, 2026-12-23
- `20261223T155456Z_13-chat-stream-concurrency_agentgateway_capacity_relay` — agentgateway, capacity profile, 2 repetitions, 2026-12-23
- `20261223T151805Z_13-chat-stream-concurrency_bifrost_capacity_governance` — bifrost (governance), capacity profile, 2 repetitions, 2026-12-23
- `20261223T155456Z_13-chat-stream-concurrency_bifrost_capacity_relay` — bifrost, capacity profile, 2 repetitions, 2026-12-23
- `20261223T212056Z_13-chat-stream-concurrency_einfachllm_capacity_governance` — einfachllm, capacity profile, 2 repetitions, 2026-12-23
- `20261223T151805Z_13-chat-stream-concurrency_gomodel_capacity_governance` — gomodel, capacity profile, 2 repetitions, 2026-12-23
- `20261223T155456Z_13-chat-stream-concurrency_gomodel_capacity_relay` — gomodel (relay), capacity profile, 2 repetitions, 2026-12-23
- `20261223T194627Z_13-chat-stream-concurrency_kong_capacity_relay` — kong, capacity profile, 2 repetitions, 2026-12-23
- `20261223T151805Z_13-chat-stream-concurrency_litellm_capacity_governance` — litellm, capacity profile, 2 repetitions, 2026-12-23
- `20261223T155456Z_13-chat-stream-concurrency_litellm_capacity_relay` — litellm (relay), capacity profile, 2 repetitions, 2026-12-23
- `20261223T151805Z_13-chat-stream-concurrency_new-api_capacity_governance` — new-api, capacity profile, 2 repetitions, 2026-12-23
- `20261223T155456Z_13-chat-stream-concurrency_portkey_capacity_relay` — portkey, capacity profile, 2 repetitions, 2026-12-23
- `20261223T162741Z_03-ramp-to-break_agentgateway_capacity_governance` — agentgateway (governance), capacity profile, 2 repetitions, 2026-12-23
- `20261223T181427Z_03-ramp-to-break_agentgateway_capacity_relay` — agentgateway, capacity profile, 2 repetitions, 2026-12-23
- `20261223T162741Z_03-ramp-to-break_bifrost_capacity_governance` — bifrost (governance), capacity profile, 2 repetitions, 2026-12-23
- `20261223T181427Z_03-ramp-to-break_bifrost_capacity_relay` — bifrost, capacity profile, 2 repetitions, 2026-12-23
- `20261223T212056Z_03-ramp-to-break_einfachllm_capacity_governance` — einfachllm, capacity profile, 2 repetitions, 2026-12-23
- `20261223T162741Z_03-ramp-to-break_gomodel_capacity_governance` — gomodel, capacity profile, 2 repetitions, 2026-12-23
- `20261223T181427Z_03-ramp-to-break_gomodel_capacity_relay` — gomodel (relay), capacity profile, 2 repetitions, 2026-12-23
- `20261223T194627Z_03-ramp-to-break_kong_capacity_relay` — kong, capacity profile, 2 repetitions, 2026-12-23
- `20261223T162741Z_03-ramp-to-break_litellm_capacity_governance` — litellm, capacity profile, 2 repetitions, 2026-12-23
- `20261223T181427Z_03-ramp-to-break_litellm_capacity_relay` — litellm (relay), capacity profile, 2 repetitions, 2026-12-23
- `20261223T162741Z_03-ramp-to-break_new-api_capacity_governance` — new-api, capacity profile, 2 repetitions, 2026-12-23
- `20261223T181427Z_03-ramp-to-break_portkey_capacity_relay` — portkey, capacity profile, 2 repetitions, 2026-12-23
- `20261223T162741Z_04-agentic-payloads_agentgateway_capacity_governance` — agentgateway (governance), capacity profile, 2 repetitions, 2026-12-23
- `20261223T181427Z_04-agentic-payloads_agentgateway_capacity_relay` — agentgateway, capacity profile, 2 repetitions, 2026-12-23
- `20261223T162741Z_04-agentic-payloads_bifrost_capacity_governance` — bifrost (governance), capacity profile, 2 repetitions, 2026-12-23
- `20261223T181427Z_04-agentic-payloads_bifrost_capacity_relay` — bifrost, capacity profile, 2 repetitions, 2026-12-23
- `20261223T211507Z_04-agentic-payloads_einfachllm_capacity_governance` — einfachllm, capacity profile, 2 repetitions, 2026-12-23
- `20261223T162741Z_04-agentic-payloads_gomodel_capacity_governance` — gomodel, capacity profile, 2 repetitions, 2026-12-23
- `20261223T181427Z_04-agentic-payloads_gomodel_capacity_relay` — gomodel (relay), capacity profile, 2 repetitions, 2026-12-23
- `20261223T194627Z_04-agentic-payloads_kong_capacity_relay` — kong, capacity profile, 2 repetitions, 2026-12-23
- `20261223T162741Z_04-agentic-payloads_litellm_capacity_governance` — litellm, capacity profile, 2 repetitions, 2026-12-23
- `20261223T181427Z_04-agentic-payloads_litellm_capacity_relay` — litellm (relay), capacity profile, 2 repetitions, 2026-12-23
- `20261223T162741Z_04-agentic-payloads_new-api_capacity_governance` — new-api, capacity profile, 2 repetitions, 2026-12-23
- `20261223T181427Z_04-agentic-payloads_portkey_capacity_relay` — portkey, capacity profile, 2 repetitions, 2026-12-23
- `20261223T162741Z_12-failover-chaos_agentgateway_capacity_governance` — agentgateway (governance), capacity profile, 2 repetitions, 2026-12-23
- `20261223T181427Z_12-failover-chaos_agentgateway_capacity_relay` — agentgateway, capacity profile, 2 repetitions, 2026-12-23
- `20261223T162741Z_12-failover-chaos_bifrost_capacity_governance` — bifrost (governance), capacity profile, 2 repetitions, 2026-12-23
- `20261223T181427Z_12-failover-chaos_bifrost_capacity_relay` — bifrost, capacity profile, 2 repetitions, 2026-12-23
- `20261223T212056Z_12-failover-chaos_einfachllm_capacity_governance` — einfachllm, capacity profile, 2 repetitions, 2026-12-23
- `20261223T162741Z_12-failover-chaos_gomodel_capacity_governance` — gomodel, capacity profile, 2 repetitions, 2026-12-23
- `20261223T181427Z_12-failover-chaos_gomodel_capacity_relay` — gomodel (relay), capacity profile, 2 repetitions, 2026-12-23
- `20261223T162741Z_12-failover-chaos_litellm_capacity_governance` — litellm, capacity profile, 2 repetitions, 2026-12-23
- `20261223T181427Z_12-failover-chaos_litellm_capacity_relay` — litellm (relay), capacity profile, 2 repetitions, 2026-12-23
- `20261223T162741Z_12-failover-chaos_new-api_capacity_governance` — new-api, capacity profile, 2 repetitions, 2026-12-23
- `20261223T181427Z_12-failover-chaos_portkey_capacity_relay` — portkey, capacity profile, 2 repetitions, 2026-12-23
- `20261223T223629Z_17-messages-stream-concurrency_agentgateway_capacity_governance` — agentgateway (governance), capacity profile, 2 repetitions, 2026-12-23
- `20261223T231511Z_17-messages-stream-concurrency_agentgateway_capacity_relay` — agentgateway, capacity profile, 2 repetitions, 2026-12-23
- `20261223T223629Z_17-messages-stream-concurrency_bifrost_capacity_governance` — bifrost (governance), capacity profile, 2 repetitions, 2026-12-23
- `20261223T231511Z_17-messages-stream-concurrency_bifrost_capacity_relay` — bifrost, capacity profile, 2 repetitions, 2026-12-23
- `20261223T223629Z_17-messages-stream-concurrency_einfachllm_capacity_governance` — einfachllm, capacity profile, 2 repetitions, 2026-12-23
- `20261223T223629Z_17-messages-stream-concurrency_gomodel_capacity_governance` — gomodel, capacity profile, 2 repetitions, 2026-12-23
- `20261223T231511Z_17-messages-stream-concurrency_gomodel_capacity_relay` — gomodel (relay), capacity profile, 2 repetitions, 2026-12-23
- `20261223T231511Z_17-messages-stream-concurrency_kong_capacity_relay` — kong, capacity profile, 2 repetitions, 2026-12-23
- `20261223T223629Z_17-messages-stream-concurrency_litellm_capacity_governance` — litellm, capacity profile, 2 repetitions, 2026-12-23
- `20261223T223629Z_17-messages-stream-concurrency_new-api_capacity_governance` — new-api, capacity profile, 2 repetitions, 2026-12-23
- `20261223T231511Z_17-messages-stream-concurrency_portkey_capacity_relay` — portkey, capacity profile, 2 repetitions, 2026-12-23
- `20261223T181427Z_00-baseline-fake_baseline_capacity` — baseline, capacity profile, 2 repetitions, 2026-12-23
- `20261224T072801Z_13-chat-stream-concurrency_baseline_capacity` — baseline, capacity profile, 2 repetitions, 2026-12-24
- `20261224T073304Z_17-messages-stream-concurrency_baseline_capacity` — baseline, capacity profile, 2 repetitions, 2026-12-24
