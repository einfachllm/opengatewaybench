# 08-messages-nonstream.js – litellm – profile small – 3 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…). Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 44.2 | 31.7 | 28.17% | 6,792.1 | 120,000.3 | 120,000.8 | 120,000.8 | 2,142.16 | 33,481.21 | 100.5% | 1,178.6 MiB | 21,269 | miss |
| r2 | 44.8 | 32.2 | 28.04% | 6,781.4 | 120,000.3 | 120,000.9 | 120,000.8 | 2,205.26 | 35,689.48 | 100.6% | 1,172.5 MiB | 21,183 | miss |
| r3 | 44.1 | 31.2 | 29.22% | 7,363.6 | 120,000.3 | 120,000.8 | 120,000.8 | 2,184.05 | 32,174.73 | 100.5% | 1,157.1 MiB | 21,246 | miss |
| **median** | **44.2** | **31.7** | **28.17%** | **6,792.1** | **120,000.3** | **120,000.8** | **120,000.8** | **2,184.05** | **33,481.21** | **100.5%** | **1,172.5 MiB** | 21,246 | |

