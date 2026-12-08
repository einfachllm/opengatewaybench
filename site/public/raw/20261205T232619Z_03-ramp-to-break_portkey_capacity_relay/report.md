# 03-ramp-to-break.js – portkey – profile capacity – 1 repetition(s)

Target: portkey v1.15.2 (portkeyai/gateway@sha256:97f094d9…), OSS, no inbound auth. Gateway overhead from no overhead header exposed by Portkey OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 1,741.3 | 1,650.0 | 5.24% | 638.0 | 3,200.8 | 13,120.0 | 13,120.0 | – | – | 132.5% | 132.5% | 13.14 | 688.2 MiB | 506,958 | pass |
| **median** | **1,741.3** | **1,650.0** | **5.24%** | **638.0** | **3,200.8** | **13,120.0** | **13,120.0** | **–** | **–** | **132.5%** | **132.5%** | **13.14** | **688.2 MiB** | 506,958 | |

- Footprint: cold start **874 ms**, idle gateway memory **21.1 MiB**, stack image **60 MiB**

## Steps (median over repetitions; target in req/s)

| step | target req/s | achieved req/s | p99 ms |
|---|---|---|---|
| 500 rps | 500 | 500 | 2.92 |
| 1500 rps | 1,500 | 1,500 | 8.57 |
| 2500 rps | 2,500 | 2,248.2 | 32,187.2 |
| 3500 rps | 3,500 | 2,043.2 | 13,312.0 |
| 4500 rps | 4,500 | 1,954.5 | 13,056.2 |
| 5500 rps | 5,500 | 1,949.5 | 13,248.4 |
| 6500 rps | 6,500 | 2,039.5 | 11,934.1 |
| 7500 rps | 7,500 | 1,923.6 | 3,333.8 |

Highest level meeting the SLO per repetition: 1,500; median **1,500 req/s**.

