# 03-ramp-to-break.js – litellm – profile capacity – 2 repetition(s)

Target: litellm v1.115.0 (litellm/litellm@sha256:985c86adab94…), workers=4, spend logs on. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 330.9 | 281.5 | 14.91% | 3,764.4 | 29,863.4 | 43,664.9 | 43,664.9 | 991.67 | 1,681.03 | 396.0% | 401.2% | 0.82 | 5,116.9 MiB | 41,844 | n/a (ramp) |
| r2 | 318.1 | 267.8 | 15.80% | 3,472.3 | 31,854.3 | 44,532.8 | 44,532.6 | 1,020.63 | 1,853.46 | 391.8% | 398.5% | 0.80 | 5,104.6 MiB | 42,535 | n/a (ramp) |
| **median** | **324.5** | **274.7** | **15.36%** | **3,618.4** | **30,858.9** | **44,098.8** | **44,098.8** | **1,006.15** | **1,767.25** | **393.9%** | **399.8%** | **0.81** | **5,110.8 MiB** | 42,189.5 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 3,617.86 ms**, **Δp99 44,097.88 ms**
- Footprint: cold start **14,831 ms**, idle gateway memory **4,350.0 MiB**, stack image **683 MiB**
- Usage accounting token loss vs fake-llm ground truth: **63.16%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 413.7 | 45,350.3 |
| 1000 rps | 1,000 | 382.3 | 23,725.6 |
| 2000 rps | 2,000 | 128.0 | 14,764.0 |

Highest level meeting the SLO per repetition: –, –; median **– req/s**.

