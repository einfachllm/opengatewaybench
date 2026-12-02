<script setup lang="ts">
// What the table cannot say: the caveats that make a number honest. Rendered
// from the data's own notes plus an explicit list passed by the page, so no
// caveat lives only in prose that could go stale.
export interface Caveat {
  title: string
  body: string
  severity?: 'info' | 'warn' | 'bad'
}

defineProps<{ caveats: Caveat[] }>()
</script>

<template>
  <div v-if="caveats.length" class="ogb-caveats">
    <div
      v-for="c in caveats"
      :key="c.title"
      class="ogb-caveat"
      :class="`is-${c.severity || 'info'}`"
    >
      <div class="ogb-caveat-title">{{ c.title }}</div>
      <p class="ogb-caveat-body" v-html="c.body" />
    </div>
  </div>
</template>

<style scoped>
.ogb-caveats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 260px), 1fr));
  gap: 12px;
  margin: 22px 0;
}
.ogb-caveat {
  border: 1px solid var(--ogb-border);
  border-left: 3px solid var(--ogb-text-faint);
  border-radius: var(--ogb-radius-sm);
  background: var(--ogb-bg-soft);
  padding: 14px 16px;
}
.ogb-caveat.is-warn {
  border-left-color: var(--ogb-warn);
}
.ogb-caveat.is-bad {
  border-left-color: var(--ogb-bad);
}
.ogb-caveat.is-info {
  border-left-color: var(--ogb-accent);
}
.ogb-caveat-title {
  font-size: 12.5px;
  font-weight: 650;
  color: var(--ogb-text);
  margin-bottom: 5px;
}
.ogb-caveat-body {
  margin: 0;
  font-size: 12.5px;
  color: var(--ogb-text-dim);
  line-height: 1.6;
}
.ogb-caveat-body :deep(code) {
  font-size: 11.5px;
  background: rgba(255, 255, 255, 0.05);
  padding: 1px 5px;
  border-radius: 4px;
  font-family: var(--ogb-mono);
}
</style>
