# 02-chat-stream.js – litellm – profile small – 3 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…), workers=1, spend logs on. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 27.0 | 13.8 | 49.12% | 55,711.2 | 120,000.6 | 120,000.9 | 120,000.7 | 477.22 | 1,766.99 | 100.5% | 104.0% | 0.26 | 1,825.8 MiB | 22,490 | miss |
| r2 | 28.0 | 13.9 | 50.19% | 51,601.5 | 120,000.7 | 120,001.0 | 120,000.8 | 493.80 | 1,502.80 | 100.5% | 103.5% | 0.27 | 1,840.1 MiB | 22,488 | miss |
| r3 | 29.5 | 13.9 | 52.96% | 43,508.3 | 120,000.6 | 120,000.9 | 120,000.5 | 484.99 | 1,578.66 | 100.5% | 103.4% | 0.29 | 1,830.9 MiB | 22,021 | miss |
| **median** | **28.0** | **13.9** | **50.19%** | **51,601.5** | **120,000.6** | **120,000.9** | **120,000.7** | **484.99** | **1,578.66** | **100.5%** | **103.5%** | **0.27** | **1,830.9 MiB** | 22,488 | |

- SSE streaming: **TTFT p50 13,184.5 ms / p99 113,556.7 ms**, **TPOT p50 1,641.11 ms / p99 2,680.09 ms**, clumped responses **0**
- Footprint: cold start **26,926 ms**, idle gateway memory **1,314.8 MiB**, stack image **839 MiB**
- Usage accounting token loss vs fake-llm ground truth: **17.64%**

