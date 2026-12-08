# 10-responses-nonstream.js – litellm – profile small – 3 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…), workers=1, spend logs on. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 54.1 | 49.2 | 9.06% | 29,455.2 | 114,128.8 | 120,000.7 | 120,000.7 | 3,148.50 | 33,538.61 | 100.5% | 104.9% | 0.52 | 1,867.8 MiB | 18,705 | miss |
| r2 | 55.4 | 49 | 11.62% | 30,313.4 | 112,812.5 | 120,000.6 | 120,000.6 | 2,963.50 | 44,120.64 | 100.5% | 102.5% | 0.54 | 1,815.6 MiB | 18,688 | miss |
| r3 | 50.0 | 41.8 | 16.43% | 26,471.1 | 120,000.3 | 120,000.9 | 120,000.8 | 3,159.81 | 49,224.00 | 100.5% | 102.9% | 0.49 | 1,836.0 MiB | 19,233 | miss |
| **median** | **54.1** | **49** | **11.62%** | **29,455.2** | **114,128.8** | **120,000.7** | **120,000.7** | **3,148.50** | **44,120.64** | **100.5%** | **102.9%** | **0.52** | **1,836.0 MiB** | 18,705 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 29,454.98 ms**, **Δp99 119,999.27 ms**
- Footprint: cold start **27,149 ms**, idle gateway memory **1,323.0 MiB**, stack image **839 MiB**
- Usage accounting token loss vs fake-llm ground truth: **42.03%**

