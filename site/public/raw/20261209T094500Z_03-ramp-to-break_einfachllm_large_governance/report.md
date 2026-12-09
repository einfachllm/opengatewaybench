# 03-ramp-to-break.js – einfachllm – profile large – 3 repetition(s)

Target: einfachllm v0.4.0 (ghcr.io/einfachllm/einfachllm@sha256:8cfb0bc3…). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 543.6 | 543.6 | 0.00% | 0.50 | 0.83 | 1.27 | 1.22 | 0 | 0.10 | 20.2% | 24.9% | 21.84 | 32.9 MiB | 0 | pass |
| r2 | 543.6 | 543.6 | 0.00% | 0.50 | 0.83 | 1.25 | 1.19 | 0 | 0.10 | 20.0% | 24.8% | 21.90 | 31.7 MiB | 0 | pass |
| r3 | 543.6 | 543.6 | 0.00% | 0.50 | 0.83 | 1.25 | 1.20 | 0 | 0.10 | 20.1% | 25.1% | 21.68 | 32.1 MiB | 0 | pass |
| **median** | **543.6** | **543.6** | **0.00%** | **0.50** | **0.83** | **1.25** | **1.20** | **0** | **0.10** | **20.1%** | **24.9%** | **21.84** | **32.1 MiB** | 0 | |

- Footprint: cold start **900 ms**, idle gateway memory **4.97 MiB**, stack image **214 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 100 rps | 100 | 100 | 1.59 |
| 200 rps | 200 | 200 | 1.48 |
| 300 rps | 300 | 300 | 1.43 |
| 400 rps | 400 | 400.0 | 1.24 |
| 500 rps | 500 | 500 | 1.25 |
| 600 rps | 600 | 600 | 1.15 |
| 700 rps | 700 | 700 | 1.14 |
| 800 rps | 800 | 800 | 1.12 |
| 900 rps | 900 | 900 | 1.00 |
| 1000 rps | 1,000 | 1,000.0 | 1.20 |

Highest level meeting the SLO per repetition: 1,000, 1,000, 1,000; median **1,000 req/s**.

