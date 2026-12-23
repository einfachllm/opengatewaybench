# 04-agentic-payloads.js – einfachllm – profile capacity – 2 repetition(s)

Target: einfachllm v0.5.1 (ghcr.io/einfachllm/einfachllm@sha256:0fbc9c91…). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 4,044.2 | 4,044.2 | 0.00% | 0.79 | 1.32 | 2.18 | 1.88 | 0.20 | 0.40 | 137.1% | 163.7% | 24.71 | 501.3 MiB | 0 | n/a (ramp) |
| r2 | 4,043.9 | 4,043.9 | 0.00% | 0.79 | 1.31 | 2.06 | 1.82 | 0.20 | 0.40 | 137.9% | 164.4% | 24.59 | 508.6 MiB | 0 | n/a (ramp) |
| **median** | **4,044.1** | **4,044.1** | **0.00%** | **0.79** | **1.31** | **2.12** | **1.85** | **0.20** | **0.40** | **137.5%** | **164.1%** | **24.65** | **505.0 MiB** | 0.00 | |

- Footprint: cold start **902 ms**, idle gateway memory **34.8 MiB**, stack image **233 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 2.07 |
| 1000 rps | 1,000 | 1,000 | 1.72 |
| 2000 rps | 2,000 | 2,000 | 1.48 |
| 3500 rps | 3,500 | 3,500 | 1.32 |
| 5000 rps | 5,000 | 5,000.1 | 1.56 |
| 7500 rps | 7,500 | 7,500 | 1.86 |
| 10000 rps | 10,000 | 10,000.4 | 3.51 |

Highest level meeting the SLO per repetition: 10,000, 10,000; median **10,000 req/s**.

