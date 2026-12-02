// The dataset is imported, not fetched: Vite inlines it at build time, so
// every page is statically rendered. A reader without JavaScript still sees
// the numbers, and a missing dataset fails the build instead of shipping an
// empty page that looks like "no results yet".
import raw from '../../public/data/dataset.json'

export const dataset = raw as any

export interface MetricDef {
  key: string
  label: string
  unit: string
  better: 'higher' | 'lower'
}

export const metrics: MetricDef[] = dataset.metrics || []

export const cells: Array<{
  scenario: string
  profile: string
  targets: string[]
  runs: number
  path: string
}> = dataset.cells || []

export const skipped: Array<{ run: string; reason: string }> = dataset.skipped || []

export function cellKey(scenario: string, profile: string) {
  return `${scenario}|${profile}`
}

export function datasetFor(scenario: string, profile: string) {
  return dataset.datasets?.[cellKey(scenario, profile)] || null
}

export const firstCell = cells[0] || null
