# 04-agentic-payloads.js – agentgateway – profile small – 3 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, relay tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 50.0 | 50.0 | 0.00% | 134.0 | 135.0 | 136.4 | 136.2 | – | – | 5.01% | 5.01% | 9.98 | 32.0 MiB | 0 | pass |
| r2 | 50.0 | 50.0 | 0.00% | 134.1 | 135.1 | 136.5 | 136.2 | – | – | 5.42% | 5.42% | 9.22 | 32.6 MiB | 0 | pass |
| r3 | 50.0 | 50.0 | 0.00% | 134.1 | 135.2 | 136.4 | 136.2 | – | – | 5.09% | 5.09% | 9.82 | 32.3 MiB | 0 | pass |
| **median** | **50.0** | **50.0** | **0.00%** | **134.1** | **135.1** | **136.4** | **136.2** | **–** | **–** | **5.09%** | **5.09%** | **9.82** | **32.3 MiB** | 0 | |

- Footprint: cold start **875 ms**, idle gateway memory **11.1 MiB**, stack image **39 MiB**

