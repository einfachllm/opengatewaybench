# 04-agentic-payloads.js – new-api – profile small – 3 repetition(s)

Target: new-api v1.0.0-rc.52 (calciumion/new-api@sha256:3015ce453f9a…). Gateway overhead from no overhead header exposed by New API (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 50.0 | 50.0 | 0.00% | 135.5 | 136.9 | 138.0 | 137.8 | – | – | 13.4% | 22.3% | 2.25 | 39.3 MiB | 0 | pass |
| r2 | 50.0 | 50.0 | 0.00% | 135.5 | 136.8 | 137.9 | 137.7 | – | – | 13.5% | 22.2% | 2.26 | 39.1 MiB | 0 | pass |
| r3 | 50.0 | 50.0 | 0.00% | 135.5 | 136.8 | 138.0 | 137.8 | – | – | 13.5% | 22.2% | 2.26 | 39 MiB | 0 | pass |
| **median** | **50.0** | **50.0** | **0.00%** | **135.5** | **136.8** | **138.0** | **137.8** | **–** | **–** | **13.5%** | **22.2%** | **2.26** | **39.1 MiB** | 0 | |

- Footprint: cold start **1,327 ms**, idle gateway memory **60.6 MiB**, stack image **218 MiB**
- Usage accounting token loss vs fake-llm ground truth: **0.00%**

