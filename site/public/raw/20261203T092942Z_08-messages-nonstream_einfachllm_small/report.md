# 08-messages-nonstream.js – einfachllm – profile small – 3 repetition(s)

Target: einfachllm v0.3.0 (ghcr.io/einfachllm/einfachllm@sha256:e09480c3…). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.61 | 0.86 | 1.92 | 1.86 | 0 | 0.10 | 6.48% | 8.35 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.61 | 0.90 | 2.05 | 1.99 | 0 | 0.10 | 6.32% | 8.33 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.61 | 0.93 | 2.12 | 2.09 | 0 | 0.10 | 6.59% | 8.36 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.61** | **0.90** | **2.05** | **1.99** | **0** | **0.10** | **6.48%** | **8.35 MiB** | 0 | |

