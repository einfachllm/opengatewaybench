<script setup lang="ts">
// p99 at every level of one ramp. Levels after an early stop stay empty.
import { gatewaysIn, runFor } from '../data'
import { ms, num, rawUrl, targetName } from '../lib'

const props = defineProps<{ scenario: string; tier: 'governance' | 'relay'; limit: number }>()
const rows = gatewaysIn(props.tier)
  .map((t) => ({ target: t, run: runFor(props.scenario, t, props.tier)! }))
  .filter((r) => r.run?.ramp)
const levels = rows.reduce<number[]>((a, r) => (r.run.ramp!.levels.length > a.length ? r.run.ramp!.levels : a), [])
</script>

<template>
  <div class="ogb-table-wrap">
    <table class="ogb-results">
      <thead><tr><th>Gateway</th><th v-for="l in levels" :key="l">{{ num(l) }}</th><th>Raw</th></tr></thead>
      <tbody>
        <tr v-for="r in rows" :key="r.target">
          <td class="ogb-name">{{ targetName(r.target) }}</td>
          <td v-for="(l, i) in levels" :key="l" class="ogb-mono"
            :class="{ 'is-over': (r.run.ramp!.p99_ms[i] ?? 0) > limit }"
          >{{ r.run.ramp!.p99_ms[i] ? ms(r.run.ramp!.p99_ms[i]!) : '–' }}</td>
          <td><a :href="rawUrl(`${r.run.run}/report.md`)" target="_blank" rel="noopener">report</a></td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
