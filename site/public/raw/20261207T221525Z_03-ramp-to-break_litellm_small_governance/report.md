# 03-ramp-to-break.js – litellm – profile small – 3 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…), workers=1, spend logs on. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 56.6 | 45.6 | 19.48% | 67,873.1 | 120,000.6 | 120,001.1 | 120,001.0 | 2,940.82 | 34,465.04 | 100.5% | 103.5% | 0.55 | 2,536.4 MiB | 338,592 | pass |
| r2 | 56.3 | 43.9 | 22.16% | 60,192.0 | 120,000.7 | 120,001.1 | 120,001.1 | 3,267.06 | 33,738.69 | 100.5% | 103.0% | 0.55 | 2,585.6 MiB | 338,643 | pass |
| r3 | 60.1 | 48.1 | 20.03% | 54,176.4 | 120,000.6 | 120,001.0 | 120,001.0 | 3,055.19 | 37,193.38 | 100.5% | 103.4% | 0.58 | 2,742.3 MiB | 336,235 | pass |
| **median** | **56.6** | **45.6** | **20.03%** | **60,192.0** | **120,000.6** | **120,001.1** | **120,001.0** | **3,055.19** | **34,465.04** | **100.5%** | **103.4%** | **0.55** | **2,585.6 MiB** | 338,592 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 60,191.78 ms**, **Δp99 119,999.59 ms**
- Footprint: cold start **27,015 ms**, idle gateway memory **1,314.8 MiB**, stack image **839 MiB**
- Usage accounting token loss vs fake-llm ground truth: **56.83%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 100 rps | 100 | 72.1 | 120,001.1 |
| 200 rps | 200 | 86.5 | 120,000.9 |
| 300 rps | 300 | 75.7 | 120,001.0 |
| 400 rps | 400 | 60.9 | 120,001.1 |
| 500 rps | 500 | 57.0 | 120,001.1 |
| 600 rps | 600 | 60.2 | 120,001.1 |
| 700 rps | 700 | 52.5 | 120,001.1 |
| 800 rps | 800 | 50.5 | 120,001.1 |
| 900 rps | 900 | 45.7 | 120,001.1 |
| 1000 rps | 1,000 | 14.4 | 72,946.0 |

Highest level meeting the SLO per repetition: –, –, –; median **– req/s**.

