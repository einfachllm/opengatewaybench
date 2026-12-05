# 02-chat-stream.js – litellm – profile small – 3 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…), workers=1, spend logs off. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 31.4 | 16.9 | 46.34% | 84,662.4 | 117,931.0 | 118,964.7 | 118,961.8 | 655.04 | 1,757.53 | 100.6% | 103.6% | 0.30 | 1,226.8 MiB | 22,757 | miss |
| r2 | 31.5 | 16.8 | 46.53% | 81,220.9 | 117,949.7 | 118,974.5 | 118,972.8 | 645.27 | 1,444.51 | 100.5% | 104.3% | 0.30 | 1,220.6 MiB | 22,714 | miss |
| r3 | 31.5 | 16.8 | 46.78% | 80,341.6 | 117,940.8 | 118,971.0 | 118,963.6 | 646.66 | 1,658.35 | 100.5% | 104.3% | 0.30 | 1,218.6 MiB | 22,777 | miss |
| **median** | **31.5** | **16.8** | **46.53%** | **81,220.9** | **117,940.8** | **118,971.0** | **118,963.6** | **646.66** | **1,658.35** | **100.5%** | **104.3%** | **0.30** | **1,220.6 MiB** | 22,757 | |

- SSE streaming: **TTFT p50 62,315.4 ms / p99 101,222.7 ms**, **TPOT p50 1,119.96 ms / p99 1,663.45 ms**, clumped responses **0**
- Footprint: cold start **22,003 ms**, idle gateway memory **1,042.4 MiB**, stack image **839 MiB**

