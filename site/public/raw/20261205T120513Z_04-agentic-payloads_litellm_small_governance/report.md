# 04-agentic-payloads.js – litellm – profile small – 3 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…), workers=1, spend logs on. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 46.9 | 46.9 | 0.00% | 4,903.6 | 8,905.9 | 34,610.3 | 34,610.1 | 2,067.08 | 31,643.51 | 100.5% | 102.7% | 0.46 | 1,310.7 MiB | 453 | miss |
| r2 | 46.5 | 46.5 | 0.00% | 5,491.1 | 12,084.9 | 37,124.1 | 37,123.9 | 2,335.98 | 34,845.53 | 100.7% | 103.8% | 0.45 | 1,404.9 MiB | 512 | miss |
| r3 | 46.9 | 46.9 | 0.00% | 4,971.4 | 7,718.8 | 28,607.4 | 28,607.2 | 2,011.68 | 25,528.05 | 100.5% | 102.8% | 0.46 | 1,321.0 MiB | 445 | miss |
| **median** | **46.9** | **46.9** | **0.00%** | **4,971.4** | **8,905.9** | **34,610.3** | **34,610.1** | **2,067.08** | **31,643.51** | **100.5%** | **102.8%** | **0.46** | **1,321.0 MiB** | 453 | |

- Footprint: cold start **21,971 ms**, idle gateway memory **1,043.5 MiB**, stack image **839 MiB**
- Usage accounting token loss vs fake-llm ground truth: **11.73%**

