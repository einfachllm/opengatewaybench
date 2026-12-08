# 14-budget-limits.js – einfachllm – profile small – 1 repetition(s)

Target: einfachllm v0.4.0 (ghcr.io/einfachllm/einfachllm@sha256:8cfb0bc3…). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 10.0 | 3.80 | 0.00% | 1.48 | 2.33 | 3.99 | 3.93 | – | – | 0.72% | 5.03% | 1.99 | 4.94 MiB | 0 | pass |
| **median** | **10.0** | **3.80** | **0.00%** | **1.48** | **2.33** | **3.99** | **3.93** | **–** | **–** | **0.72%** | **5.03%** | **1.99** | **4.94 MiB** | 0 | |

- Footprint: cold start **911 ms**, idle gateway memory **3.94 MiB**, stack image **214 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**
- 429 by cause: budget **`insufficient_quota` 181** / rate **`rate_limit_exceeded` 68** — both ceilings tripped in one run

