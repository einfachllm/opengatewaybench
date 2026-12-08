# 04-agentic-payloads.js – litellm – profile small – 3 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…), workers=1, spend logs off. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 46.5 | 46.5 | 0.00% | 4,847.9 | 12,685.3 | 39,438.1 | 39,437.8 | 2,009.43 | 38,440.92 | 100.5% | 103.6% | 0.45 | 1,352.7 MiB | 499 | miss |
| r2 | 46.4 | 46.4 | 0.00% | 5,272.8 | 20,538.7 | 32,108.4 | 32,108.2 | 2,194.10 | 26,324.69 | 100.4% | 102.4% | 0.45 | 1,680.4 MiB | 520 | miss |
| r3 | 46.1 | 46.1 | 0.00% | 5,914.4 | 16,105.5 | 35,494.3 | 35,494.1 | 2,454.47 | 31,435.67 | 100.5% | 103.1% | 0.45 | 1,653.8 MiB | 546 | miss |
| **median** | **46.4** | **46.4** | **0.00%** | **5,272.8** | **16,105.5** | **35,494.3** | **35,494.1** | **2,194.10** | **31,435.67** | **100.5%** | **103.1%** | **0.45** | **1,653.8 MiB** | 520 | |

- Footprint: cold start **27,032 ms**, idle gateway memory **1,314.8 MiB**, stack image **839 MiB**

