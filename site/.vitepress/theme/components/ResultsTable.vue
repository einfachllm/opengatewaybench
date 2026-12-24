<script setup lang="ts">
// One row per gateway, one column per test, plus CPU and RAM at a fixed load.
import { TESTS, gatewaysIn, runFor } from '../data'
import { bestLevel, errorRate, ingressLabel, losesRecords, ms, num, range, targetColor, targetName, type Run } from '../lib'

const props = defineProps<{ tier: 'governance' | 'relay' }>()
const [streaming, messages, ramp, agentic, failover] = TESTS
const ramps = [streaming, messages, ramp, agentic]
const cpu = (v: number[]) => (v.length ? `${range(v)}%` : '–')
const mem = (v: number[]) =>
  Math.min(...v) >= 1024 ? `${range(v, (x) => (x / 1024).toFixed(1))} GB` : `${range(v)} MB`

const values = (r: Run | undefined, key: string) =>
  (r?.per_repetition || []).map((x) => x[key]).filter((x): x is number => typeof x === 'number')
const rows = gatewaysIn(props.tier).map((t) => {
  const f = runFor(failover.id, t, props.tier)
  return {
    target: t,
    best: ramps.map((s) => {
      const run = runFor(s.id, t, props.tier)
      return { level: bestLevel(run), note: ingressLabel(run), lost: losesRecords(run) }
    }),
    failover: f ? `${errorRate(values(f, 'error_rate'))} · ${range(values(f, 'p99_ms'), ms)}` : 'N/A',
    failoverLost: losesRecords(f),
    res: runFor(ramp.id, t, props.tier)?.resources,
  }
})
const level = rows.find((r) => r.res)?.res?.level || 0
</script>

<template>
  <div class="ogb-table-wrap">
    <table class="ogb-results">
      <thead>
        <tr>
          <th>Gateway</th>
          <th v-for="s in ramps" :key="s.id">{{ s.name }}<small>{{ s.unit }}</small></th>
          <th>{{ failover.name }}<small>{{ failover.unit }}</small></th>
          <th>CPU<small>{{ num(level) }} req/s</small></th>
          <th>RAM<small>{{ num(level) }} req/s</small></th>
          <th v-if="tier === 'governance'">DB CPU<small>{{ num(level) }} req/s</small></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="r in rows" :key="r.target">
          <td class="ogb-name"><span class="ogb-dot" :style="{ background: targetColor(r.target) }" />{{ targetName(r.target) }}</td>
          <td v-for="(b, i) in r.best" :key="i" class="ogb-mono">{{ b.level }}<sup v-if="b.lost">**</sup><small v-if="b.note">{{ b.note }}</small></td>
          <td class="ogb-mono">{{ r.failover }}<sup v-if="r.failoverLost">**</sup></td>
          <td class="ogb-mono">{{ r.res ? cpu(r.res.gateway_cpu_pct) : '–' }}</td>
          <td class="ogb-mono">{{ r.res ? mem(r.res.gateway_mem_mib) : '–' }}</td>
          <td v-if="tier === 'governance'" class="ogb-mono">{{ r.res ? cpu(r.res.postgres_cpu_pct) : '–' }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
