<script setup lang="ts">
// p99 at every level of one ramp. Levels after an early stop stay empty.
// With `reference`, the main number is the latency added on top of it, the
// total p99 is below it, and a level that failed on errors shows the errors.
import { gatewaysIn, runFor } from '../data'
import { added, errorRate, ms, num, rawUrl, targetName, type Run } from '../lib'

const props = defineProps<{
  scenario: string
  tier: 'governance' | 'relay'
  limit: number
  reference?: number
}>()
const MAX_ERROR_RATE = 0.01

function cell(run: Run, i: number) {
  const p99 = run.ramp!.p99_ms[i]
  if (props.reference !== undefined) {
    const errors = (run.ramp!.error_rate[i] ?? []).filter((e): e is number => e !== null)
    if (errors.some((e) => e > MAX_ERROR_RATE)) return { text: errorRate(errors), sub: 'errors', over: true }
    if (p99) return { text: added(p99, props.reference), sub: ms(p99), over: p99 > props.limit }
  }
  return { text: p99 ? ms(p99) : '–', sub: '', over: (p99 ?? 0) > props.limit }
}

const runs = gatewaysIn(props.tier)
  .map((t) => ({ target: t, run: runFor(props.scenario, t, props.tier)! }))
  .filter((r) => r.run?.ramp)
const levels = runs.reduce<number[]>((a, r) => (r.run.ramp!.levels.length > a.length ? r.run.ramp!.levels : a), [])
const rows = runs.map((r) => ({ ...r, cells: levels.map((_, i) => cell(r.run, i)) }))
</script>

<template>
  <div class="ogb-table-wrap">
    <table class="ogb-results">
      <thead><tr><th>Gateway</th><th v-for="l in levels" :key="l">{{ num(l) }}</th><th>Raw</th></tr></thead>
      <tbody>
        <tr v-for="r in rows" :key="r.target">
          <td class="ogb-name">{{ targetName(r.target) }}</td>
          <td v-for="(c, i) in r.cells" :key="i" class="ogb-mono" :class="{ 'is-over': c.over }">
            {{ c.text }}<small v-if="c.sub">{{ c.sub }}</small>
          </td>
          <td><a :href="rawUrl(`${r.run.run}/report.md`)" target="_blank" rel="noopener">report</a></td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
