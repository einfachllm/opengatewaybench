# 03-ramp-to-break.js – bifrost – profile capacity – 2 repetition(s)

Target: bifrost v2.9.2 OSS (maximhq/bifrost@sha256:1d0a243b…), single process, virtual-key auth, Postgres config+logs store, content logging off. Gateway overhead from no overhead header exposed by Bifrost OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 4,376.6 | 4,376.6 | 0.00% | 19.4 | 653.2 | 780.2 | 779.3 | – | – | 223.6% | 256.1% | 17.09 | 3,056.6 MiB | 165,010 | n/a (ramp) |
| r2 | 4,377.0 | 4,376.9 | 0.00% | 19.2 | 635.2 | 747.2 | 746.7 | – | – | 224.0% | 255.9% | 17.10 | 3,296.3 MiB | 167,077 | n/a (ramp) |
| **median** | **4,376.8** | **4,376.8** | **0.00%** | **19.3** | **644.2** | **763.7** | **763.0** | **–** | **–** | **223.8%** | **256.0%** | **17.09** | **3,176.4 MiB** | 166,043.5 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 18.84 ms**, **Δp99 762.70 ms**
- Footprint: cold start **15,432 ms**, idle gateway memory **200.7 MiB**, stack image **259 MiB**
- Usage accounting token loss vs fake-llm ground truth: **42.84%**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 499.9 | 1.79 |
| 1000 rps | 1,000 | 1,000.0 | 1.57 |
| 2000 rps | 2,000 | 2,000.0 | 1.27 |
| 3500 rps | 3,500 | 3,500.0 | 1.10 |
| 5000 rps | 5,000 | 5,000 | 3.68 |
| 7500 rps | 7,500 | 7,500.1 | 51.9 |
| 10000 rps | 10,000 | 8,289.0 | 424.3 |
| 15000 rps | 15,000 | 8,039.3 | 819.2 |

Highest level meeting the SLO per repetition: 5,000, 5,000; median **5,000 req/s**.

