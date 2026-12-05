# 02-chat-stream.js – einfachllm – profile small – 3 repetition(s)

Target: einfachllm v0.4.0 (ghcr.io/einfachllm/einfachllm@sha256:8cfb0bc3…). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.85 | 1.07 | 2.12 | 1.83 | 0 | 0.10 | 11.5% | 15.8% | 12.67 | 8.59 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.87 | 1.12 | 2.48 | 2.07 | 0 | 0.10 | 11.7% | 16.4% | 12.22 | 8.68 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.85 | 1.06 | 2.05 | 1.66 | 0 | 0.10 | 11.4% | 15.2% | 13.14 | 8.44 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.85** | **1.07** | **2.12** | **1.83** | **0** | **0.10** | **11.5%** | **15.8%** | **12.67** | **8.59 MiB** | 0 | |

- SSE streaming: **TTFT p50 0.56 ms / p99 1.83 ms**, **TPOT p50 0.02 ms / p99 0.03 ms**, clumped responses **0**
- Footprint: cold start **909 ms**, idle gateway memory **4.16 MiB**, stack image **214 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

