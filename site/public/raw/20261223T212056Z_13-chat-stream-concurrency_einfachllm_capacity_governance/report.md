# 13-chat-stream-concurrency.js – einfachllm – profile capacity – 2 repetition(s)

Target: einfachllm v0.5.1 (ghcr.io/einfachllm/einfachllm@sha256:0fbc9c91…). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,251.5 | 1,251.5 | 0.00% | 2,453.0 | 2,561.5 | 2,649.8 | 400.8 | 0.10 | 0.30 | 218.0% | 225.8% | 5.54 | 699.8 MiB | 0 | n/a (ramp) |
| r2 | 1,235.4 | 1,235.4 | 0.00% | 2,451.7 | 2,722.4 | 2,798.7 | 383.5 | 0.10 | 0.30 | 203.7% | 210.6% | 5.87 | 680.5 MiB | 0 | n/a (ramp) |
| **median** | **1,243.4** | **1,243.4** | **0.00%** | **2,452.4** | **2,642.0** | **2,724.2** | **392.1** | **0.10** | **0.30** | **210.9%** | **218.2%** | **5.70** | **690.1 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 302.7 ms / p99 392.1 ms**, **TPOT p50 21.49 ms / p99 23.84 ms**, clumped responses **0**
- Footprint: cold start **910 ms**, idle gateway memory **33.5 MiB**, stack image **233 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 205.5 | 2,450.5 |
| 1000 streams | 1,000 | 405.2 | 2,451.6 |
| 2000 streams | 2,000 | 823.6 | 2,462.2 |
| 3000 streams | 3,000 | 1,219.4 | 2,467.1 |
| 4000 streams | 4,000 | 1,624.5 | 2,469.9 |
| 5000 streams | 5,000 | 2,050.7 | 2,473.6 |
| 6500 streams | 6,500 | 2,494.3 | 2,761.9 |

Highest level meeting the SLO per repetition: 6,500, 6,500; median **6,500 VUs**.

