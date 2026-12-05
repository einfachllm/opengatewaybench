# 01-chat-nonstream.js – einfachllm – profile small – 3 repetition(s)

Target: einfachllm v0.4.0 (ghcr.io/einfachllm/einfachllm@sha256:8cfb0bc3…). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.59 | 0.88 | 1.94 | 1.84 | 0 | 0.10 | 6.39% | 10.7% | 18.63 | 8.49 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.58 | 0.91 | 1.95 | 1.88 | 0 | 0.10 | 6.27% | 10.4% | 19.32 | 8.42 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.61 | 0.91 | 2.04 | 1.99 | 0 | 0.10 | 6.44% | 11.0% | 18.15 | 8.23 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.59** | **0.91** | **1.95** | **1.88** | **0** | **0.10** | **6.39%** | **10.7%** | **18.63** | **8.42 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.34 ms**, **Δp99 0.56 ms**
- Footprint: cold start **906 ms**, idle gateway memory **4.27 MiB**, stack image **214 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

