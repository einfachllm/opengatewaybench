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
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin: 16px 0;
}
.ogb-caveat {
  display: flex;
  gap: 10px;
  align-items: baseline;
  border-left: 3px solid var(--ogb-accent);
  background: var(--ogb-bg-soft);
  border-radius: 0 var(--ogb-radius-sm) var(--ogb-radius-sm) 0;
  padding: 9px 14px;
}
.ogb-caveat.is-warn {
  border-left-color: var(--ogb-warn);
}
.ogb-caveat.is-bad {
  border-left-color: var(--ogb-bad);
}
.ogb-caveat-title {
  flex: none;
  font-size: 13px;
  font-weight: 650;
  color: var(--ogb-text);
}
.ogb-caveat-body {
  margin: 0 !important;
  font-size: 13px;
  line-height: 1.5 !important;
  color: var(--ogb-text-dim);
}
.ogb-caveat-body :deep(code) {
  font-size: 12px;
  background: var(--ogb-code-bg);
  padding: 1px 5px;
  border-radius: 4px;
}
@media (max-width: 560px) {
  .ogb-caveat {
    flex-direction: column;
    gap: 2px;
  }
}
</style>
