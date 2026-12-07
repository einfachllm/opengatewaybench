import { defineConfig } from 'vitepress'

// The site is a project page on GitHub Pages: https://<org>.github.io/opengatewaybench/
// `base` must match the repository name or every asset 404s in production.
export default defineConfig({
  title: 'Open Gateway Bench',
  description: 'Reproducible performance numbers for open-source AI gateways, with the raw data attached.',
  base: '/opengatewaybench/',
  cleanUrls: true,
  // site/public/raw holds the published run directories verbatim, including
  // their report.md files. They are data, not site pages: exclude them from
  // the page graph and from the dead-link check (they link to sibling
  // repetition reports that only exist in the harness's own layout).
  srcExclude: ['public/raw/**'],
  ignoreDeadLinks: [/^(\.\/)?r\d+\/report/, /^(\.\/)?report/],
  lastUpdated: true,
  // The theme is dark-only: every component is styled against the dark
  // palette, so a light toggle would render dark cards on a white page.
  appearance: 'force-dark',

  head: [
    ['link', { rel: 'icon', type: 'image/svg+xml', href: '/opengatewaybench/favicon.svg' }],
    ['meta', { name: 'theme-color', content: '#0b0d12' }],
    ['meta', { property: 'og:title', content: 'Open Gateway Bench' }],
    ['meta', { property: 'og:description', content: 'Reproducible performance comparison of open-source AI gateways. Raw data attached.' }],
  ],

  themeConfig: {
    logo: '/favicon.svg',
    siteTitle: 'Open Gateway Bench',
    nav: [
      { text: 'Results', link: '/results', activeMatch: '^/results' },
      { text: 'Gateways', link: '/targets', activeMatch: '^/targets' },
      { text: 'Methodology', link: '/methodology', activeMatch: '^/methodology' },
      { text: 'Changelog', link: '/changelog', activeMatch: '^/changelog' },
      { text: 'Raw data', link: '/raw-data', activeMatch: '^/raw-data' },
    ],
    socialLinks: [{ icon: 'github', link: 'https://github.com/einfachllm/opengatewaybench' }],
    footer: {
      message: 'Open source · MIT License',
    },
    outline: { level: 2, label: 'On this page' },
    docFooter: { prev: false, next: false },
    externalLinkIcon: true,
  },
})
