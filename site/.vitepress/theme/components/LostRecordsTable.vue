<script setup lang="ts">
// Share of answered requests without a usage record, governance tier only.
import { TESTS, gatewaysIn, runFor } from '../data'
import { errorRate, losesRecords, targetName } from '../lib'

const rows = gatewaysIn('governance').map((t) => ({
  target: t,
  cells: TESTS.map((s) => {
    const run = runFor(s.id, t, 'governance')
    return { text: run?.lost_records ? errorRate(run.lost_records) : '–', lost: losesRecords(run) }
  }),
}))
</script>

<template>
  <div class="ogb-table-wrap">
    <table class="ogb-results">
      <thead><tr><th>Gateway</th><th v-for="s in TESTS" :key="s.id">{{ s.name }}</th></tr></thead>
      <tbody>
        <tr v-for="r in rows" :key="r.target">
          <td class="ogb-name">{{ targetName(r.target) }}</td>
          <td v-for="(c, i) in r.cells" :key="i" class="ogb-mono" :class="{ 'is-over': c.lost }">{{ c.text }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
