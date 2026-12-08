# 15-team-budget.js – einfachllm – profile x5-2c-big – 1 repetition(s)

Target: einfachllm v0.4.0 (ghcr.io/einfachllm/einfachllm@sha256:8cfb0bc3…). Gateway overhead from Server-Timing: arrival until the upstream request is sent.

Median over repetitions; each repetition ran on a fresh stack. Details per repetition: [r1](r1/report.md)

| rep | req/s | 2xx/s | err | p50 | p95 | p99 | ttfb p99 | gw p50 | gw p99 | gw CPU avg | stack CPU | eff (rps/%) | gw mem max | dropped | SLO |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 8,000.0 | 3,886.7 | 0.00% | 3.14 | 191.8 | 261.2 | 141.4 | 0.30 | 22 | 108.8% | 375.6% | 21.30 | 219.6 MiB | 0 | pass |
| **median** | **8,000.0** | **3,886.7** | **0.00%** | **3.14** | **191.8** | **261.2** | **141.4** | **0.30** | **22** | **108.8%** | **375.6%** | **21.30** | **219.6 MiB** | 0 | |

- Footprint: cold start **12,777 ms**, idle gateway memory **22.2 MiB**, stack image **235 MiB**
- Usage accounting token loss vs fake-llm ground truth: **10.98%**
- Team budget **0.50 EUR**: DB spend **2.055220 EUR**, overspend **1.555220 EUR** (311.04%); budget 429s **123,399**. Sink: 107,883 were queued at load-stop, **1,024 dropped** (~0.0203 EUR stranded). The drained ledger already shows the ceiling exceeded; the dropped share only makes real spend higher — the budget did NOT hold.

