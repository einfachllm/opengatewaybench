# 12-failover-chaos.js – agentgateway – profile capacity – 2 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, governance tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 500.0 | 499.9 | 0.01% | 0.72 | 1.20 | 21.0 | 21.0 | – | – | 33.0% | 59.1% | 8.47 | 45.8 MiB | 0 | pass |
| r2 | 500.0 | 500.0 | 0.01% | 0.73 | 1.21 | 2.71 | 2.68 | – | – | 32.2% | 58.0% | 8.62 | 46.0 MiB | 0 | pass |
| **median** | **500.0** | **500.0** | **0.01%** | **0.72** | **1.20** | **11.9** | **11.8** | **–** | **–** | **32.6%** | **58.5%** | **8.54** | **45.9 MiB** | 0.00 | |

- Footprint: cold start **928 ms**, idle gateway memory **15.4 MiB**, stack image **183 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**
- Failover upstream amplification: **1.00x**

