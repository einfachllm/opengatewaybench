# 02-chat-stream.js – kong – profile small – 3 repetition(s)

Target: kong 3.9.5 OSS (kong@sha256:e9b87ddd0e60…), DB-less, ai-proxy preserve. Gateway overhead from no overhead header exposed by Kong OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.81 | 1.12 | 2.29 | 2.15 | – | – | 10.2% | 10.2% | 19.65 | 177.9 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.82 | 1.23 | 2.62 | 2.51 | – | – | 11.4% | 11.4% | 17.61 | 178.9 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.80 | 1.11 | 2.22 | 2.14 | – | – | 10.2% | 10.2% | 19.55 | 178 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.81** | **1.12** | **2.29** | **2.15** | **–** | **–** | **10.2%** | **10.2%** | **19.55** | **178 MiB** | 0 | |

- SSE streaming: **TTFT p50 0.76 ms / p99 2.15 ms**, **TPOT p50 0.00 ms / p99 0.00 ms**, clumped responses **0**
- Footprint: cold start **2,486 ms**, idle gateway memory **111.7 MiB**, stack image **114 MiB**

