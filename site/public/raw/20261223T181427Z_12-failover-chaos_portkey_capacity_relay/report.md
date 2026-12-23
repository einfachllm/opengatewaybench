# 12-failover-chaos.js – portkey – profile capacity – 2 repetition(s)

Target: portkey v1.15.2 (portkeyai/gateway@sha256:97f094d9…), OSS, no inbound auth. Gateway overhead from no overhead header exposed by Portkey OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 500.0 | 500.0 | 0.00% | 22.1 | 23.6 | 25.0 | 25.0 | – | – | 47.2% | 47.2% | 10.59 | 134 MiB | 0 | pass |
| r2 | 500 | 500 | 0.00% | 22.0 | 23.5 | 24.9 | 24.9 | – | – | 46.0% | 46.0% | 10.86 | 138 MiB | 0 | pass |
| **median** | **500.0** | **500.0** | **0.00%** | **22.1** | **23.5** | **24.9** | **24.9** | **–** | **–** | **46.6%** | **46.6%** | **10.73** | **136 MiB** | 0.00 | |

- Footprint: cold start **954 ms**, idle gateway memory **23.7 MiB**, stack image **60 MiB**
- Failover upstream amplification: **1.20x**

