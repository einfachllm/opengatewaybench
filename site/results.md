---
title: Results
aside: false
outline: false
---

<script setup>
import { STREAM_REFERENCE_MS, STREAM_TESTS, TESTS } from './.vitepress/theme/data'
const limits = { '13-chat-stream-concurrency.js': 3000, '17-messages-stream-concurrency.js': 3000, '03-ramp-to-break.js': 25, '04-agentic-payloads.js': 50 }
const ramps = TESTS.filter((t) => limits[t.id])
const streams = ramps.filter((t) => STREAM_TESTS.includes(t.id))
const requests = ramps.filter((t) => !STREAM_TESTS.includes(t.id))
</script>

# Results

The highest load each gateway handled within the limit. Same machine, same load, same rules for all. Measured on 23 and 24 December 2026, two repetitions.

## Governance

The gateway writes a usage record to the database for every request.

<ResultsTable tier="governance" />

## Relay

The gateway writes nothing per request.

<ResultsTable tier="relay" />

- **≥** means the gateway passed the highest level we tested. **<** means it failed the lowest one.
- Two values, such as 2,000–3,000, mean the two repetitions differ.
- **N/A**: Kong's open-source version has no failover between models. LiteLLM's fast Messages server needs usage records switched on, so it has no relay result.
- <strong>\*\*</strong> means usage records were lost with the gateway's default buffer settings (more than 0.1% in this test). See [Lost usage records](#lost-usage-records).
- **Messages**: "translates" means the gateway converts between the Anthropic and OpenAI formats. "Passes through" means it forwards the Anthropic format unchanged, which is less work.
- CPU and RAM are measured while the gateway handles 1,000 req/s. 100% CPU is one full core. Every gateway has 4 cores and 5 GB of RAM.
- LiteLLM is overloaded at 500 req/s and above in the chat tests, so its CPU, RAM and failover numbers show an overloaded gateway.

## The tests

<ul>
  <li v-for="t in TESTS" :key="t.id"><strong>{{ t.name }}</strong> ({{ t.limit }}): {{ t.text }}</li>
</ul>

## Added latency while streaming

**What we measure:** the time from sending a request until the last piece of the streamed answer arrives. The columns are the number of answers streaming at the same time.

**Why we subtract 2.45 s:** most of that time is the simulated model, not the gateway. It waits 300 ms and then sends 100 tokens, about 21 ms apart. That is about 2.45 s per answer, the same for every gateway.

**How to read a cell:**

- **Large number:** the delay added by the gateway. 99% of answers finished within 2.45 s plus this time (p99, mean of the two repetitions).
- **Small number:** the full p99, model time included. The 3 s limit applies to this one.
- **< 20 ms:** no measurable delay. Differences this small are noise.
- **Red:** over the 3 s limit, or more than 1% of requests failed. Above 1% errors, the cell shows the share of failed requests instead of a time, because a time would count only the answers that arrived. Two values are the two repetitions.
- **–:** not tested, because the ramp stops once a gateway has clearly failed.

The 2.45 s is what the fastest gateways reach at 500 and 1,000 streams. Our [baseline test](./methodology#the-tests) without a gateway (200 req/s, p99 0.8 ms) uses a model that answers immediately and does not stream. It shows that the test setup itself adds less than 1 ms, but it cannot give us the 2.45 s. A small delay that all gateways share would therefore not show here.

<template v-for="t in streams" :key="t.id">
  <h3>{{ t.name }} <small>({{ t.unit }}, {{ t.limit }})</small></h3>
  <p>Governance</p>
  <LatencyTable :scenario="t.id" tier="governance" :limit="limits[t.id]" :reference="STREAM_REFERENCE_MS" />
  <p>Relay</p>
  <LatencyTable :scenario="t.id" tier="relay" :limit="limits[t.id]" :reference="STREAM_REFERENCE_MS" />
</template>

## Response time at each level

For Ramp and Agentic the simulated model answers immediately, so nothing is subtracted: this is the full p99, mean of the two repetitions. Red is over the limit. A ramp stops early once a gateway has clearly failed. A level can also fail because of errors, which these two tables do not show.

<template v-for="t in requests" :key="t.id">
  <h3>{{ t.name }} <small>({{ t.unit }}, {{ t.limit }})</small></h3>
  <p>Governance</p>
  <LatencyTable :scenario="t.id" tier="governance" :limit="limits[t.id]" />
  <p>Relay</p>
  <LatencyTable :scenario="t.id" tier="relay" :limit="limits[t.id]" />
</template>

## Lost usage records

How many answered requests have no usage record in the database (governance only). We count the answers the simulated model completed and compare them with the rows in the database, after the rows have stopped arriving. The numbers cover the whole run, including levels above a gateway's limit, so a gateway that was pushed further can lose more.

<LostRecordsTable />

- **GoModel** writes "usage log buffer full, dropping entry" to its log, and the count matches the missing records almost exactly. In Streaming and Messages this happened at levels it passed.
- **Bifrost** writes "log write queue full, dropping log entry" in Streaming and Ramp, only above the level it passed. In Agentic it crashed, and the records were lost with it.
- **LiteLLM** was overloaded. In Messages most records went missing when it ran out of memory at a level it failed. In the other tests its log does not name a cause.
- **einfachllm** lost 2% in one of two Agentic runs before its fix in v0.5.1. The table shows v0.5.1.
- All gateways ran with their **default buffer settings** for usage records. Larger buffers may reduce the loss.

## Good to know

- The AI model is simulated, so these numbers show the gateway only, not a real provider.
- This benchmark is maintained by the makers of einfachllm. After the first results, einfachllm shipped a fix for large agentic requests, and all its tests were repeated on the new release. Before the fix it reached 3,500 agentic req/s.
- Kong was repeated after we found that our setup limited it to one worker process.
- Bifrost ran out of memory (5 GB) and crashed at 3,500 agentic req/s in every run.
- Some LiteLLM worker processes were killed because they ran out of memory.
- LiteLLM answers Messages with its new Rust server, and all other tests with its Python server. That is why it does much better in Messages. At 4,000 streams it ran out of memory (5 GB) and stopped answering in both runs.
