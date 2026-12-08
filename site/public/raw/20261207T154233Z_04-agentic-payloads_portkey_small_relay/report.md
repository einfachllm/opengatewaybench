# 04-agentic-payloads.js – portkey – profile small – 3 repetition(s)

Target: portkey v1.15.2 (portkeyai/gateway@sha256:97f094d9…), OSS, no inbound auth. Gateway overhead from no overhead header exposed by Portkey OSS (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 50.0 | 50.0 | 0.00% | 135.7 | 139.8 | 143.8 | 143.5 | – | – | 25.9% | 25.9% | 1.93 | 42.5 MiB | 0 | pass |
| r2 | 50.0 | 50.0 | 0.00% | 135.7 | 139.9 | 144.9 | 144.7 | – | – | 26.5% | 26.5% | 1.89 | 40.7 MiB | 0 | pass |
| r3 | 50.0 | 50.0 | 0.00% | 135.8 | 140.1 | 144.0 | 143.8 | – | – | 26.4% | 26.4% | 1.89 | 41.9 MiB | 0 | pass |
| **median** | **50.0** | **50.0** | **0.00%** | **135.7** | **139.9** | **144.0** | **143.8** | **–** | **–** | **26.4%** | **26.4%** | **1.89** | **41.9 MiB** | 0 | |

- Footprint: cold start **1,102 ms**, idle gateway memory **22.3 MiB**, stack image **60 MiB**

