# 03-ramp-to-break.js – bifrost – profile capacity – 2 repetition(s)

Target: bifrost v2.9.2 OSS (maximhq/bifrost@sha256:1d0a243b…), single process, virtual-key auth, SQLite config store, request logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 4,835.2 | 4,835.2 | 0.00% | 0.99 | 282.2 | 383.6 | 356.5 | – | – | 172.2% | 172.2% | 28.08 | 1,593.3 MiB | 95,382 | n/a (ramp) |
| r2 | 5,678.1 | 5,677.9 | 0.00% | 3.23 | 427.6 | 533.3 | 531.4 | – | – | 206.8% | 206.8% | 27.46 | 2,508.8 MiB | 240,334 | n/a (ramp) |
| **median** | **5,256.7** | **5,256.6** | **0.00%** | **2.11** | **354.9** | **458.4** | **443.9** | **–** | **–** | **189.5%** | **189.5%** | **27.77** | **2,051.1 MiB** | 167,858 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 1.73 ms**, **Δp99 457.64 ms**
- Footprint: cold start **7,120 ms**, idle gateway memory **205.6 MiB**, stack image **116 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 1.67 |
| 1000 rps | 1,000 | 1,000 | 1.49 |
| 2000 rps | 2,000 | 2,000.1 | 1.27 |
| 3500 rps | 3,500 | 3,500.0 | 1.16 |
| 5000 rps | 5,000 | 5,000 | 2.35 |
| 7500 rps | 7,500 | 7,500 | 21.2 |
| 10000 rps | 10,000 | 9,807.5 | 193.4 |
| 15000 rps | 15,000 | 10,972.2 | 437.3 |

Highest level meeting the SLO per repetition: 5,000, 7,500; median **6,250 req/s**.

