# 04-agentic-payloads.js – einfachllm – profile small – 3 repetition(s)

Target: einfachllm v0.4.0 (ghcr.io/einfachllm/einfachllm@sha256:8cfb0bc3…). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 50.0 | 50.0 | 0.00% | 134.3 | 135.2 | 136.8 | 136.6 | 0.60 | 0.70 | 6.22% | 9.76% | 5.13 | 19.8 MiB | 0 | pass |
| r2 | 50.0 | 50.0 | 0.00% | 134.2 | 135.2 | 137.0 | 136.7 | 0.60 | 0.80 | 6.12% | 9.56% | 5.23 | 18.6 MiB | 0 | pass |
| r3 | 50.0 | 50.0 | 0.00% | 134.2 | 135.3 | 137.3 | 137.1 | 0.60 | 0.70 | 6.13% | 9.79% | 5.11 | 18.8 MiB | 0 | pass |
| **median** | **50.0** | **50.0** | **0.00%** | **134.2** | **135.2** | **137.0** | **136.7** | **0.60** | **0.70** | **6.13%** | **9.76%** | **5.13** | **18.8 MiB** | 0 | |

- Footprint: cold start **901 ms**, idle gateway memory **4.18 MiB**, stack image **214 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

