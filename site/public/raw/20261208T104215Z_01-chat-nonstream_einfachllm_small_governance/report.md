# 01-chat-nonstream.js – einfachllm – profile small – 3 repetition(s)

Target: einfachllm v0.4.0 (ghcr.io/einfachllm/einfachllm@sha256:8cfb0bc3…). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.67 | 2.06 | 3.78 | 3.69 | 0 | 0.10 | 7.58% | 11.6% | 17.18 | 8.61 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.63 | 0.93 | 2.30 | 2.25 | 0 | 0.10 | 6.62% | 10.4% | 19.19 | 8.47 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.63 | 0.89 | 2.10 | 2.06 | 0 | 0.10 | 6.50% | 10.5% | 19.04 | 8.54 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.63** | **0.93** | **2.30** | **2.25** | **0** | **0.10** | **6.62%** | **10.5%** | **19.04** | **8.54 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.37 ms**, **Δp99 0.83 ms**
- Footprint: cold start **964 ms**, idle gateway memory **4.09 MiB**, stack image **214 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

