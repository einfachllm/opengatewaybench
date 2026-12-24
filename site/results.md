---
title: Results
aside: false
outline: false
---

<script setup>
import { STREAM_TESTS, TESTS } from './.vitepress/theme/data'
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

**What we subtract:** most of that time is the simulated model, which sends each answer slowly, like a real one. So we ran the same test without a gateway, and subtract its p99 at the same level. It is the first row of each table.

**How to read a cell:**

- **+145 ms** with **2.61 s** below it: the p99 is 145 ms higher than without a gateway, and 2.61 s in total. The 3 s limit applies to the total.
- **< 20 ms:** no measurable difference.
- **Only a total time:** the runs without a gateway differ by more than 20 ms at this level, so we cannot say how much the gateway adds.
- **Red:** over the 3 s limit, or more than 1% of requests failed. If most requests failed, only the error rate is shown.
- **–:** no result, because the ramp stops once a gateway has clearly failed.

All values are the mean of two repetitions. Two values are the two repetitions.

**6,500 streams is the limit of our test setup.** Without a gateway, two of four runs also missed the 3 s limit there, and the simulated model was close to its CPU limit. Do not compare gateways by their times at this level.

<template v-for="t in streams" :key="t.id">
  <h3>{{ t.name }} <small>({{ t.unit }}, {{ t.limit }})</small></h3>
  <p>Governance</p>
  <LatencyTable :scenario="t.id" tier="governance" :limit="limits[t.id]" added />
  <p>Relay</p>
  <LatencyTable :scenario="t.id" tier="relay" :limit="limits[t.id]" added />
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
