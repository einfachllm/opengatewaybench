# 12-failover-chaos.js – new-api – profile capacity – 2 repetition(s)

Target: new-api v1.0.0-rc.53 (calciumion/new-api@sha256:23e75ce025da…). Gateway overhead from no overhead header exposed by New API (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 500.0 | 500.0 | 0.00% | 22.5 | 23.4 | 23.7 | 23.7 | – | – | 47.3% | 118.9% | 4.20 | 69.1 MiB | 0 | pass |
| r2 | 500 | 500 | 0.00% | 22.5 | 23.3 | 23.9 | 23.9 | – | – | 47.1% | 118.2% | 4.23 | 77.2 MiB | 0 | pass |
| **median** | **500.0** | **500.0** | **0.00%** | **22.5** | **23.3** | **23.8** | **23.8** | **–** | **–** | **47.2%** | **118.6%** | **4.22** | **73.2 MiB** | 0.00 | |

- Footprint: cold start **1,438 ms**, idle gateway memory **66.9 MiB**, stack image **218 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**
- Failover upstream amplification: **1.20x**

