# 17-messages-stream-concurrency.js – einfachllm – profile capacity – 2 repetition(s)

Target: einfachllm v0.5.1 (ghcr.io/einfachllm/einfachllm@sha256:0fbc9c91…). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,245.1 | 1,245.1 | 0.00% | 2,450.3 | 2,655.7 | 2,787.9 | 473.2 | 0.10 | 0.20 | 230.5% | 237.9% | 5.23 | 686.8 MiB | 0 | n/a (ramp) |
| r2 | 1,233.2 | 1,233.2 | 0.00% | 2,450.0 | 2,774.3 | 2,877.9 | 453.9 | 0.10 | 0.20 | 226.3% | 233.5% | 5.28 | 691.6 MiB | 0 | n/a (ramp) |
| **median** | **1,239.1** | **1,239.1** | **0.00%** | **2,450.1** | **2,715.0** | **2,832.9** | **463.5** | **0.10** | **0.20** | **228.4%** | **235.7%** | **5.26** | **689.2 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 303.4 ms / p99 463.5 ms**, **TPOT p50 21.04 ms / p99 24.27 ms**, clumped responses **0**
- Footprint: cold start **933 ms**, idle gateway memory **34.7 MiB**, stack image **233 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 200.1 | 2,447.2 |
| 1000 streams | 1,000 | 405.6 | 2,452.4 |
| 2000 streams | 2,000 | 813 | 2,463.7 |
| 3000 streams | 3,000 | 1,221.0 | 2,465.5 |
| 4000 streams | 4,000 | 1,628.0 | 2,466.9 |
| 5000 streams | 5,000 | 2,059.2 | 2,513.0 |
| 6500 streams | 6,500 | 2,454.7 | 2,911.2 |

Highest level meeting the SLO per repetition: 6,500, 6,500; median **6,500 VUs**.

