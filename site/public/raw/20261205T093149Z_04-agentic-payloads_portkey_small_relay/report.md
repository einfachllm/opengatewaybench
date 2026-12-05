# 04-agentic-payloads.js – portkey – profile small – 3 repetition(s)

Target: portkey v1.15.2 (portkeyai/gateway@sha256:97f094d9…), OSS, no inbound auth. Gateway overhead from no overhead header exposed by Portkey OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 50.0 | 50.0 | 0.00% | 135.7 | 139.9 | 143.7 | 143.5 | – | – | 26.2% | 26.2% | 1.91 | 41.0 MiB | 0 | pass |
| r2 | 50.0 | 50.0 | 0.00% | 135.6 | 140.0 | 143.5 | 143.3 | – | – | 26.1% | 26.1% | 1.92 | 41.2 MiB | 0 | pass |
| r3 | 50.0 | 50.0 | 0.00% | 135.7 | 139.8 | 143.7 | 143.5 | – | – | 26.5% | 26.5% | 1.89 | 41.5 MiB | 0 | pass |
| **median** | **50.0** | **50.0** | **0.00%** | **135.7** | **139.9** | **143.7** | **143.5** | **–** | **–** | **26.2%** | **26.2%** | **1.91** | **41.2 MiB** | 0 | |

- Footprint: cold start **1,095 ms**, idle gateway memory **21.5 MiB**, stack image **60 MiB**

