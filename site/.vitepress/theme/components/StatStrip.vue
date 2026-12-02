<script setup lang="ts">
// The test setup in four numbers, derived from the runs so it cannot drift
// from the data.
import { computed } from 'vue'
import { type Run, offeredRate } from '../lib'

const props = defineProps<{ runs: Run[] }>()

const stats = computed(() => {
  const runs = props.runs
  const host = runs[0]?.host
  const reps = runs.length ? Math.min(...runs.map((r) => r.repetitions || 0)) : 0
  return [
    { label: 'Gateways', value: String(new Set(runs.map((r) => r.target)).size) },
    { label: 'Offered load', value: `${offeredRate(runs)} req/s` },
    { label: 'Runs per gateway', value: String(reps) },
    { label: 'Gateway cores', value: String(runs[0]?.limits?.gateway_cpus ?? '–') },
    { label: 'Host', value: host?.logical_cpus ? `${host.logical_cpus} CPUs` : '–' },
  ]
})
</script>

<template>
  <div class="ogb-strip">
    <div v-for="s in stats" :key="s.label" class="ogb-stat">
      <div class="ogb-stat-value ogb-mono">{{ s.value }}</div>
      <div class="ogb-stat-label">{{ s.label }}</div>
    </div>
  </div>
</template>

<style scoped>
.ogb-strip {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
  gap: 1px;
  background: var(--ogb-border-soft);
  border: 1px solid var(--ogb-border);
  border-radius: var(--ogb-radius-sm);
  overflow: hidden;
  margin: 20px 0;
}
.ogb-stat {
  background: var(--ogb-bg-soft);
  padding: 12px 16px;
}
.ogb-stat-value {
  font-size: 18px;
  font-weight: 700;
  color: var(--ogb-text);
  line-height: 1.2;
}
.ogb-stat-label {
  font-size: 11.5px;
  color: var(--ogb-text-faint);
  margin-top: 3px;
}
</style>
