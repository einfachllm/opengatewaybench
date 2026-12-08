# 01-chat-nonstream.js – agentgateway – profile small – 3 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, governance tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.74 | 0.96 | 1.80 | 1.77 | – | – | 14.9% | 26.9% | 7.42 | 17.4 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.74 | 0.96 | 1.71 | 1.66 | – | – | 15.0% | 27.1% | 7.38 | 17.4 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.74 | 0.96 | 1.76 | 1.69 | – | – | 14.9% | 27.4% | 7.29 | 17.3 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.74** | **0.96** | **1.76** | **1.69** | **–** | **–** | **14.9%** | **27.1%** | **7.38** | **17.4 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.49 ms**, **Δp99 0.74 ms**
- Footprint: cold start **917 ms**, idle gateway memory **11.5 MiB**, stack image **183 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

