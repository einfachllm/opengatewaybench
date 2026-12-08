import DefaultTheme from 'vitepress/theme'
import type { Theme } from 'vitepress'
import './style.css'

import Leaderboard from './components/Leaderboard.vue'
import MetricChart from './components/MetricChart.vue'
import Takeaways from './components/Takeaways.vue'
import TargetCards from './components/TargetCards.vue'
import CaveatList from './components/CaveatList.vue'
import StatStrip from './components/StatStrip.vue'
import TierSwitch from './components/TierSwitch.vue'
import CoverageMatrix from './components/CoverageMatrix.vue'

export default {
  extends: DefaultTheme,
  enhanceApp({ app }) {
    app.component('Leaderboard', Leaderboard)
    app.component('MetricChart', MetricChart)
    app.component('Takeaways', Takeaways)
    app.component('TargetCards', TargetCards)
    app.component('CaveatList', CaveatList)
    app.component('StatStrip', StatStrip)
    app.component('TierSwitch', TierSwitch)
    app.component('CoverageMatrix', CoverageMatrix)
  },
} satisfies Theme
