import { h, defineAsyncComponent, defineComponent } from 'vue'
import DefaultTheme from 'vitepress/theme'
import { useData, type Theme } from 'vitepress'

import '@fontsource/ibm-plex-sans/400.css'
import '@fontsource/ibm-plex-sans/500.css'
import '@fontsource/ibm-plex-sans/600.css'
import '@fontsource/ibm-plex-serif/400.css'
import '@fontsource/jetbrains-mono/400.css'
import './style.css'
import './look.css'
import './design.css'
import './glass.css'
import './common.css'      // спільний вигляд чотирьох курсів
import './labs.css'        // сторінки лабораторних, теж спільні

import CourseHome from './components/CourseHome.vue'
import Figure from './components/Figure.vue'
import Flow from './components/Flow.vue'
import BoidsLab from './components/BoidsLab.vue'
import ConsensusLab from './components/ConsensusLab.vue'
import PotentialFieldLab from './components/PotentialFieldLab.vue'
import ConnectivityLab from './components/ConnectivityLab.vue'
import GridWorldLab from './components/GridWorldLab.vue'
import MatrixGameLab from './components/MatrixGameLab.vue'
import RobustnessLab from './components/RobustnessLab.vue'
import EpsilonLab from './components/EpsilonLab.vue'
import DelayLab from './components/DelayLab.vue'
import VoronoiLab from './components/VoronoiLab.vue'
import RunOutput from './components/RunOutput.vue'
import CodeFold from './components/CodeFold.vue'
import PPOClipLab from './components/PPOClipLab.vue'
import MarsSweepLab from './components/MarsSweepLab.vue'
import LectureLinks from './components/LectureLinks.vue'
import PresButton from './components/PresButton.vue'
import LabHead from './components/LabHead.vue'
import LabLinks from './components/LabLinks.vue'
import LabNav from './components/LabNav.vue'
import LabRel from './components/LabRel.vue'
import LabSteps from './components/LabSteps.vue'
import PanelToggle from './components/PanelToggle.vue'
import Deck from './deck/Deck.vue'
import Slide from './deck/Slide.vue'

export default {
  extends: DefaultTheme,
  // Кнопка режиму презентації монтується глобально, а не вручну на сторінці:
  // так вона доступна й на головній, і на кожній лекції.
  // Новий вигляд: кольорова пляма вгорі (aura), над заголовком лекції — кнопка «Презентація».
  Layout: defineComponent({
    setup() {
      const { frontmatter } = useData()
      // Повноекранна презентація — окрема сторінка /slides/NN зі своїм макетом (layout: deck).
      return () => frontmatter.value.layout === 'deck' ? h(Deck) : h(DefaultTheme.Layout, null, {
        'layout-top': () => h('div', { class: 'aura', 'aria-hidden': 'true' }),
        'nav-bar-content-before': () => h(PanelToggle, { side: 'left' }),
        'nav-bar-content-after': () => h(PanelToggle, { side: 'right' }),
        'doc-before': () => h(PresButton)
      })
    }
  }),
  enhanceApp({ app }) {
    app.component('CourseHome', CourseHome)
    app.component('Figure', Figure)
    app.component('LabHead', LabHead)
    app.component('LabLinks', LabLinks)
    app.component('LabNav', LabNav)
    app.component('LabRel', LabRel)
    app.component('LabSteps', LabSteps)
    app.component('LectureLinks', LectureLinks)
    app.component('Flow', Flow)
    app.component('BoidsLab', BoidsLab)
    app.component('ConsensusLab', ConsensusLab)
    app.component('PotentialFieldLab', PotentialFieldLab)
    app.component('ConnectivityLab', ConnectivityLab)
    app.component('GridWorldLab', GridWorldLab)
    app.component('MatrixGameLab', MatrixGameLab)
    app.component('RobustnessLab', RobustnessLab)
    app.component('EpsilonLab', EpsilonLab)
    app.component('DelayLab', DelayLab)
    app.component('VoronoiLab', VoronoiLab)
    app.component('RunOutput', RunOutput)
    app.component('CodeFold', CodeFold)
    app.component('PPOClipLab', PPOClipLab)
    app.component('MarsSweepLab', MarsSweepLab)
    // віджети з великими записаними даними вантажаться окремо, лише на своїй сторінці
    app.component('DQNLoopLab', defineAsyncComponent(() => import('./components/DQNLoopLab.vue')))
    app.component('HoverFlightLab', defineAsyncComponent(() => import('./components/HoverFlightLab.vue')))
    app.component('PolicyFlightLab', defineAsyncComponent(() => import('./components/PolicyFlightLab.vue')))
    app.component('PolicyStepLab', defineAsyncComponent(() => import('./components/PolicyStepLab.vue')))
    app.component('PolicyOutputLab', defineAsyncComponent(() => import('./components/PolicyOutputLab.vue')))
    app.component('IQLStepLab', defineAsyncComponent(() => import('./components/IQLStepLab.vue')))
    app.component('CorridorLab', defineAsyncComponent(() => import('./components/CorridorLab.vue')))
    app.component('CargoLab', defineAsyncComponent(() => import('./components/CargoLab.vue')))
    app.component('SwarmLab', defineAsyncComponent(() => import('./components/SwarmLab.vue')))
    app.component('Slide', Slide)
  }
} satisfies Theme
