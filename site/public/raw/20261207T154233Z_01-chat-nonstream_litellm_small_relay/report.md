# 01-chat-nonstream.js – litellm – profile small – 3 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…), workers=1, spend logs off. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 49.4 | 37.2 | 24.70% | 6,787.4 | 117,910.5 | 118,968.1 | 118,967.3 | 1,654.05 | 20,720.12 | 100.5% | 103.5% | 0.48 | 1,161.2 MiB | 19,993 | miss |
| r2 | 57.2 | 51.7 | 9.67% | 27,937.0 | 111,101.2 | 120,000.6 | 120,000.6 | 2,303.58 | 51,225.48 | 100.4% | 102.9% | 0.56 | 1,854.5 MiB | 18,269 | miss |
| r3 | 57.0 | 50.9 | 10.78% | 28,117.5 | 110,043.7 | 120,000.6 | 120,000.5 | 2,713.81 | 26,205.63 | 100.5% | 103.7% | 0.55 | 1,852.4 MiB | 18,376 | miss |
| **median** | **57.0** | **50.9** | **10.78%** | **27,937.0** | **111,101.2** | **120,000.6** | **120,000.5** | **2,303.58** | **26,205.63** | **100.5%** | **103.5%** | **0.55** | **1,852.4 MiB** | 18,376 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 27,936.74 ms**, **Δp99 119,999.47 ms**
- Footprint: cold start **27,023 ms**, idle gateway memory **1,319.9 MiB**, stack image **839 MiB**

