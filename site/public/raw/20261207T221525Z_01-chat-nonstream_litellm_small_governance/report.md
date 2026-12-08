# 01-chat-nonstream.js – litellm – profile small – 3 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…), workers=1, spend logs on. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 59.2 | 51.7 | 12.65% | 26,230.7 | 115,837.2 | 120,000.5 | 120,000.5 | 2,348.57 | 46,051.92 | 100.5% | 103.3% | 0.57 | 1,851.4 MiB | 18,212 | miss |
| r2 | 58.5 | 52.7 | 9.98% | 28,347.1 | 112,791.8 | 120,000.6 | 120,000.5 | 2,428.84 | 43,265.16 | 100.5% | 103.3% | 0.57 | 1,867.8 MiB | 18,303 | miss |
| r3 | 56.3 | 49.8 | 11.54% | 28,585.6 | 118,210.6 | 120,000.8 | 120,000.7 | 2,538.64 | 43,192.88 | 100.4% | 103.6% | 0.54 | 1,836.0 MiB | 18,511 | miss |
| **median** | **58.5** | **51.7** | **11.54%** | **28,347.1** | **115,837.2** | **120,000.6** | **120,000.5** | **2,428.84** | **43,265.16** | **100.5%** | **103.3%** | **0.57** | **1,851.4 MiB** | 18,303 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 28,346.84 ms**, **Δp99 119,999.12 ms**
- Footprint: cold start **27,029 ms**, idle gateway memory **1,314.8 MiB**, stack image **839 MiB**
- Usage accounting token loss vs fake-llm ground truth: **10.90%**

