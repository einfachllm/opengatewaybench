# 12-failover-chaos.js – bifrost – profile capacity – 2 repetition(s)

Target: bifrost v2.9.2 OSS (maximhq/bifrost@sha256:1d0a243b…), single process, virtual-key auth, SQLite config store, request logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 500 | 500 | 0.00% | 21.9 | 22.8 | 23.2 | 23.1 | – | – | 43.0% | 43.0% | 11.64 | 376.2 MiB | 0 | pass |
| r2 | 500 | 500 | 0.00% | 21.9 | 22.8 | 23.2 | 23.1 | – | – | 43.0% | 43.0% | 11.64 | 412.1 MiB | 0 | pass |
| **median** | **500** | **500** | **0.00%** | **21.9** | **22.8** | **23.2** | **23.1** | **–** | **–** | **43.0%** | **43.0%** | **11.64** | **394.1 MiB** | 0.00 | |

- Footprint: cold start **7,862 ms**, idle gateway memory **235.3 MiB**, stack image **116 MiB**
- Failover upstream amplification: **1.20x**

