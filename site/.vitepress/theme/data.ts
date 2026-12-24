// The dataset is imported, not fetched: Vite inlines it at build time, so every
// page is statically rendered, and a missing dataset fails the build.
import raw from '../../public/data/dataset.json'
import type { Run } from './lib'

export const dataset = raw as any
export const cells: Array<{ scenario: string; profile: string; targets: string[]; path: string }> =
  dataset.cells || []

/**
 * p99 of one streamed answer when the gateway adds nothing measurable: the
 * level the fastest gateways share at 500 and 1,000 streams in both streaming
 * tests (2,447 to 2,460 ms). Not a direct run without a gateway.
 */
export const STREAM_REFERENCE_MS = 2450
export const STREAM_TESTS = ['13-chat-stream-concurrency.js', '17-messages-stream-concurrency.js']

export const TESTS = [
  { id: '13-chat-stream-concurrency.js', name: 'Streaming', unit: 'open streams', limit: 'p99 ≤ 3 s',
    text: 'OpenAI chat completions with stream: true. The number is how many answers stream at the same time. Each answer takes about 2.45 s because the simulated model sends it slowly, like a real one.' },
  { id: '17-messages-stream-concurrency.js', name: 'Messages', unit: 'open streams', limit: 'p99 ≤ 3 s',
    text: 'The same streaming test through the Anthropic Messages API. Some gateways translate every request and answer between the Anthropic and OpenAI formats, others pass them through unchanged, which is less work.' },
  { id: '03-ramp-to-break.js', name: 'Ramp', unit: 'req/s', limit: 'p99 ≤ 25 ms',
    text: 'Small chat requests at a rising rate.' },
  { id: '04-agentic-payloads.js', name: 'Agentic', unit: 'req/s', limit: 'p99 ≤ 50 ms',
    text: 'Chat requests of 64 KB with 24 tools and a long history, at a rising rate.' },
  { id: '12-failover-chaos.js', name: 'Failover', unit: 'errors · p99', limit: '500 req/s',
    text: 'The main model fails 20% of the time and a healthy second model is configured. The number is what the client still sees.' },
]

export function runFor(scenario: string, target: string, tier: string): Run | undefined {
  return dataset.datasets?.[`${scenario}|capacity`]?.runs.find(
    (r: Run) => r.base_target === target && r.tier === tier,
  )
}

/** Gateways of a tier: most levels passed first, alphabetical on a tie. */
export function gatewaysIn(tier: string): string[] {
  const names = new Set<string>()
  for (const d of Object.values(dataset.datasets || {}) as any[])
    for (const r of d.runs) if (r.tier === tier) names.add(r.base_target)
  const passed = (t: string) =>
    TESTS.reduce((sum, test) => {
      const ramp = runFor(test.id, t, tier)?.ramp
      if (!ramp) return sum
      const steps = ramp.best.map((b) => (b === null ? 0 : ramp.levels.indexOf(b) + 1))
      return sum + steps.reduce((a, b) => a + b, 0) / steps.length / ramp.levels.length
    }, 0)
  return [...names].sort((a, b) => passed(b) - passed(a) || a.localeCompare(b))
}
