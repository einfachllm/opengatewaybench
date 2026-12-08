# 01-chat-nonstream.js – agentgateway – profile small – 3 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, relay tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.67 | 0.88 | 1.70 | 1.65 | – | – | 7.61% | 7.61% | 26.27 | 16.0 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.68 | 0.89 | 1.77 | 1.74 | – | – | 7.46% | 7.46% | 26.82 | 16.1 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.69 | 0.89 | 1.71 | 1.66 | – | – | 7.41% | 7.41% | 27.00 | 16.1 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.68** | **0.89** | **1.71** | **1.66** | **–** | **–** | **7.46%** | **7.46%** | **26.82** | **16.1 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.43 ms**, **Δp99 0.61 ms**
- Footprint: cold start **865 ms**, idle gateway memory **11.1 MiB**, stack image **39 MiB**

