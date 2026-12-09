# 03-ramp-to-break.js – litellm – profile capacity – 1 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…), workers=2, spend logs off. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 729.8 | 189.3 | 74.07% | 1,432.5 | 35,240.8 | 120,000.2 | 120,000.2 | 1,557.95 | 22,141.94 | 262.1% | 267.0% | 2.73 | 5,073.9 MiB | 747,489 | pass |
| **median** | **729.8** | **189.3** | **74.07%** | **1,432.5** | **35,240.8** | **120,000.2** | **120,000.2** | **1,557.95** | **22,141.94** | **262.1%** | **267.0%** | **2.73** | **5,073.9 MiB** | 747,489 | |

- Footprint: cold start **21,794 ms**, idle gateway memory **3,374.1 MiB**, stack image **839 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 290.9 | 120,000.6 |
| 1500 rps | 1,500 | 300.5 | 120,000.7 |
| 2500 rps | 2,500 | 228.8 | 120,000.8 |
| 3500 rps | 3,500 | 1,324.2 | 120,000.1 |
| 4500 rps | 4,500 | 2,156.4 | 116,253.5 |
| 5500 rps | 5,500 | 1,220.5 | 72,764.0 |
| 6500 rps | 6,500 | 134.6 | 65,736.6 |
| 7500 rps | 7,500 | 112.3 | 39,427.4 |

Highest level meeting the SLO per repetition: –; median **– req/s**.

