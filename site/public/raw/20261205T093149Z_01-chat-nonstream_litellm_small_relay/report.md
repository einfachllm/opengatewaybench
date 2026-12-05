# 01-chat-nonstream.js – litellm – profile small – 3 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…), workers=1, spend logs off. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 50.1 | 37.5 | 25.31% | 6,282.6 | 117,915.2 | 118,971.0 | 118,970.8 | 1,673.90 | 26,803.32 | 100.6% | 104.0% | 0.48 | 1,208.3 MiB | 19,783 | miss |
| r2 | 50.5 | 37.7 | 25.42% | 6,313.0 | 118,947.4 | 119,076.5 | 119,076.4 | 1,727.80 | 12,791.87 | 100.5% | 103.2% | 0.49 | 1,159.2 MiB | 19,750 | miss |
| r3 | 49.7 | 37.2 | 25.05% | 6,412.4 | 117,917.0 | 118,966.0 | 118,965.7 | 1,656.36 | 20,520.52 | 100.5% | 104.9% | 0.47 | 1,175.6 MiB | 19,901 | miss |
| **median** | **50.1** | **37.5** | **25.31%** | **6,313.0** | **117,917.0** | **118,971.0** | **118,970.8** | **1,673.90** | **20,520.52** | **100.5%** | **104.0%** | **0.48** | **1,175.6 MiB** | 19,783 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 6,312.72 ms**, **Δp99 118,969.77 ms**
- Footprint: cold start **21,930 ms**, idle gateway memory **1,042.4 MiB**, stack image **839 MiB**

