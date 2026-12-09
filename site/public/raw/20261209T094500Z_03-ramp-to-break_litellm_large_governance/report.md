# 03-ramp-to-break.js – litellm – profile large – 3 repetition(s)

Target: litellm v1.112.0 (litellm/litellm@sha256:7e26f198655a…), workers=2, spend logs on. Gateway overhead from x-litellm-overhead-duration-ms: all processing outside the provider call.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 109.5 | 95.1 | 13.13% | 18,532.3 | 120,000.2 | 120,000.9 | 120,000.9 | 3,356.76 | 50,456.39 | 208.1% | 210.5% | 0.52 | 6,221.8 MiB | 302,187 | pass |
| r2 | 108.1 | 93.7 | 13.24% | 21,719.2 | 120,000.2 | 120,000.9 | 120,000.9 | 3,198.90 | 45,811.85 | 208.0% | 210.7% | 0.51 | 5,977.1 MiB | 303,317 | pass |
| r3 | 111.1 | 98.7 | 11.08% | 21,300.1 | 120,000.1 | 120,000.8 | 120,000.8 | 3,921.89 | 49,115.80 | 208.1% | 210.5% | 0.53 | 6,365.2 MiB | 301,336 | pass |
| **median** | **109.5** | **95.1** | **13.13%** | **21,300.1** | **120,000.2** | **120,000.9** | **120,000.9** | **3,356.76** | **49,115.80** | **208.1%** | **210.5%** | **0.52** | **6,221.8 MiB** | 302,187 | |

- Footprint: cold start **41,733 ms**, idle gateway memory **3,372.0 MiB**, stack image **839 MiB**
- Usage accounting token loss vs fake-llm ground truth: **62.33%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 100 rps | 100 | 99.3 | 20,464.6 |
| 200 rps | 200 | 134.6 | 120,000.8 |
| 300 rps | 300 | 120.3 | 120,000.8 |
| 400 rps | 400 | 133.8 | 120,000.8 |
| 500 rps | 500 | 113.8 | 120,001.0 |
| 600 rps | 600 | 103.2 | 120,001.0 |
| 700 rps | 700 | 104.5 | 120,000.9 |
| 800 rps | 800 | 103.6 | 120,000.9 |
| 900 rps | 900 | 104.5 | 120,000.9 |
| 1000 rps | 1,000 | 86.5 | 68,369.8 |

Highest level meeting the SLO per repetition: –, –, –; median **– req/s**.

