# 03-ramp-to-break.js – einfachllm – profile capacity – 1 repetition(s)

Target: einfachllm v0.4.0 (ghcr.io/einfachllm/einfachllm@sha256:8cfb0bc3…). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 3,853.5 | 3,853.5 | 0.00% | 0.22 | 0.50 | 0.80 | 0.71 | 0 | 0.10 | 47.2% | 79.5% | 48.46 | 83.5 MiB | 0 | pass |
| **median** | **3,853.5** | **3,853.5** | **0.00%** | **0.22** | **0.50** | **0.80** | **0.71** | **0** | **0.10** | **47.2%** | **79.5%** | **48.46** | **83.5 MiB** | 0 | |

- Footprint: cold start **910 ms**, idle gateway memory **4.73 MiB**, stack image **214 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 0.90 |
| 1500 rps | 1,500 | 1,500 | 0.74 |
| 2500 rps | 2,500 | 2,500.1 | 0.77 |
| 3500 rps | 3,500 | 3,500 | 0.79 |
| 4500 rps | 4,500 | 4,500 | 0.74 |
| 5500 rps | 5,500 | 5,500.1 | 0.87 |
| 6500 rps | 6,500 | 6,500 | 0.80 |
| 7500 rps | 7,500 | 7,500.2 | 0.79 |

Highest level meeting the SLO per repetition: 7,500; median **7,500 req/s**.

