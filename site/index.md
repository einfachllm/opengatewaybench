---
layout: page
title: Open Gateway Bench
---

<script setup>
import { cells, metrics } from './.vitepress/theme/data'

const cellTargets = (c) => c.targets.join(', ')
</script>

<div class="ogb-hero">
  <div class="ogb-hero-inner">
    <p class="ogb-hero-eyebrow">Open source · reproducible · raw data attached</p>
    <h1 class="ogb-hero-title">
      What do AI gateways<br />
      <span class="ogb-hero-accent">actually cost you</span> in latency?
    </h1>
    <p class="ogb-hero-lede">
      The same workload, run against open-source AI gateways, on the same
      machine, under the same resource limits. Every number here traces to a run
      directory, a harness commit and a pinned image — and the raw k6 output is
      published next to it.
    </p>
    <div class="ogb-hero-actions">
      <a class="ogb-btn ogb-btn-primary" href="./results">See the results</a>
      <a class="ogb-btn" href="./methodology">How it is measured</a>
    </div>
  </div>
</div>

<div class="ogb-home">

## The numbers, up front

Each run: non-streamed chat completions at a constant 200 req/s for 120 s
(30 s warm-up excluded), one core and 512 MiB for the gateway, three
repetitions, median reported. The upstream is a deterministic fake that answers
in ~0 ms, so the latency is the gateway, not a provider.

<div v-if="cells.length" class="ogb-cells">
  <a v-for="cell in cells" :key="cell.path" class="ogb-cell-card" href="./results">
    <div class="ogb-cell-top">
      <span class="ogb-cell-scenario">{{ cell.scenario.replace('.js', '') }}</span>
      <span class="ogb-cell-count">{{ cell.targets.length }}</span>
    </div>
    <div class="ogb-cell-label">gateways measured</div>
    <div class="ogb-cell-targets">
      <span v-for="t in cell.targets" :key="t">{{ t }}</span>
    </div>
    <div class="ogb-cell-profile">profile: {{ cell.profile }} · {{ cell.runs }} run(s)</div>
  </a>
</div>

<p v-else class="ogb-hint">
  No dataset is bundled with this build. Run a scenario, then
  <code>./run.sh publish</code>.
</p>

## Why a page like this exists

A benchmark of gateways is easy to tilt: one target on a bigger box, a limit
switched off, a retry hidden in a timeout, one lucky repetition. This project
publishes the opposite — the workload, the limits and the raw data for every
number, including the results the maintainer's own gateway loses.

<div class="ogb-principles">
  <div class="ogb-principle">
    <div class="ogb-principle-num">01</div>
    <h3>Published artifact</h3>
    <p>A target is a published image pinned by digest. The benchmark never builds a target from source; a result describes an artifact anyone can pull.</p>
  </div>
  <div class="ogb-principle">
    <div class="ogb-principle-num">02</div>
    <h3>Same workload</h3>
    <p>The same scenario, profile, rate and model run against every target. Where a target cannot hold the rate, that is the result — the rate is not lowered until it can.</p>
  </div>
  <div class="ogb-principle">
    <div class="ogb-principle-num">03</div>
    <h3>Missing is not zero</h3>
    <p>A target that could not hold the rate keeps its measured number. A gap is shown as a gap, never as a zero that flatters or punishes it.</p>
  </div>
  <div class="ogb-principle">
    <div class="ogb-principle-num">04</div>
    <h3>Raw data attached</h3>
    <p>A result without its raw directory — k6 summary, container stats, gateway log — is not publishable. Medians never hide the repetitions behind them.</p>
  </div>
</div>

## Built in the open

The harness, the scenarios and this site live in one repository. If a number
looks wrong, the run directory that produced it is one click away and the
scenario can be re-run.

<div class="ogb-cta">
  <div>
    <h3>Read the methodology first</h3>
    <p class="ogb-hint">The rules a number has to satisfy, and the known limits of the current version.</p>
  </div>
  <a class="ogb-btn" href="./methodology">Methodology →</a>
</div>

</div>

