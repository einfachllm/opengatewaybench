# 03-ramp-to-break.js – litellm – profile large – 3 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…), workers=2, spend logs off. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 108.4 | 96.8 | 10.70% | 23,523.5 | 120,000.2 | 120,000.9 | 120,000.9 | 3,763.77 | 40,729.84 | 207.5% | 209.7% | 0.52 | 6,428.7 MiB | 303,194 | pass |
| r2 | 111.1 | 97.3 | 12.45% | 20,755.0 | 120,000.2 | 120,000.9 | 120,000.9 | 3,637.41 | 45,106.86 | 208.3% | 211.0% | 0.53 | 6,299.6 MiB | 301,328 | pass |
| r3 | 109.0 | 97.2 | 10.82% | 23,587.4 | 120,000.1 | 120,000.9 | 120,000.8 | 3,726.56 | 35,551.93 | 208.1% | 210.3% | 0.52 | 6,437.9 MiB | 302,511 | pass |
| **median** | **109.0** | **97.2** | **10.82%** | **23,523.5** | **120,000.2** | **120,000.9** | **120,000.9** | **3,726.56** | **40,729.84** | **208.1%** | **210.3%** | **0.52** | **6,428.7 MiB** | 302,511 | |

- Footprint: cold start **41,737 ms**, idle gateway memory **3,372.0 MiB**, stack image **839 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 100 rps | 100 | 99.3 | 25,312.6 |
| 200 rps | 200 | 135.1 | 120,000.8 |
| 300 rps | 300 | 120.8 | 120,000.8 |
| 400 rps | 400 | 132.6 | 120,000.8 |
| 500 rps | 500 | 107.9 | 120,000.9 |
| 600 rps | 600 | 113.8 | 120,001.0 |
| 700 rps | 700 | 101.5 | 120,001.0 |
| 800 rps | 800 | 103.8 | 120,000.9 |
| 900 rps | 900 | 104.4 | 120,000.9 |
| 1000 rps | 1,000 | 80.4 | 44,011.9 |

Highest level meeting the SLO per repetition: –, –, –; median **– req/s**.

