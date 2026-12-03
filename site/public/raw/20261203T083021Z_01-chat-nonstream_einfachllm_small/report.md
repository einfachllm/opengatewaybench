# 01-chat-nonstream.js – einfachllm – profile small – 3 repetition(s)

Target: einfachllm v0.3.0 (ghcr.io/einfachllm/einfachllm@sha256:e09480c3…). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.61 | 0.87 | 1.86 | 1.81 | 0 | 0.10 | 6.31% | 8.26 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.60 | 0.86 | 1.98 | 1.94 | 0 | 0.10 | 6.33% | 8.16 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.58 | 0.90 | 1.84 | 1.78 | 0 | 0.10 | 6.32% | 8.44 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.60** | **0.87** | **1.86** | **1.81** | **0** | **0.10** | **6.32%** | **8.26 MiB** | 0 | |

