# 02-chat-stream.js – kong – profile small – 3 repetition(s)

Target: kong 3.9.5 OSS (kong@sha256:e9b87ddd0e60…), DB-less, ai-proxy preserve. Gateway overhead from no overhead header exposed by Kong OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.80 | 1.14 | 2.28 | 2.20 | – | – | 10.6% | 10.6% | 18.84 | 188.9 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.78 | 1.17 | 2.35 | 2.26 | – | – | 11.0% | 11.0% | 18.17 | 184 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.79 | 1.21 | 2.43 | 2.38 | – | – | 10.4% | 10.4% | 19.28 | 181.1 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.79** | **1.17** | **2.35** | **2.26** | **–** | **–** | **10.6%** | **10.6%** | **18.84** | **184 MiB** | 0 | |

- SSE streaming: **TTFT p50 0.74 ms / p99 2.26 ms**, **TPOT p50 0.00 ms / p99 0.00 ms**, clumped responses **0**
- Footprint: cold start **2,508 ms**, idle gateway memory **112.6 MiB**, stack image **114 MiB**

