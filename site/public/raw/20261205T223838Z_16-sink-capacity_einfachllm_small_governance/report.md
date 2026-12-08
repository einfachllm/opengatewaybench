# 16-sink-capacity.js – einfachllm – profile small – 1 repetition(s)

Target: einfachllm v0.4.0 (ghcr.io/einfachllm/einfachllm@sha256:8cfb0bc3…). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,206.4 | 1,206.4 | 0.00% | 0.71 | 317.7 | 442.8 | 440.1 | 0 | 0.10 | 31.1% | 43.1% | 28.02 | 37.3 MiB | 0 | pass |
| **median** | **1,206.4** | **1,206.4** | **0.00%** | **0.71** | **317.7** | **442.8** | **440.1** | **0** | **0.10** | **31.1%** | **43.1%** | **28.02** | **37.3 MiB** | 0 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.46 ms**, **Δp99 441.39 ms**
- Footprint: cold start **893 ms**, idle gateway memory **3.80 MiB**, stack image **214 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 5.31 |
| 1000 rps | 1,000 | 1,000 | 18.1 |
| 1500 rps | 1,500 | 1,502.1 | 199.5 |
| 2000 rps | 2,000 | 2,003.2 | 462.3 |


