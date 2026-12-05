# 01-chat-nonstream.js – kong – profile small – 3 repetition(s)

Target: kong 3.9.5 OSS (kong@sha256:e9b87ddd0e60…), DB-less, ai-proxy preserve. Gateway overhead from no overhead header exposed by Kong OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.73 | 1.12 | 2.17 | 2.13 | – | – | 9.50% | 9.50% | 21.05 | 183 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.73 | 1.10 | 2.14 | 2.10 | – | – | 9.33% | 9.33% | 21.44 | 178.7 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.74 | 1.13 | 2.33 | 2.29 | – | – | 9.90% | 9.90% | 20.21 | 188.3 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.73** | **1.12** | **2.17** | **2.13** | **–** | **–** | **9.50%** | **9.50%** | **21.05** | **183 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.48 ms**, **Δp99 0.94 ms**
- Footprint: cold start **2,488 ms**, idle gateway memory **112.1 MiB**, stack image **114 MiB**

