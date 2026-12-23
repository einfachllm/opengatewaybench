# 03-ramp-to-break.js – gomodel – profile capacity – 2 repetition(s)

Target: GoModel v0.2.14 (enterpilot/gomodel@sha256:c9117cf5…), single Go binary, Postgres usage+metadata logs on, bodies off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 7,274.3 | 7,274.3 | 0.00% | 1.14 | 592.4 | 1,030.7 | 1,030.6 | – | – | 178.6% | 233.9% | 31.09 | 881.6 MiB | 273,614 | n/a (ramp) |
| r2 | 7,262.4 | 7,262.4 | 0.00% | 1.13 | 598.6 | 1,047.6 | 1,047.5 | – | – | 177.5% | 232.4% | 31.25 | 873.8 MiB | 276,005 | n/a (ramp) |
| **median** | **7,268.3** | **7,268.3** | **0.00%** | **1.14** | **595.5** | **1,039.1** | **1,039.1** | **–** | **–** | **178.0%** | **233.2%** | **31.17** | **877.7 MiB** | 274,809.5 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.64 ms**, **Δp99 1,038.17 ms**
- Footprint: cold start **1,152 ms**, idle gateway memory **11.3 MiB**, stack image **162 MiB**
- Usage accounting token loss vs fake-llm ground truth: **58.41%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 1.70 |
| 1000 rps | 1,000 | 999.9 | 1.54 |
| 2000 rps | 2,000 | 2,000.0 | 1.27 |
| 3500 rps | 3,500 | 3,500.0 | 0.97 |
| 5000 rps | 5,000 | 5,000.0 | 0.90 |
| 7500 rps | 7,500 | 7,500.2 | 1.20 |
| 10000 rps | 10,000 | 10,000 | 3.67 |
| 15000 rps | 15,000 | 14,966.9 | 465.7 |
| 20000 rps | 20,000 | 15,324.5 | 830.3 |
| 25000 rps | 25,000 | 14,544.6 | 1,515.1 |

Highest level meeting the SLO per repetition: 10,000, 10,000; median **10,000 req/s**.

