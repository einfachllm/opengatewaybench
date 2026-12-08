# 11-responses-stream.js – einfachllm – profile small – 3 repetition(s)

Target: einfachllm v0.4.0 (ghcr.io/einfachllm/einfachllm@sha256:8cfb0bc3…). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.86 | 1.10 | 2.30 | 1.92 | 0 | 0.10 | 11.7% | 16.2% | 12.33 | 8.74 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.85 | 1.08 | 2.29 | 1.81 | 0 | 0.10 | 11.6% | 16.0% | 12.47 | 8.59 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.85 | 1.10 | 2.50 | 1.96 | 0 | 0.10 | 11.5% | 16.0% | 12.52 | 8.59 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.85** | **1.10** | **2.30** | **1.92** | **0** | **0.10** | **11.6%** | **16.0%** | **12.47** | **8.59 MiB** | 0 | |

- SSE streaming: **TTFT p50 0.56 ms / p99 1.92 ms**, **TPOT p50 0.01 ms / p99 0.02 ms**, clumped responses **0**
- Footprint: cold start **896 ms**, idle gateway memory **3.98 MiB**, stack image **214 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

