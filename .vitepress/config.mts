import { defineConfig } from 'vitepress'
import { icon, lookKey } from './look'

// base потрібен і поза themeConfig — теги <head> не проходять через withBase.
const base = process.env.BASE ?? '/'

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
  transformPageData(page) {
    page.frontmatter.pageClass = `nd t-${lookKey(page.relativePath)}`
  },
  markdown: {
    math: true,
    lineNumbers: true,
    theme: { light: 'github-light', dark: 'github-dark' },
    image: { lazyLoading: true }
  },
  head: [
    ['link', { rel: 'icon', type: 'image/svg+xml', href: base + 'favicon.svg' }],
    ['meta', { name: 'theme-color', content: '#f5f5f7' }],
    ['meta', { property: 'og:title', content: 'Машинне навчання у ройових системах БПЛА' }]
  ],
  themeConfig: {
    outline: { level: [2, 3], label: 'На цій сторінці' },
    nav: [
      { text: 'Лекції', link: '/lectures/01' },
      { text: 'Лабораторні', link: '/labs' }
    ],
    sidebar: [
      {
        text: 'Курс',
        items: [
          { text: `${icon('home')}<span class="tx">Огляд і структура</span>`, link: '/' },
          { text: `${icon('labs')}<span class="tx">Лабораторні роботи</span>`, link: '/labs' }
        ]
      },
      {
        text: 'Блок A · Рій як система',
        collapsed: false,
        items: [
          { text: `${icon('01')}<span class="tx">01 · Вступ до роїв БПЛА</span>`, link: '/lectures/01' },
          { text: `${icon('02')}<span class="tx">02 · Математичні основи роїв БПЛА</span>`, link: '/lectures/02' },
          { text: `${icon('03')}<span class="tx">03 · Керування роєм: строї та топології</span>`, link: '/lectures/03' }
        ]
      },
      {
        text: 'Блок B · Навчання з підкріпленням',
        collapsed: false,
        items: [
          { text: `${icon('04')}<span class="tx">04 · Навчання з підкріпленням: основи</span>`, link: '/lectures/04' },
          { text: `${icon('05')}<span class="tx">05 · Глибоке навчання з підкріпленням: від DQN до PPO</span>`, link: '/lectures/05' },
          { text: `${icon('06')}<span class="tx">06 · Багатоагентне навчання: моделі та виклики</span>`, link: '/lectures/06' },
          { text: `${icon('07')}<span class="tx">07 · Глибоке навчання з підкріпленням для БПЛА</span>`, link: '/lectures/07' }
        ]
      },
      {
        text: 'Блок C · Рій, що навчається',
        collapsed: false,
        items: [
          { text: `${icon('08')}<span class="tx">08 · Багатоагентний градієнт політики</span>`, link: '/lectures/08' },
          { text: `${icon('09')}<span class="tx">09 · Багатоагентне навчання для роїв БПЛА</span>`, link: '/lectures/09' },
          { text: `${icon('10')}<span class="tx">10 · Практика багатоагентного навчання</span>`, link: '/lectures/10' },
          { text: `${icon('11')}<span class="tx">11 · Конкретні задачі роїв</span>`, link: '/lectures/11' }
        ]
      },
      {
        text: 'Блок D · Надійність і реалізація',
        collapsed: false,
        items: [
          { text: `${icon('12')}<span class="tx">12 · Безпека та робастність роїв БПЛА</span>`, link: '/lectures/12' },
          { text: `${icon('13')}<span class="tx">13 · Реалізація та інструменти</span>`, link: '/lectures/13' }
        ]
      }
    ],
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
  vite: { server: { fs: { allow: ['..'] } } }
})
