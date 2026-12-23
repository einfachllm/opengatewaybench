# 03-ramp-to-break.js – einfachllm – profile capacity – 2 repetition(s)

Target: einfachllm v0.5.1 (ghcr.io/einfachllm/einfachllm@sha256:0fbc9c91…). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 8,643.8 | 8,643.8 | 0.00% | 0.26 | 1.00 | 2.90 | 2.75 | 0 | 0.10 | 79.5% | 111.3% | 77.67 | 444.4 MiB | 0 | n/a (ramp) |
| r2 | 8,642.1 | 8,642.1 | 0.00% | 0.26 | 0.98 | 2.91 | 2.75 | 0 | 0.10 | 79.6% | 111.2% | 77.71 | 462.4 MiB | 0 | n/a (ramp) |
| **median** | **8,642.9** | **8,642.9** | **0.00%** | **0.26** | **0.99** | **2.90** | **2.75** | **0.00** | **0.10** | **79.6%** | **111.3%** | **77.69** | **453.4 MiB** | 0.00 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.00 ms**, **Δp99 2.10 ms**
- Footprint: cold start **921 ms**, idle gateway memory **34.5 MiB**, stack image **233 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500.1 | 1.67 |
| 1000 rps | 1,000 | 1,000.0 | 1.48 |
| 2000 rps | 2,000 | 2,000.0 | 1.37 |
| 3500 rps | 3,500 | 3,500.0 | 1.11 |
| 5000 rps | 5,000 | 5,000.0 | 0.95 |
| 7500 rps | 7,500 | 7,500.1 | 0.88 |
| 10000 rps | 10,000 | 10,000 | 0.79 |
| 15000 rps | 15,000 | 15,000 | 1.87 |
| 20000 rps | 20,000 | 20,001.2 | 3.30 |
| 25000 rps | 25,000 | 25,035.2 | 5.30 |

Highest level meeting the SLO per repetition: 25,000, 25,000; median **25,000 req/s**.

