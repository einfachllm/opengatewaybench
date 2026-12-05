# 02-chat-stream.js – new-api – profile small – 3 repetition(s)

Target: new-api v1.0.0-rc.52 (calciumion/new-api@sha256:3015ce453f9a…). Gateway overhead from no overhead header exposed by New API (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 3.55 | 5.81 | 9.89 | 5.31 | – | – | 38.4% | 65.2% | 3.07 | 41.6 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 3.54 | 5.83 | 10.3 | 5.51 | – | – | 37.6% | 64.1% | 3.12 | 40.6 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 3.58 | 5.82 | 9.52 | 5.36 | – | – | 36.8% | 64.4% | 3.11 | 41.8 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **3.55** | **5.82** | **9.89** | **5.36** | **–** | **–** | **37.6%** | **64.4%** | **3.11** | **41.6 MiB** | 0 | |

- SSE streaming: **TTFT p50 1.86 ms / p99 5.36 ms**, **TPOT p50 0.10 ms / p99 0.32 ms**, clumped responses **0**
- Footprint: cold start **1,323 ms**, idle gateway memory **60.4 MiB**, stack image **218 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

