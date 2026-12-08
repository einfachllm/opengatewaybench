# 02-chat-stream.js – new-api – profile small – 3 repetition(s)

Target: new-api v1.0.0-rc.52 (calciumion/new-api@sha256:3015ce453f9a…). Gateway overhead from no overhead header exposed by New API (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 3.54 | 5.64 | 9.51 | 5.04 | – | – | 37.1% | 63.3% | 3.16 | 40.4 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 3.61 | 5.72 | 10.2 | 5.62 | – | – | 37.6% | 65.0% | 3.08 | 42.0 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 3.60 | 5.73 | 9.41 | 5.03 | – | – | 37.6% | 64.1% | 3.12 | 41.0 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **3.60** | **5.72** | **9.51** | **5.04** | **–** | **–** | **37.6%** | **64.1%** | **3.12** | **41.0 MiB** | 0 | |

- SSE streaming: **TTFT p50 1.89 ms / p99 5.04 ms**, **TPOT p50 0.10 ms / p99 0.31 ms**, clumped responses **0**
- Footprint: cold start **1,329 ms**, idle gateway memory **60.2 MiB**, stack image **218 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

