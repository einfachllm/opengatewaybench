import { defineConfig } from 'vitepress'

// The site is a project page on GitHub Pages: https://<org>.github.io/opengatewaybench/
// `base` must match the repository name or every asset 404s in production.
export default defineConfig({
  title: 'Open Gateway Bench',
  description:
    'Transparent, reproducible performance numbers for open-source AI gateways. Every number traceable to a run, a commit and a pinned image.',
  base: '/opengatewaybench/',
  cleanUrls: true,
  // site/public/raw holds the published run directories verbatim, including
  // their report.md files. They are data, not site pages: exclude them from
  // the page graph and from the dead-link check (they link to sibling
  // repetition reports that only exist in the harness's own layout).
  srcExclude: ['public/raw/**'],
  ignoreDeadLinks: [/^(\.\/)?r\d+\/report/, /^(\.\/)?report/],
  lastUpdated: true,
  // Dark first, but both faces are first-class: the theme ships a light
  // palette in :root and the dark one under .dark, and the nav toggle picks
  // either without a reload.
  appearance: 'dark',

  head: [
    ['link', { rel: 'icon', type: 'image/svg+xml', href: '/opengatewaybench/favicon.svg' }],
    // The browser chrome colour follows the OS preference; the in-page toggle
    // only changes the document, so the media queries are the honest hint.
    ['meta', { name: 'theme-color', content: '#ffffff', media: '(prefers-color-scheme: light)' }],
    ['meta', { name: 'theme-color', content: '#0b0d12', media: '(prefers-color-scheme: dark)' }],
    ['meta', { property: 'og:title', content: 'Open Gateway Bench' }],
    [
      'meta',
      { property: 'og:description', content: 'Reproducible performance comparison of open-source AI gateways. Raw data attached.' },
    ],
  ],

  themeConfig: {
    logo: '/favicon.svg',
    siteTitle: 'Open Gateway Bench',
    nav: [
      { text: 'Results', link: '/results' },
      { text: 'Methodology', link: '/methodology' },
      { text: 'Raw data', link: '/raw-data' },
    ],
    socialLinks: [{ icon: 'github', link: 'https://github.com/einfachllm/opengatewaybench' }],
    footer: {
      message: 'Open source. Numbers with their receipts.',
      copyright: 'Released under the MIT License',
    },
    outline: { level: [2, 3] },
    externalLinkIcon: true,
  },
})
