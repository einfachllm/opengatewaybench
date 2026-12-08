# 03-ramp-to-break.js – litellm – profile small – 3 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…), workers=1, spend logs off. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 115.7 | 49.5 | 57.25% | 8,258.2 | 109,511.1 | 120,000.6 | 120,000.5 | 3,089.23 | 51,404.11 | 100.5% | 103.0% | 1.12 | 2,338.8 MiB | 298,165 | pass |
| r2 | 61.1 | 50.0 | 18.25% | 58,437.7 | 120,000.5 | 120,001.0 | 120,001.0 | 3,410.06 | 30,855.68 | 100.5% | 103.0% | 0.59 | 2,897.9 MiB | 336,019 | pass |
| r3 | 60.9 | 48.5 | 20.38% | 56,041.0 | 120,000.5 | 120,001.1 | 120,001.1 | 3,491.93 | 34,406.47 | 100.5% | 103.4% | 0.59 | 2,854.9 MiB | 335,708 | pass |
| **median** | **61.1** | **49.5** | **20.38%** | **56,041.0** | **120,000.5** | **120,001.0** | **120,001.0** | **3,410.06** | **34,406.47** | **100.5%** | **103.0%** | **0.59** | **2,854.9 MiB** | 335,708 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 56,040.73 ms**, **Δp99 119,999.90 ms**
- Footprint: cold start **27,063 ms**, idle gateway memory **1,316.9 MiB**, stack image **839 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 100 rps | 100 | 71.7 | 120,001.2 |
| 200 rps | 200 | 87.2 | 120,000.9 |
| 300 rps | 300 | 78.2 | 120,000.7 |
| 400 rps | 400 | 57.1 | 120,001.1 |
| 500 rps | 500 | 59.6 | 120,001.0 |
| 600 rps | 600 | 54.8 | 120,001.0 |
| 700 rps | 700 | 54.8 | 120,001.1 |
| 800 rps | 800 | 59.2 | 120,001.1 |
| 900 rps | 900 | 61.3 | 120,001.0 |
| 1000 rps | 1,000 | 36.6 | 53,388.9 |

Highest level meeting the SLO per repetition: –, –, –; median **– req/s**.

