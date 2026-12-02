# 01-chat-nonstream.js – bifrost – profile small – 3 repetition(s)

Target: bifrost v2.7.0 OSS (maximhq/bifrost@sha256:5d36913f…), single process, SQLite config store, virtual-key auth, request logging off. Gateway overhead from no overhead header exposed by Bifrost (columns stay empty).

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md), [r2](r2/report.md), [r3](r3/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 200.0 | 200.0 | 0.00% | 0.99 | 1.27 | 2.64 | 2.60 | – | – | 16.0% | 253 MiB | 0 | pass |
| r2 | 200.0 | 200.0 | 0.00% | 0.99 | 1.28 | 2.61 | 2.57 | – | – | 16.2% | 258.7 MiB | 0 | pass |
| r3 | 200.0 | 200.0 | 0.00% | 1.00 | 1.28 | 2.64 | 2.59 | – | – | 16.2% | 260.8 MiB | 0 | pass |
| **median** | **200.0** | **200.0** | **0.00%** | **0.99** | **1.28** | **2.64** | **2.59** | **–** | **–** | **16.2%** | **258.7 MiB** | 0 | |

