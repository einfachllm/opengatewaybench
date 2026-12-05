# 02-chat-stream.js – litellm – profile small – 3 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…), workers=1, spend logs on. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 31.4 | 16.7 | 46.75% | 84,720.2 | 117,935.1 | 118,970.9 | 118,963.9 | 655.39 | 2,436.48 | 100.6% | 103.5% | 0.30 | 1,220.6 MiB | 22,778 | miss |
| r2 | 31.4 | 16.5 | 47.53% | 87,319.6 | 117,925.2 | 118,971.6 | 118,964.8 | 669.08 | 2,232.22 | 100.7% | 103.8% | 0.30 | 1,217.5 MiB | 22,755 | miss |
| r3 | 31.3 | 16.6 | 46.83% | 80,107.5 | 117,943.0 | 118,966.2 | 118,962.6 | 651.80 | 1,202.77 | 100.7% | 104.1% | 0.30 | 1,226.8 MiB | 22,714 | miss |
| **median** | **31.4** | **16.6** | **46.83%** | **84,720.2** | **117,935.1** | **118,970.9** | **118,963.9** | **655.39** | **2,232.22** | **100.7%** | **103.8%** | **0.30** | **1,220.6 MiB** | 22,755 | |

- SSE streaming: **TTFT p50 62,412.1 ms / p99 101,118.0 ms**, **TPOT p50 1,085.10 ms / p99 1,649.27 ms**, clumped responses **0**
- Footprint: cold start **22,002 ms**, idle gateway memory **1,042.4 MiB**, stack image **839 MiB**
- Usage accounting token loss vs fake-llm ground truth: **11.38%**

