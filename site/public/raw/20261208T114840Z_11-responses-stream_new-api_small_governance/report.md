# 11-responses-stream.js – new-api – profile small – 3 repetition(s)

Target: new-api v1.0.0-rc.52 (calciumion/new-api@sha256:3015ce453f9a…). Gateway overhead from no overhead header exposed by New API (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 3.64 | 5.78 | 9.08 | 5.01 | – | – | 38.6% | 64.9% | 3.08 | 43.0 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 3.64 | 5.87 | 9.39 | 5.20 | – | – | 38.2% | 65.7% | 3.04 | 41.6 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 3.67 | 5.90 | 9.31 | 5.09 | – | – | 38.0% | 64.8% | 3.08 | 41.8 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **3.64** | **5.87** | **9.31** | **5.09** | **–** | **–** | **38.2%** | **64.9%** | **3.08** | **41.8 MiB** | 0 | |

- SSE streaming: **TTFT p50 1.86 ms / p99 5.09 ms**, **TPOT p50 0.08 ms / p99 0.23 ms**, clumped responses **0**
- Footprint: cold start **1,322 ms**, idle gateway memory **60.4 MiB**, stack image **218 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

