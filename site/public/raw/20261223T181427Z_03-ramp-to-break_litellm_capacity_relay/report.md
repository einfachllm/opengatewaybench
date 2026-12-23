# 03-ramp-to-break.js – litellm – profile capacity – 2 repetition(s)

Target: litellm v1.115.0 (litellm/litellm@sha256:985c86adab94…), workers=4, spend logs off. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 355.4 | 314.3 | 11.57% | 4,082.2 | 25,479.2 | 47,362.7 | 47,362.4 | 1,293.32 | 2,207.05 | 400.6% | 403.3% | 0.88 | 5,119.0 MiB | 40,231 | n/a (ramp) |
| r2 | 339.0 | 317.2 | 6.45% | 4,226.8 | 15,989.6 | 47,365.2 | 47,365.2 | 1,354.43 | 2,397.41 | 398.8% | 401.7% | 0.84 | 5,112.8 MiB | 41,274 | n/a (ramp) |
| **median** | **347.2** | **315.7** | **9.01%** | **4,154.5** | **20,734.4** | **47,364.0** | **47,363.8** | **1,323.88** | **2,302.23** | **399.7%** | **402.5%** | **0.86** | **5,115.9 MiB** | 40,752.5 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 4,154.11 ms**, **Δp99 47,363.15 ms**
- Footprint: cold start **15,042 ms**, idle gateway memory **4,323.3 MiB**, stack image **683 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 395 | 51,188.8 |
| 1000 rps | 1,000 | 408.8 | 17,665.7 |
| 2000 rps | 2,000 | 178.6 | 11,527.6 |

Highest level meeting the SLO per repetition: –, –; median **– req/s**.

