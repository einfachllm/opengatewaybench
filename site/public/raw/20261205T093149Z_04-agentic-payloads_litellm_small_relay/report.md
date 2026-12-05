# 04-agentic-payloads.js – litellm – profile small – 3 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…), workers=1, spend logs off. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 46.5 | 46.5 | 0.00% | 5,478.3 | 11,220.5 | 37,843.4 | 37,843.2 | 2,324.93 | 36,784.96 | 100.5% | 103.5% | 0.45 | 1,291.3 MiB | 503 | miss |
| r2 | 46.8 | 46.8 | 0.00% | 5,304.7 | 9,361.9 | 34,037.7 | 34,037.5 | 2,298.99 | 30,385.48 | 100.5% | 103.4% | 0.45 | 1,288.2 MiB | 463 | miss |
| r3 | 46.3 | 46.3 | 0.00% | 5,440.7 | 16,201.3 | 34,635.4 | 34,635.2 | 2,322.99 | 28,941.34 | 100.5% | 104.0% | 0.44 | 1,282.0 MiB | 525 | miss |
| **median** | **46.5** | **46.5** | **0.00%** | **5,440.7** | **11,220.5** | **34,635.4** | **34,635.2** | **2,322.99** | **30,385.48** | **100.5%** | **103.5%** | **0.45** | **1,288.2 MiB** | 503 | |

- Footprint: cold start **21,964 ms**, idle gateway memory **1,042.4 MiB**, stack image **839 MiB**

