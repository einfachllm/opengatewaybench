# 03-ramp-to-break.js – gomodel – profile capacity – 2 repetition(s)

Target: GoModel v0.2.14 (enterpilot/gomodel@sha256:c9117cf5…), single Go binary, SQLite auth only, logging+usage off. Gateway overhead from no overhead header exposed by GoModel (Prometheus metrics only; columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 6,913.6 | 6,913.6 | 0.00% | 0.36 | 64.1 | 750.9 | 750.9 | – | – | 154.1% | 154.1% | 44.86 | 603.7 MiB | 345,542 | n/a (ramp) |
| r2 | 7,124.0 | 7,124.0 | 0.00% | 0.37 | 65.3 | 622.7 | 622.7 | – | – | 154.4% | 154.4% | 46.15 | 606.4 MiB | 303,595 | n/a (ramp) |
| **median** | **7,018.8** | **7,018.8** | **0.00%** | **0.37** | **64.7** | **686.8** | **686.8** | **–** | **–** | **154.2%** | **154.2%** | **45.50** | **605.0 MiB** | 324,568.5 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 0.00 ms**, **Δp99 686.00 ms**
- Footprint: cold start **910 ms**, idle gateway memory **10.0 MiB**, stack image **18 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 1.59 |
| 1000 rps | 1,000 | 1,000.0 | 1.47 |
| 2000 rps | 2,000 | 2,000.0 | 1.31 |
| 3500 rps | 3,500 | 3,500.0 | 1.05 |
| 5000 rps | 5,000 | 5,000 | 0.90 |
| 7500 rps | 7,500 | 7,500 | 0.78 |
| 10000 rps | 10,000 | 10,000.0 | 0.69 |
| 15000 rps | 15,000 | 15,000.0 | 3.20 |
| 20000 rps | 20,000 | 20,015.6 | 23.8 |
| 25000 rps | 25,000 | 4,070.3 | 12,150.9 |

Highest level meeting the SLO per repetition: 15,000, 20,000; median **17,500 req/s**.

