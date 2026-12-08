# 15-team-budget.js – einfachllm – profile small – 1 repetition(s)

Target: einfachllm v0.4.0 (ghcr.io/einfachllm/einfachllm@sha256:8cfb0bc3…). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 2,329.9 | 1,262.7 | 0.00% | 126.7 | 520.3 | 662.7 | 643.2 | 0.70 | 66.25 | 62.6% | 122.8% | 18.98 | 46.1 MiB | 3,425 | miss |
| **median** | **2,329.9** | **1,262.7** | **0.00%** | **126.7** | **520.3** | **662.7** | **643.2** | **0.70** | **66.25** | **62.6%** | **122.8%** | **18.98** | **46.1 MiB** | 3,425 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 126.41 ms**, **Δp99 661.29 ms**
- Footprint: cold start **913 ms**, idle gateway memory **4.32 MiB**, stack image **214 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**
- Team budget **0.50 EUR**: DB spend **0.500009 EUR**, overspend **0.000009 EUR** (0.00%); budget 429s **21,345**

