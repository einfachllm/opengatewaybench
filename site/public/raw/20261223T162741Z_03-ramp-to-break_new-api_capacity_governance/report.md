# 03-ramp-to-break.js – new-api – profile capacity – 2 repetition(s)

Target: new-api v1.0.0-rc.53 (calciumion/new-api@sha256:23e75ce025da…). Gateway overhead from no overhead header exposed by New API (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,024.2 | 1,024.1 | 0.00% | 2,338.6 | 8,584.5 | 11,571.2 | 11,571.2 | – | – | 83.7% | 246.9% | 4.15 | 886.4 MiB | 126,000 | n/a (ramp) |
| r2 | 1,024.7 | 1,024.6 | 0.00% | 2,423.4 | 8,558.6 | 11,325.5 | 11,325.5 | – | – | 83.7% | 244.7% | 4.19 | 882.6 MiB | 125,953 | n/a (ramp) |
| **median** | **1,024.4** | **1,024.4** | **0.00%** | **2,381.0** | **8,571.6** | **11,448.4** | **11,448.3** | **–** | **–** | **83.7%** | **245.8%** | **4.17** | **884.5 MiB** | 125,976.5 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 2,380.47 ms**, **Δp99 11,447.41 ms**
- Footprint: cold start **1,494 ms**, idle gateway memory **67.7 MiB**, stack image **218 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 2.43 |
| 1000 rps | 1,000 | 1,000.0 | 13.6 |
| 2000 rps | 2,000 | 1,410.4 | 6,512.3 |
| 3500 rps | 3,500 | 1,397.0 | 12,969.4 |
| 5000 rps | 5,000 | 848.4 | 12,122.8 |

Highest level meeting the SLO per repetition: 1,000, 1,000; median **1,000 req/s**.

