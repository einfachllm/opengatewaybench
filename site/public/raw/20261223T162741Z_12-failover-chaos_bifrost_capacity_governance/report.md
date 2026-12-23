# 12-failover-chaos.js – bifrost – profile capacity – 2 repetition(s)

Target: bifrost v2.9.2 OSS (maximhq/bifrost@sha256:1d0a243b…), single process, virtual-key auth, Postgres config+logs store, content logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 500 | 500 | 0.00% | 22.0 | 22.8 | 23.1 | 23.1 | – | – | 52.4% | 67.7% | 7.39 | 391.6 MiB | 0 | pass |
| r2 | 500.0 | 500.0 | 0.00% | 22.0 | 22.8 | 23.2 | 23.1 | – | – | 52.8% | 69.1% | 7.24 | 388.7 MiB | 0 | pass |
| **median** | **500.0** | **500.0** | **0.00%** | **22.0** | **22.8** | **23.1** | **23.1** | **–** | **–** | **52.6%** | **68.4%** | **7.31** | **390.1 MiB** | 0.00 | |

- Footprint: cold start **15,780 ms**, idle gateway memory **207.4 MiB**, stack image **259 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**
- Failover upstream amplification: **1.20x**

