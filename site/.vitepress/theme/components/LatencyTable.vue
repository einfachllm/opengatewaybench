<script setup lang="ts">
// p99 at every level of one ramp. Levels after an early stop stay empty.
// With `added`, the main number is the p99 above the same level without a
// gateway; the full p99 and any error rate over the limit are below it. Where
// the runs without a gateway disagree, only the full p99 is shown.
import { baselineFor, gatewaysIn, runFor } from '../data'
import { NOISE_MS, added as addedMs, errorRate, ms, num, range, rawUrl, targetName, type Run } from '../lib'

const props = defineProps<{
  scenario: string
  tier: 'governance' | 'relay'
  limit: number
  added?: boolean
}>()
const MAX_ERROR_RATE = 0.01

const base = props.added ? baselineFor(props.scenario) : undefined
if (props.added && !base) throw new Error(`no baseline without a gateway for ${props.scenario}`)

const steady = (base?.p99_ms_reps ?? []).map((v) => Math.max(...v) - Math.min(...v) <= NOISE_MS)

function cell(run: Run, i: number) {
  const p99 = run.ramp!.p99_ms[i]
  const over = (p99 ?? 0) > props.limit
  if (!base) return { text: p99 ? ms(p99) : '–', sub: [] as string[], over }
  const errors = (run.ramp!.error_rate[i] ?? []).filter((e): e is number => e !== null)
  const failing = errors.some((e) => e > MAX_ERROR_RATE)
  // With most requests failed, the time of the few that arrived says nothing.
  if (errors.some((e) => e > 0.5)) return { text: errorRate(errors), sub: ['errors'], over: true }
  if (!p99) return { text: '–', sub: [], over: false }
  const sub = steady[i] ? [ms(p99)] : []
  if (failing) sub.push(`${errorRate(errors)} errors`)
  return { text: steady[i] ? addedMs(p99, base.p99_ms[i]!) : ms(p99), sub, over: over || failing }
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
        <tr v-if="base">
          <td>No gateway</td>
          <td v-for="(l, i) in levels" :key="l" class="ogb-mono">{{ range(base.p99_ms_reps[i], ms) }}</td>
          <td><a :href="rawUrl(`${base.run}/report.md`)" target="_blank" rel="noopener">report</a></td>
        </tr>
        <tr v-for="r in rows" :key="r.target">
          <td class="ogb-name">{{ targetName(r.target) }}</td>
          <td v-for="(c, i) in r.cells" :key="i" class="ogb-mono" :class="{ 'is-over': c.over }">
            {{ c.text }}<small v-for="s in c.sub" :key="s">{{ s }}</small>
          </td>
          <td><a :href="rawUrl(`${r.run.run}/report.md`)" target="_blank" rel="noopener">report</a></td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
