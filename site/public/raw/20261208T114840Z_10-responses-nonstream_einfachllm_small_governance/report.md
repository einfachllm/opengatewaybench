# 10-responses-nonstream.js – einfachllm – profile small – 3 repetition(s)

Target: einfachllm v0.4.0 (ghcr.io/einfachllm/einfachllm@sha256:8cfb0bc3…). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.61 | 0.90 | 2.08 | 2.02 | 0 | 0.10 | 6.49% | 11.0% | 18.22 | 8.58 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.60 | 0.87 | 2.09 | 2.01 | 0 | 0.10 | 6.47% | 10.3% | 19.35 | 8.42 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 0.62 | 0.88 | 2.11 | 2.08 | 0 | 0.10 | 6.60% | 11.3% | 17.63 | 9.67 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.61** | **0.88** | **2.09** | **2.02** | **0** | **0.10** | **6.49%** | **11.0%** | **18.22** | **8.58 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.34 ms**, **Δp99 0.62 ms**
- Footprint: cold start **899 ms**, idle gateway memory **4.30 MiB**, stack image **214 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

