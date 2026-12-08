# 02-chat-stream.js – einfachllm – profile small – 3 repetition(s)

Target: einfachllm v0.4.0 (ghcr.io/einfachllm/einfachllm@sha256:8cfb0bc3…). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.88 | 1.11 | 2.36 | 1.95 | 0 | 0.10 | 12.0% | 16.1% | 12.42 | 10 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.88 | 1.11 | 2.43 | 2.07 | 0 | 0.10 | 12.0% | 16.7% | 12.00 | 8.57 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.88 | 1.13 | 2.57 | 2.17 | 0 | 0.10 | 12.0% | 16.6% | 12.04 | 8.66 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.88** | **1.11** | **2.43** | **2.07** | **0** | **0.10** | **12.0%** | **16.6%** | **12.04** | **8.66 MiB** | 0 | |

- SSE streaming: **TTFT p50 0.58 ms / p99 2.07 ms**, **TPOT p50 0.02 ms / p99 0.03 ms**, clumped responses **0**
- Footprint: cold start **969 ms**, idle gateway memory **4.57 MiB**, stack image **214 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