<style scoped>
.ogb-hero {
  padding: 84px 24px 56px;
  border-bottom: 1px solid var(--ogb-border-soft);
  background:
    radial-gradient(900px 380px at 15% -10%, var(--ogb-hero-glow-1), transparent 70%),
    radial-gradient(700px 320px at 85% 0%, var(--ogb-hero-glow-2), transparent 70%);
}
.ogb-hero-inner {
  max-width: 900px;
  margin: 0 auto;
}
.ogb-hero-eyebrow {
  font-size: 11.5px;
  font-weight: 650;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: var(--ogb-accent);
  margin: 0 0 18px;
}
.ogb-hero-title {
  font-size: clamp(34px, 5.4vw, 60px);
  line-height: 1.04;
  letter-spacing: -0.035em;
  font-weight: 780;
  margin: 0 0 22px;
  color: var(--ogb-text);
}
.ogb-hero-accent {
  background: linear-gradient(92deg, var(--ogb-hero-grad-from) 0%, var(--ogb-hero-grad-to) 100%);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
}
.ogb-hero-lede {
  font-size: 17px;
  line-height: 1.65;
  color: var(--ogb-text-dim);
  max-width: 680px;
  margin: 0 0 30px;
}
.ogb-hero-actions {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}
.ogb-btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 13.5px;
  font-weight: 650;
  padding: 10px 20px;
  border-radius: 999px;
  border: 1px solid var(--ogb-border);
  color: var(--ogb-text);
  text-decoration: none !important;
  transition: all 0.18s;
}
.ogb-btn:hover {
  border-color: var(--ogb-accent);
  transform: translateY(-1px);
}
.ogb-btn-primary {
  background: var(--ogb-accent);
  border-color: var(--ogb-accent);
  color: var(--ogb-btn-primary-text) !important;
}
.ogb-btn-primary:hover {
  background: var(--ogb-btn-primary-hover);
  border-color: var(--ogb-btn-primary-hover);
}

.ogb-home {
  max-width: 1020px;
  margin: 0 auto;
  padding: 20px 24px 72px;
}

.ogb-cells {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 14px;
  margin: 22px 0 8px;
}
.ogb-cell-card {
  display: block;
  background: var(--ogb-bg-soft);
  border: 1px solid var(--ogb-border);
  border-radius: var(--ogb-radius);
  padding: 20px;
  text-decoration: none !important;
  transition: border-color 0.18s, transform 0.18s;
}
.ogb-cell-card:hover {
  border-color: var(--ogb-accent);
  transform: translateY(-2px);
}
.ogb-cell-top {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
}
.ogb-cell-scenario {
  font-family: var(--ogb-mono);
  font-size: 12px;
  color: var(--ogb-text-dim);
}
.ogb-cell-count {
  font-size: 32px;
  font-weight: 760;
  letter-spacing: -0.03em;
  color: var(--ogb-text);
  line-height: 1;
}
.ogb-cell-label {
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.09em;
  color: var(--ogb-text-faint);
  margin-top: 2px;
}
.ogb-cell-targets {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin: 14px 0 10px;
}
.ogb-cell-targets span {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--ogb-chip-bg);
  color: var(--ogb-text-dim);
  font-family: var(--ogb-mono);
}
.ogb-cell-profile {
  font-family: var(--ogb-mono);
  font-size: 10.5px;
  color: var(--ogb-text-faint);
  border-top: 1px solid var(--ogb-border-soft);
  padding-top: 10px;
}

.ogb-principles {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
  gap: 14px;
  margin: 24px 0;
}
.ogb-principle {
  background: var(--ogb-bg-soft);
  border: 1px solid var(--ogb-border);
  border-radius: var(--ogb-radius-sm);
  padding: 20px;
}
.ogb-principle-num {
  font-family: var(--ogb-mono);
  font-size: 11px;
  color: var(--ogb-accent);
  font-weight: 700;
  letter-spacing: 0.1em;
  margin-bottom: 10px;
}
.ogb-principle h3 {
  font-size: 14px !important;
  margin: 0 0 8px !important;
  letter-spacing: -0.01em;
  border: 0 !important;
  padding: 0 !important;
}
.ogb-principle p {
  font-size: 12.5px;
  line-height: 1.6;
  color: var(--ogb-text-dim);
  margin: 0;
}
.ogb-principle em {
  color: var(--ogb-text);
  font-style: normal;
  font-weight: 650;
}

.ogb-cta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 20px;
  flex-wrap: wrap;
  background: var(--ogb-bg-soft);
  border: 1px solid var(--ogb-border);
  border-radius: var(--ogb-radius);
  padding: 22px 24px;
  margin-top: 36px;
}
.ogb-cta h3 {
  margin: 0 0 4px !important;
  font-size: 16px !important;
  border: 0 !important;
  padding: 0 !important;
}
.ogb-cta p {
  margin: 0;
}

@media (max-width: 640px) {
  .ogb-hero {
    padding: 54px 18px 40px;
  }
  .ogb-home {
    padding: 12px 18px 48px;
  }
}
</style>
