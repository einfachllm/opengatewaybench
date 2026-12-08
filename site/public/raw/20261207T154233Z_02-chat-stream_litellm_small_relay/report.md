# 02-chat-stream.js – litellm – profile small – 3 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…), workers=1, spend logs off. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 31.4 | 16.5 | 47.26% | 71,144.3 | 117,923.3 | 118,969.5 | 118,963.9 | 654.21 | 2,161.05 | 100.6% | 103.9% | 0.30 | 1,220.6 MiB | 22,625 | miss |
| r2 | 28.8 | 14.2 | 50.81% | 48,839.2 | 120,000.7 | 120,005.6 | 120,000.9 | 483.42 | 1,890.13 | 100.5% | 109.2% | 0.26 | 1,844.2 MiB | 22,439 | miss |
| r3 | 28.9 | 13.9 | 51.77% | 45,408.7 | 120,000.6 | 120,000.9 | 120,000.8 | 493.44 | 1,397.97 | 100.5% | 104.2% | 0.28 | 1,840.1 MiB | 22,111 | miss |
| **median** | **28.9** | **14.2** | **50.81%** | **48,839.2** | **120,000.6** | **120,000.9** | **120,000.8** | **493.44** | **1,890.13** | **100.5%** | **104.2%** | **0.28** | **1,840.1 MiB** | 22,439 | |

- SSE streaming: **TTFT p50 14,216.9 ms / p99 113,525.6 ms**, **TPOT p50 1,663.78 ms / p99 2,707.97 ms**, clumped responses **0**
- Footprint: cold start **27,047 ms**, idle gateway memory **1,317.9 MiB**, stack image **839 MiB**

