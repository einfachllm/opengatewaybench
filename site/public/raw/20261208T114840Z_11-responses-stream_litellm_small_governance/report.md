# 11-responses-stream.js – litellm – profile small – 3 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…), workers=1, spend logs on. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 29.6 | 16.4 | 44.84% | 50,844.7 | 120,000.6 | 120,000.9 | 120,000.7 | 546.84 | 1,893.87 | 100.5% | 103.9% | 0.29 | 1,828.9 MiB | 22,438 | miss |
| r2 | 30 | 16.7 | 44.36% | 47,621.4 | 120,000.7 | 120,000.9 | 120,000.8 | 564.46 | 1,427.70 | 100.5% | 103.5% | 0.29 | 1,817.6 MiB | 22,269 | miss |
| r3 | 30.4 | 16.9 | 44.36% | 47,978.3 | 120,000.6 | 120,000.9 | 120,000.7 | 548.01 | 1,424.02 | 100.5% | 102.9% | 0.30 | 1,829.9 MiB | 22,349 | miss |
| **median** | **30** | **16.7** | **44.36%** | **47,978.3** | **120,000.6** | **120,000.9** | **120,000.7** | **548.01** | **1,427.70** | **100.5%** | **103.5%** | **0.29** | **1,828.9 MiB** | 22,349 | |

- SSE streaming: **TTFT p50 11,215.2 ms / p99 99,973.9 ms**, **TPOT p50 1,212.98 ms / p99 1,969.24 ms**, clumped responses **0**
- Footprint: cold start **27,116 ms**, idle gateway memory **1,319.9 MiB**, stack image **839 MiB**
- Usage accounting token loss vs fake-llm ground truth: **29.16%**

