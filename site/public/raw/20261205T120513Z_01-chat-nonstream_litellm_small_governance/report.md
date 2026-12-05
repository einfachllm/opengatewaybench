# 01-chat-nonstream.js – litellm – profile small – 3 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…), workers=1, spend logs on. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 50.2 | 37.5 | 25.24% | 6,515.2 | 117,930.5 | 118,964.9 | 118,964.5 | 1,621.78 | 26,628.78 | 100.5% | 104.0% | 0.48 | 1,184.8 MiB | 19,796 | miss |
| r2 | 49.7 | 37.2 | 25.21% | 6,179.3 | 116,951.0 | 118,959.7 | 118,959.2 | 1,947.91 | 15,654.12 | 100.6% | 103.6% | 0.48 | 1,171.5 MiB | 19,853 | miss |
| r3 | 49.9 | 37.3 | 25.23% | 6,302.1 | 117,940.5 | 118,972.4 | 118,971.7 | 1,667.34 | 27,129.65 | 100.6% | 104.5% | 0.48 | 1,189.9 MiB | 19,879 | miss |
| **median** | **49.9** | **37.3** | **25.23%** | **6,302.1** | **117,930.5** | **118,964.9** | **118,964.5** | **1,667.34** | **26,628.78** | **100.6%** | **104.0%** | **0.48** | **1,184.8 MiB** | 19,853 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 6,301.89 ms**, **Δp99 118,963.50 ms**
- Footprint: cold start **22,045 ms**, idle gateway memory **1,042.4 MiB**, stack image **839 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

