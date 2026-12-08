<script setup lang="ts">
// Capability-tier switcher (Governance / Relay / All). Lives above Takeaways,
// StatStrip, Leaderboard and charts so switching tiers updates every summary
// card and table together — never comparing a stateless relay against a
// per-request-DB governance gateway by default.
import { computed } from 'vue'
import { type Run, type Tier, availableTiers } from '../lib'

const props = defineProps<{ runs: Run[]; modelValue: Tier }>()
const emit = defineEmits<{ (e: 'update:modelValue', value: Tier): void }>()

const tiers = computed(() => availableTiers(props.runs))
const tierCount = (t: Tier) => (t === 'all' ? props.runs.length : props.runs.filter((r) => r.tier === t).length)
const tierLabel: Record<Tier, string> = {
  governance: 'Governance',
  relay: 'Relay',
  all: 'All',
}
const tierHint: Record<Tier, string> = {
  governance: 'Virtual-key auth + per-request DB usage persistence',
  relay: 'No per-request database writes',
  all: 'Mixing tiers — compare Governance and Relay separately',
}
</script>

<template>
  <div v-if="tiers.length > 1" class="ogb-tier-bar">
    <div class="ogb-tiers" role="radiogroup" aria-label="Capability tier">
      <button
        v-for="t in tiers"
        :key="t"
        type="button"
        role="radio"
        class="ogb-tier"
        :class="{ 'is-on': modelValue === t }"
        :aria-checked="modelValue === t"
        @click="emit('update:modelValue', t)"
      >{{ tierLabel[t] }} <span class="ogb-tier-n">{{ tierCount(t) }}</span></button>
    </div>
    <span class="ogb-tier-note" :class="{ 'is-warn': modelValue === 'all' }">{{ tierHint[modelValue] }}</span>
  </div>
</template>

<style scoped>
.ogb-tier-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px 14px;
  margin: 16px 0 4px;
}
.ogb-tiers {
  display: inline-flex;
  padding: 3px;
  border: 1px solid var(--ogb-border);
  border-radius: 10px;
  background: var(--ogb-panel-2);
}
.ogb-tier {
  all: unset;
  padding: 5px 14px;
  border-radius: 7px;
  font-size: 13px;
  font-weight: 600;
  color: var(--ogb-text-dim);
  cursor: pointer;
}
.ogb-tier:hover {
  color: var(--ogb-text);
}
.ogb-tier:focus-visible {
  outline: 2px solid var(--ogb-accent);
}
.ogb-tier.is-on {
  background: var(--ogb-bg);
  color: var(--ogb-text);
  box-shadow: 0 0 0 1px var(--ogb-border);
}
.ogb-tier-n {
  margin-left: 4px;
  font-size: 11px;
  color: var(--ogb-text-faint);
}
.ogb-tier-note {
  font-size: 12.5px;
  color: var(--ogb-text-faint);
}
.ogb-tier-note.is-warn {
  color: var(--ogb-warn);
}
</style>
