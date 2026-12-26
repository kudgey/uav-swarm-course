import { defineConfig } from 'vitepress'
import { existsSync, readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { lookKey } from './look'
import { labsMenu } from './labs'
import { selfcheck } from './selfcheck'
import { ogHead, ogText } from './og'

// base потрібен і поза themeConfig — теги <head> не проходять через withBase.
const base = process.env.BASE ?? '/'

// Лекції, для яких є повноекранна презентація (slides/NN.md): на їхніх сторінках стоїть кнопка «Презентація».
const root = fileURLToPath(new URL('..', import.meta.url))
const slides = Array.from({ length: 13 }, (_, i) => String(i + 1).padStart(2, '0'))
  .filter(n => existsSync(`${root}slides/${n}.md`) && !/^slides: \[\]$/m.test(readFileSync(`${root}slides/${n}.md`, 'utf8')))   // порожня заготовка — ще не презентація

// Сцена презентації — завжди 1280 × 720 і лише масштабується. Мобільні правила віджетів дивляться на ширину
// телефона й перебудовували б її, тож усередині презентації (html.dk-on) вони не діють.
// :where() не додає ваги селектору, тому на звичайних сторінках нічого не змінюється.
const deckKeepsLayout = {
  postcssPlugin: 'deck-keeps-layout',
  Once(css: any) {
    const file = css.source?.input.file || ''
    if (!file.includes('/theme/') || file.includes('node_modules') || file.includes('/deck/')) return
    css.walkAtRules('media', (at: any) => {
      if (!/max-width:\s*[1-7]?\d\dpx/.test(at.params)) return
      at.walkRules((r: any) => {
        r.selectors = r.selectors.map((s: string) => /^(html|:root|\.dark)\b/.test(s) ? s : `:where(html:not(.dk-on)) ${s}`)
      })
    })
  }
}

const CYR = /(?:<text data-variant="[\w-]+" transform="[^"]*scale\(1,-1\)" font-size="[\d.]+px" font-family="serif">[^<]*<\/text>){2,}/g

export default defineConfig({
  title: 'Рої БПЛА та машинне навчання',
  description:
    'Магістерський курс: машинне навчання у ройових системах безпілотних апаратів. КПІ ім. Ігоря Сікорського, спеціальність F3.',
  lang: 'uk-UA',
  // GitHub Pages у підкаталозі вимагає base='/<репозиторій>/'.
  // Задається змінною оточення, щоб той самий код працював і на власному домені.
  // Той самий base потрібен і для тегів у <head>: вони не проходять через withBase.
  base,
  cleanUrls: true,
  // .ipynb VitePress вважає маршрутом і не знаходить сторінки, хоча файл
  // лежить у public/. Дозволяємо саме цей шлях, решту посилань і далі перевіряє.
  ignoreDeadLinks: [/\.ipynb$/],
  // README — службовий файл репозиторію, не сторінка курсу.
  srcExclude: ['README.md'],
  // Клас сторінки: nd — новий вигляд, t-NN — кольори модуля (theme/look.css, tools/gen_look.py).
  transformHead: ({ pageData }) => ogHead(pageData),
  transformPageData(page) {
    page.description = ogText(page)
    // картки «Попередній / Наступний модуль» — лише між лекціями
    if (page.relativePath === 'lectures/01.md') page.frontmatter.prev = false
    if (page.relativePath === 'labs.md') page.frontmatter.prev = page.frontmatter.next = false
    if (page.frontmatter.layout !== 'deck') page.frontmatter.pageClass = `nd t-${lookKey(page.relativePath)}`
  },
  markdown: {
    math: true,
    lineNumbers: true,
    theme: { light: 'github-light', dark: 'github-dark' },
    image: { lazyLoading: true },
    // MathJax ставить кожну кириличну літеру окремо з кроком 600, і «верт» розповзається; зшиваємо слово в один напис.
    config(md) {
      selfcheck(md)
      // рядок «Спочатку прочитайте / Продовження теми» — після заголовка лекції та її вступу
      md.core.ruler.push('lecture_links', state => {
        if (!/^lectures\/\d\d\.md$/.test(state.env?.relativePath ?? '')) return
        const ts = state.tokens, h = ts.findIndex(t => t.type === 'heading_close' && t.tag === 'h1')
        if (h < 0) return
        const i = ts[h + 1]?.type === 'paragraph_open' ? ts.findIndex((t, k) => k > h && t.type === 'paragraph_close') : h
        const t = new state.Token('html_block', '', 0)
        t.content = '<LectureLinks />\n'
        ts.splice(i + 1, 0, t)
      })
      for (const k of ['math_inline', 'math_block']) {
        const old = md.renderer.rules[k]
        if (old) md.renderer.rules[k] = (...a) => old(...a).replace(CYR, run => {
          const word = [...run.matchAll(/>([^<]*)<\/text>/g)].map(m => m[1]).join('')
          return run.slice(0, run.indexOf('>') + 1) + word + '</text>'
        })
      }
    }
  },
  head: [
    // Згорнуті бічні меню (PanelToggle.vue): клас ставимо до першого малювання сторінки.
    ['script', {}, `try{for(const c of ['uk-noleft','uk-noright'])localStorage.getItem(c)&&document.documentElement.classList.add(c)}catch{}`],
    ['link', { rel: 'icon', href: base + 'favicon.ico', sizes: '32x32' }],
    ['link', { rel: 'icon', type: 'image/svg+xml', href: base + 'favicon.svg' }],
    ['link', { rel: 'apple-touch-icon', href: base + 'apple-touch-icon.png' }],
    ['meta', { name: 'theme-color', content: '#f5f5f7' }],
  ],
  themeConfig: {
    slides,
    outline: { level: [2, 3], label: 'На цій сторінці' },
    nav: [
      { text: 'Лекції', link: '/lectures/01', activeMatch: '^/lectures/' },
      { text: 'Лабораторні', link: '/labs', activeMatch: '^/labs' }
    ],
    sidebar: labsMenu([
      {
        text: 'Курс',
        items: [
          { text: 'Огляд і структура', link: '/' },
          { text: 'Лабораторні роботи', link: '/labs' }
        ]
      },
      {
        text: 'Блок A · Рій як система',
        collapsed: false,
        items: [
          { text: '01 · Вступ до роїв БПЛА', link: '/lectures/01' },
          { text: '02 · Математичні основи роїв БПЛА', link: '/lectures/02' },
          { text: '03 · Керування роєм: строї та топології', link: '/lectures/03' }
        ]
      },
      {
        text: 'Блок B · Навчання з підкріпленням',
        collapsed: false,
        items: [
          { text: '04 · Навчання з підкріпленням: основи', link: '/lectures/04' },
          { text: '05 · Глибоке навчання з підкріпленням: від DQN до PPO', link: '/lectures/05' },
          { text: '06 · Багатоагентне навчання: моделі та виклики', link: '/lectures/06' },
          { text: '07 · Глибоке навчання з підкріпленням для БПЛА', link: '/lectures/07' }
        ]
      },
      {
        text: 'Блок C · Рій, що навчається',
        collapsed: false,
        items: [
          { text: '08 · Багатоагентний градієнт політики', link: '/lectures/08' },
          { text: '09 · Багатоагентне навчання для роїв БПЛА', link: '/lectures/09' },
          { text: '10 · Практика багатоагентного навчання', link: '/lectures/10' },
          { text: '11 · Конкретні задачі роїв', link: '/lectures/11' }
        ]
      },
      {
        text: 'Блок D · Надійність і реалізація',
        collapsed: false,
        items: [
          { text: '12 · Безпека та робастність роїв БПЛА', link: '/lectures/12' },
          { text: '13 · Реалізація та інструменти', link: '/lectures/13' }
        ]
      }
    ]),
    docFooter: { prev: 'Попередній модуль', next: 'Наступний модуль' },
    darkModeSwitchLabel: 'Тема',
    lightModeSwitchTitle: 'Світла тема',
    darkModeSwitchTitle: 'Темна тема',
    sidebarMenuLabel: 'Розділи',
    returnToTopLabel: 'Догори',
    search: {
      provider: 'local',
      options: {
        translations: {
          button: { buttonText: 'Пошук', buttonAriaLabel: 'Пошук' },
          modal: {
            noResultsText: 'Нічого не знайдено',
            resetButtonTitle: 'Очистити',
            footer: {
              selectText: 'вибрати',
              navigateText: 'навігація',
              closeText: 'закрити'
            }
          }
        }
      }
    },
    footer: {
      message:
        'Матеріали курсу. Схеми із зовнішніх джерел належать їхнім авторам — посилання під кожною ілюстрацією.',
      copyright: 'КПІ ім. Ігоря Сікорського · спеціальність F3 · 2026/2027'
    }
  },
  vite: { server: { fs: { allow: ['..'] } }, css: { postcss: { plugins: [deckKeepsLayout] } } }
})
