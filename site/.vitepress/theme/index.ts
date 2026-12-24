import DefaultTheme from 'vitepress/theme'
import type { Theme } from 'vitepress'
import './style.css'

import ResultsTable from './components/ResultsTable.vue'
import LatencyTable from './components/LatencyTable.vue'
import LostRecordsTable from './components/LostRecordsTable.vue'

export default {
  extends: DefaultTheme,
  enhanceApp({ app }) {
    app.component('ResultsTable', ResultsTable)
    app.component('LatencyTable', LatencyTable)
    app.component('LostRecordsTable', LostRecordsTable)
  },
} satisfies Theme
