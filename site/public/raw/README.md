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

- `20261209T094500Z_03-ramp-to-break_litellm_large_relay` — litellm (relay), large profile, 3 repetitions, 2026-12-09
- `20261209T094500Z_03-ramp-to-break_litellm_large_governance` — litellm, large profile, 3 repetitions, 2026-12-09
- `20261209T094500Z_03-ramp-to-break_einfachllm_large_governance` — einfachllm, large profile, 3 repetitions, 2026-12-09
- `20261208T204249Z_03-ramp-to-break_agentgateway_large_relay` — agentgateway, large profile, 3 repetitions, 2026-12-08
- `20261208T204249Z_03-ramp-to-break_bifrost_large_relay` — bifrost, large profile, 3 repetitions, 2026-12-08
- `20261208T204249Z_03-ramp-to-break_gomodel_large_relay` — gomodel (relay), large profile, 3 repetitions, 2026-12-08
- `20261208T204249Z_03-ramp-to-break_kong_large_relay` — kong, large profile, 3 repetitions, 2026-12-08
- `20261208T204249Z_03-ramp-to-break_portkey_large_relay` — portkey, large profile, 3 repetitions, 2026-12-08
- `20261208T234658Z_03-ramp-to-break_agentgateway_large_governance` — agentgateway (governance), large profile, 3 repetitions, 2026-12-09
- `20261208T234658Z_03-ramp-to-break_bifrost_large_governance` — bifrost (governance), large profile, 3 repetitions, 2026-12-09
- `20261208T234658Z_03-ramp-to-break_gomodel_large_governance` — gomodel, large profile, 3 repetitions, 2026-12-09
- `20261208T234658Z_03-ramp-to-break_new-api_large_governance` — new-api, large profile, 3 repetitions, 2026-12-08
- `20261203T092942Z_08-messages-nonstream_einfachllm_small` — einfachllm, small profile, 3 repetitions, 2026-12-03
- `20261203T093924Z_08-messages-nonstream_litellm_small` — litellm, small profile, 3 repetitions, 2026-12-03
- `20261203T095246Z_08-messages-nonstream_bifrost_small` — bifrost, small profile, 3 repetitions, 2026-12-03
- `20261203T100306Z_08-messages-nonstream_kong_small` — kong, small profile, 3 repetitions, 2026-12-03
- `20261203T101200Z_08-messages-nonstream_new-api_small` — new-api, small profile, 3 repetitions, 2026-12-03
- `20261203T102036Z_08-messages-nonstream_portkey_small` — portkey, small profile, 3 repetitions, 2026-12-03
- `20261205T145123Z_08-messages-nonstream_gomodel_small_governance` — gomodel, small profile, 3 repetitions, 2026-12-05
- `20261205T232619Z_03-ramp-to-break_bifrost_capacity_relay` — bifrost, capacity profile, 1 repetitions, 2026-12-05
- `20261205T232619Z_03-ramp-to-break_gomodel_capacity_relay` — gomodel (relay), capacity profile, 1 repetitions, 2026-12-05
- `20261205T232619Z_03-ramp-to-break_kong_capacity_relay` — kong, capacity profile, 1 repetitions, 2026-12-05
- `20261205T232619Z_03-ramp-to-break_portkey_capacity_relay` — portkey, capacity profile, 1 repetitions, 2026-12-05
- `20261205T235601Z_03-ramp-to-break_bifrost_capacity_governance` — bifrost (governance), capacity profile, 1 repetitions, 2026-12-06
- `20261205T235601Z_03-ramp-to-break_einfachllm_capacity_governance` — einfachllm, capacity profile, 1 repetitions, 2026-12-05
- `20261205T235601Z_03-ramp-to-break_gomodel_capacity_governance` — gomodel, capacity profile, 1 repetitions, 2026-12-06
- `20261205T235601Z_03-ramp-to-break_litellm_capacity_governance` — litellm, capacity profile, 1 repetitions, 2026-12-06
- `20261205T235601Z_03-ramp-to-break_new-api_capacity_governance` — new-api, capacity profile, 1 repetitions, 2026-12-06
- `20261207T122315Z_03-ramp-to-break_bifrost_small_relay` — bifrost, small profile, 2 repetitions, 2026-12-07
- `20261207T154233Z_03-ramp-to-break_agentgateway_small_relay` — agentgateway, small profile, 3 repetitions, 2026-12-07
- `20261207T154233Z_03-ramp-to-break_gomodel_small_relay` — gomodel (relay), small profile, 3 repetitions, 2026-12-07
- `20261207T154233Z_03-ramp-to-break_kong_small_relay` — kong, small profile, 3 repetitions, 2026-12-07
- `20261207T154233Z_03-ramp-to-break_litellm_small_relay` — litellm (relay), small profile, 3 repetitions, 2026-12-07
- `20261207T221525Z_03-ramp-to-break_agentgateway_small_governance` — agentgateway (governance), small profile, 3 repetitions, 2026-12-07
- `20261207T221525Z_03-ramp-to-break_gomodel_small_governance` — gomodel, small profile, 3 repetitions, 2026-12-08
- `20261207T221525Z_03-ramp-to-break_litellm_small_governance` — litellm, small profile, 3 repetitions, 2026-12-07
- `20261207T221525Z_03-ramp-to-break_new-api_small_governance` — new-api, small profile, 3 repetitions, 2026-12-07
- `20261207T154233Z_01-chat-nonstream_agentgateway_small_relay` — agentgateway, small profile, 3 repetitions, 2026-12-07
- `20261207T154233Z_01-chat-nonstream_bifrost_small_relay` — bifrost, small profile, 3 repetitions, 2026-12-07
- `20261207T154233Z_01-chat-nonstream_gomodel_small_relay` — gomodel (relay), small profile, 3 repetitions, 2026-12-07
- `20261207T154233Z_01-chat-nonstream_kong_small_relay` — kong, small profile, 3 repetitions, 2026-12-07
- `20261207T154233Z_01-chat-nonstream_litellm_small_relay` — litellm (relay), small profile, 3 repetitions, 2026-12-07
- `20261207T154233Z_01-chat-nonstream_portkey_small_relay` — portkey, small profile, 3 repetitions, 2026-12-07
- `20261207T221525Z_01-chat-nonstream_agentgateway_small_governance` — agentgateway (governance), small profile, 3 repetitions, 2026-12-07
- `20261207T221525Z_01-chat-nonstream_bifrost_small_governance` — bifrost (governance), small profile, 3 repetitions, 2026-12-07
- `20261207T221525Z_01-chat-nonstream_gomodel_small_governance` — gomodel, small profile, 3 repetitions, 2026-12-07
- `20261207T221525Z_01-chat-nonstream_litellm_small_governance` — litellm, small profile, 3 repetitions, 2026-12-07
- `20261207T221525Z_01-chat-nonstream_new-api_small_governance` — new-api, small profile, 3 repetitions, 2026-12-07
- `20261208T104215Z_01-chat-nonstream_einfachllm_small_governance` — einfachllm, small profile, 3 repetitions, 2026-12-08
- `20261207T154233Z_02-chat-stream_agentgateway_small_relay` — agentgateway, small profile, 3 repetitions, 2026-12-07
- `20261207T154233Z_02-chat-stream_bifrost_small_relay` — bifrost, small profile, 3 repetitions, 2026-12-07
- `20261207T154233Z_02-chat-stream_gomodel_small_relay` — gomodel (relay), small profile, 3 repetitions, 2026-12-07
- `20261207T154233Z_02-chat-stream_kong_small_relay` — kong, small profile, 3 repetitions, 2026-12-07
- `20261207T154233Z_02-chat-stream_litellm_small_relay` — litellm (relay), small profile, 3 repetitions, 2026-12-07
- `20261207T154233Z_02-chat-stream_portkey_small_relay` — portkey, small profile, 3 repetitions, 2026-12-07
- `20261207T221525Z_02-chat-stream_agentgateway_small_governance` — agentgateway (governance), small profile, 3 repetitions, 2026-12-07
- `20261207T221525Z_02-chat-stream_bifrost_small_governance` — bifrost (governance), small profile, 3 repetitions, 2026-12-07
- `20261207T221525Z_02-chat-stream_gomodel_small_governance` — gomodel, small profile, 3 repetitions, 2026-12-07
- `20261207T221525Z_02-chat-stream_litellm_small_governance` — litellm, small profile, 3 repetitions, 2026-12-07
- `20261207T221525Z_02-chat-stream_new-api_small_governance` — new-api, small profile, 3 repetitions, 2026-12-07
- `20261208T104215Z_02-chat-stream_einfachllm_small_governance` — einfachllm, small profile, 3 repetitions, 2026-12-08
- `20261207T154233Z_04-agentic-payloads_agentgateway_small_relay` — agentgateway, small profile, 3 repetitions, 2026-12-07
- `20261207T154233Z_04-agentic-payloads_bifrost_small_relay` — bifrost, small profile, 3 repetitions, 2026-12-07
- `20261207T154233Z_04-agentic-payloads_gomodel_small_relay` — gomodel (relay), small profile, 3 repetitions, 2026-12-07
- `20261207T154233Z_04-agentic-payloads_kong_small_relay` — kong, small profile, 3 repetitions, 2026-12-07
- `20261207T154233Z_04-agentic-payloads_litellm_small_relay` — litellm (relay), small profile, 3 repetitions, 2026-12-07
- `20261207T154233Z_04-agentic-payloads_portkey_small_relay` — portkey, small profile, 3 repetitions, 2026-12-07
- `20261207T221525Z_04-agentic-payloads_agentgateway_small_governance` — agentgateway (governance), small profile, 3 repetitions, 2026-12-07
- `20261207T221525Z_04-agentic-payloads_bifrost_small_governance` — bifrost (governance), small profile, 3 repetitions, 2026-12-07
- `20261207T221525Z_04-agentic-payloads_gomodel_small_governance` — gomodel, small profile, 3 repetitions, 2026-12-08
- `20261207T221525Z_04-agentic-payloads_litellm_small_governance` — litellm, small profile, 3 repetitions, 2026-12-07
- `20261207T221525Z_04-agentic-payloads_new-api_small_governance` — new-api, small profile, 3 repetitions, 2026-12-07
- `20261208T104215Z_04-agentic-payloads_einfachllm_small_governance` — einfachllm, small profile, 3 repetitions, 2026-12-08
- `20261208T114840Z_10-responses-nonstream_agentgateway_small_governance` — agentgateway (governance), small profile, 3 repetitions, 2026-12-08
- `20261208T114840Z_10-responses-nonstream_bifrost_small_governance` — bifrost (governance), small profile, 3 repetitions, 2026-12-08
- `20261208T114840Z_10-responses-nonstream_einfachllm_small_governance` — einfachllm, small profile, 3 repetitions, 2026-12-08
- `20261208T114840Z_10-responses-nonstream_gomodel_small_governance` — gomodel, small profile, 3 repetitions, 2026-12-08
- `20261208T114840Z_10-responses-nonstream_litellm_small_governance` — litellm, small profile, 3 repetitions, 2026-12-08
- `20261208T114840Z_10-responses-nonstream_new-api_small_governance` — new-api, small profile, 3 repetitions, 2026-12-08
- `20261208T114840Z_11-responses-stream_agentgateway_small_governance` — agentgateway (governance), small profile, 3 repetitions, 2026-12-08
- `20261208T114840Z_11-responses-stream_bifrost_small_governance` — bifrost (governance), small profile, 3 repetitions, 2026-12-08
- `20261208T114840Z_11-responses-stream_einfachllm_small_governance` — einfachllm, small profile, 3 repetitions, 2026-12-08
- `20261208T114840Z_11-responses-stream_gomodel_small_governance` — gomodel, small profile, 3 repetitions, 2026-12-08
- `20261208T114840Z_11-responses-stream_litellm_small_governance` — litellm, small profile, 3 repetitions, 2026-12-08
- `20261208T114840Z_11-responses-stream_new-api_small_governance` — new-api, small profile, 3 repetitions, 2026-12-08
- `20261208T104215Z_00-baseline-fake_baseline_small` — baseline, small profile, 3 repetitions, 2026-12-08
