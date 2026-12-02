import DefaultTheme from 'vitepress/theme'
import type { Theme } from 'vitepress'
import './style.css'

import Leaderboard from './components/Leaderboard.vue'
import MetricGrid from './components/MetricGrid.vue'
import TargetCards from './components/TargetCards.vue'
import CaveatList from './components/CaveatList.vue'
import FunctionMatrix from './components/FunctionMatrix.vue'
import StatStrip from './components/StatStrip.vue'

export default {
  extends: DefaultTheme,
  enhanceApp({ app }) {
    app.component('Leaderboard', Leaderboard)
    app.component('MetricGrid', MetricGrid)
    app.component('TargetCards', TargetCards)
    app.component('CaveatList', CaveatList)
    app.component('FunctionMatrix', FunctionMatrix)
    app.component('StatStrip', StatStrip)
  },
} satisfies Theme
