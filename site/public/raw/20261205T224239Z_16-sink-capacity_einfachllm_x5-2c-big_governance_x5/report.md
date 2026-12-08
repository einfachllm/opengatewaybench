# 16-sink-capacity.js – einfachllm – profile x5-2c-big – 1 repetition(s)

Target: einfachllm v0.4.0 (ghcr.io/einfachllm/einfachllm@sha256:8cfb0bc3…). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 5,364.2 | 5,364.2 | 0.00% | 0.79 | 4.37 | 9.47 | 9.21 | 0 | 0.10 | 69.7% | 143.5% | 37.37 | 475.8 MiB | 0 | pass |
| **median** | **5,364.2** | **5,364.2** | **0.00%** | **0.79** | **4.37** | **9.47** | **9.21** | **0** | **0.10** | **69.7%** | **143.5%** | **37.37** | **475.8 MiB** | 0 | |

- Footprint: cold start **12,799 ms**, idle gateway memory **21.7 MiB**, stack image **235 MiB**
- Usage accounting token loss vs fake-llm ground truth: **47.76%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 2000 rps | 2,000 | 1,999.9 | 1.13 |
| 4000 rps | 4,000 | 3,999.9 | 7.20 |
| 6000 rps | 6,000 | 6,067.2 | 7.86 |
| 8000 rps | 8,000 | 7,836.2 | 14.4 |
| 10000 rps | 10,000 | 7,741.2 | 10.7 |


