# 01-chat-nonstream.js – einfachllm – profile small – 3 repetition(s)

Target: einfachllm v0.3.0-1-gc70d159 (built from this checkout). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.61 | 0.89 | 1.71 | 1.67 | 0 | 0.10 | 6.37% | 8.13 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.62 | 0.88 | 1.77 | 1.73 | 0 | 0.10 | 6.39% | 8.21 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.61 | 0.88 | 1.71 | 1.67 | 0 | 0.10 | 6.27% | 8.37 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.61** | **0.88** | **1.71** | **1.67** | **0** | **0.10** | **6.37%** | **8.21 MiB** | 0 | |

