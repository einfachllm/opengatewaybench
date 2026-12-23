# 17-messages-stream-concurrency.js – litellm – profile capacity – 2 repetition(s)

Target: litellm v1.115.0 (litellm/litellm@sha256:985c86adab94…), workers=4, spend logs on. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 2,762.7 | 407.8 | 85.24% | 0 | 2,453.1 | 3,915.0 | 334.7 | 0.14 | 0.33 | 141.6% | 152.2% | 18.15 | 5,066.8 MiB | 0 | n/a (ramp) |
| r2 | 2,490.3 | 481.8 | 80.65% | 0 | 2,462.4 | 3,553.4 | 329.0 | 0.14 | 0.30 | 152.2% | 163.3% | 15.25 | 5,109.8 MiB | 0 | n/a (ramp) |
| **median** | **2,626.5** | **444.8** | **82.94%** | **0.00** | **2,457.8** | **3,734.2** | **331.8** | **0.14** | **0.32** | **146.9%** | **157.8%** | **16.70** | **5,088.3 MiB** | 0.00 | |

- SSE streaming: **TTFT p50 303.2 ms / p99 472.8 ms**, **TPOT p50 20.99 ms / p99 46.45 ms**, clumped responses **0**
- Footprint: cold start **14,872 ms**, idle gateway memory **4,399.1 MiB**, stack image **144 MiB**
- Usage accounting token loss vs fake-llm ground truth: **20.87%**

## Steps (median over repetitions; target in VUs)

| step | target VUs | achieved req/s | p99 ms |
|---|---|---|---|
| 500 streams | 500 | 228.8 | 2,461.1 |
| 1000 streams | 1,000 | 405.3 | 2,449.3 |
| 2000 streams | 2,000 | 814.0 | 2,485.1 |
| 3000 streams | 3,000 | 1,133.5 | 4,346.4 |
| 4000 streams | 4,000 | 17,424.2 | 1,670.9 |
| 5000 streams | 5,000 | 0.03 | 0 |

Highest level meeting the SLO per repetition: 2,000, 3,000; median **2,500 VUs**.

