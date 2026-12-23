# 12-failover-chaos.js – agentgateway – profile capacity – 2 repetition(s)

Target: agentgateway v1.8.1 (cr.agentgateway.dev/agentgateway@sha256:d6298255…), single Rust process, virtual-key auth, relay tier. Gateway overhead from no overhead header exposed by agentgateway (stats-only metrics; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 500 | 499.9 | 0.01% | 0.72 | 1.37 | 21.0 | 21.0 | – | – | 16.9% | 16.9% | 29.67 | 43.6 MiB | 0 | pass |
| r2 | 500.0 | 500 | 0.00% | 0.76 | 1.00 | 2.75 | 2.56 | – | – | 18.1% | 18.1% | 27.68 | 44.6 MiB | 0 | pass |
| **median** | **500.0** | **500.0** | **0.01%** | **0.74** | **1.19** | **11.9** | **11.8** | **–** | **–** | **17.5%** | **17.5%** | **28.67** | **44.1 MiB** | 0.00 | |

- Footprint: cold start **880 ms**, idle gateway memory **13.6 MiB**, stack image **39 MiB**
- Failover upstream amplification: **1.00x**

