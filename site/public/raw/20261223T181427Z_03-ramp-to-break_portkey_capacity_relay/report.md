# 03-ramp-to-break.js – portkey – profile capacity – 2 repetition(s)

Target: portkey v1.15.2 (portkeyai/gateway@sha256:97f094d9…), OSS, no inbound auth. Gateway overhead from no overhead header exposed by Portkey OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,646.4 | 1,623.8 | 1.37% | 261.3 | 2,636.2 | 4,238.8 | 4,238.7 | – | – | 99.4% | 99.4% | 16.57 | 1,224.7 MiB | 178,072 | n/a (ramp) |
| r2 | 1,637.8 | 1,617.3 | 1.25% | 425.1 | 2,896.1 | 6,458.5 | 6,458.4 | – | – | 99.6% | 99.6% | 16.45 | 1,214.5 MiB | 178,895 | n/a (ramp) |
| **median** | **1,642.1** | **1,620.6** | **1.31%** | **343.2** | **2,766.1** | **5,348.6** | **5,348.6** | **–** | **–** | **99.5%** | **99.5%** | **16.51** | **1,219.6 MiB** | 178,483.5 | |

- Net gateway latency (subtracting scenario 00 rig floor): **Δp50 342.83 ms**, **Δp99 5,347.83 ms**
- Footprint: cold start **898 ms**, idle gateway memory **22.9 MiB**, stack image **60 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500.0 | 2.82 |
| 1000 rps | 1,000 | 1,000 | 4.94 |
| 2000 rps | 2,000 | 2,000 | 16.4 |
| 3500 rps | 3,500 | 2,276.3 | 13,248.7 |
| 5000 rps | 5,000 | 2,261.3 | 6,890.0 |
| 7500 rps | 7,500 | 1,935.5 | 6,399.4 |

Highest level meeting the SLO per repetition: 2,000, 2,000; median **2,000 req/s**.

