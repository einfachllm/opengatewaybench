# 01-chat-nonstream.js – kong – profile small – 3 repetition(s)

Target: kong 3.9.5 OSS (kong@sha256:e9b87ddd0e60…), DB-less, ai-proxy preserve. Gateway overhead from no overhead header exposed by Kong OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.75 | 1.10 | 2.11 | 2.08 | – | – | 9.20% | 9.20% | 21.74 | 182.1 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.76 | 1.11 | 2.08 | 2.05 | – | – | 9.74% | 9.74% | 20.54 | 189.3 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.75 | 1.09 | 2.08 | 2.05 | – | – | 9.22% | 9.22% | 21.68 | 188.9 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.75** | **1.10** | **2.08** | **2.05** | **–** | **–** | **9.22%** | **9.22%** | **21.68** | **188.9 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.50 ms**, **Δp99 0.98 ms**
- Footprint: cold start **2,573 ms**, idle gateway memory **112.2 MiB**, stack image **114 MiB**

