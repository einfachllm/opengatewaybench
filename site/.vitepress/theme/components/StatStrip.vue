<script setup lang="ts">
// The test setup in one line, derived from the runs so it cannot drift from
// the data.
import { computed } from 'vue'
import { type Run, offeredRate } from '../lib'

const props = defineProps<{ runs: Run[] }>()

const items = computed(() => {
  const runs = props.runs
  const reps = runs.length ? Math.min(...runs.map((r) => r.repetitions || 0)) : 0
  const cores = runs[0]?.limits?.gateway_cpus
  return [
    `${new Set(runs.map((r) => r.target)).size} gateways`,
    `${offeredRate(runs)} req/s`,
    `${reps} runs each`,
    cores ? `${cores} CPU core per gateway` : null,
    'fake upstream (~0 ms)',
  ].filter(Boolean) as string[]
})
</script>

<template>
  <ul class="ogb-setup" aria-label="Test setup">
    <li v-for="i in items" :key="i">{{ i }}</li>
  </ul>
</template>

<style scoped>
.ogb-setup {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  list-style: none;
  padding: 0 !important;
  margin: 14px 0 !important;
}
.ogb-setup li {
  margin: 0 !important;
  font-size: 12px;
  color: var(--ogb-text-dim);
  border: 1px solid var(--ogb-border);
  border-radius: 999px;
  padding: 3px 10px;
}
</style>
