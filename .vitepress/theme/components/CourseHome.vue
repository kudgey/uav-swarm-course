<script setup lang="ts">
/** Головна: карта курсу за блоками. */
import { withBase } from 'vitepress'
import { icon } from '../../look'

const BLOCKS = [
  {
    code: 'A',
    name: 'Рій як система',
    lead: 'Архітектура роєвої системи цілком, математика опису апарата й графа рою, класичні закони керування строєм і їхні межі.',
    items: [
      { id: '01', t: 'Вступ до роїв БПЛА' },
      { id: '02', t: 'Математичні основи роїв БПЛА' },
      { id: '03', t: 'Керування роєм: строї та топології' }
    ]
  },
  {
    code: 'B',
    name: 'Навчання з підкріпленням',
    lead: 'Постановка задачі навчання: одноагентна, багатоагентна, глибока. Що ламається при переході від таблиці до нейромережі.',
    items: [
      { id: '04', t: 'Навчання з підкріпленням: основи' },
      { id: '05', t: 'Глибоке навчання з підкріпленням: від DQN до PPO' },
      { id: '06', t: 'Багатоагентне навчання: моделі та виклики' },
      { id: '07', t: 'Глибоке навчання з підкріпленням для БПЛА' }
    ]
  },
  {
    code: 'C',
    name: 'Рій, що навчається',
    lead: 'Інваріантність до перестановки й розміру рою, централізоване навчання з децентралізованим виконанням, прикладні місії.',
    items: [
      { id: '08', t: 'Багатоагентний градієнт політики' },
      { id: '09', t: 'Багатоагентне навчання для роїв БПЛА' },
      { id: '10', t: 'Практика багатоагентного навчання' },
      { id: '11', t: 'Конкретні задачі роїв' }
    ]
  },
  {
    code: 'D',
    name: 'Надійність і реалізація',
    lead: 'Що робити, коли відмовляє привод, зникає канал або дрейфує барометр. Як це реалізувати й чесно виміряти.',
    items: [
      { id: '12', t: 'Безпека та робастність роїв БПЛА' },
      { id: '13', t: 'Реалізація та інструменти' }
    ]
  }
]

const SOURCES = [
  {
    a: 'Quan Quan',
    t: 'Introduction to Multicopter Design and Control',
    v: 'Springer, 2017',
    d: 'Системи координат, стійкість, запас керування, оцінювання стану, оцінювання справності та failsafe.'
  },
  {
    a: 'Albrecht, Christianos, Schäfer',
    t: 'Multi-Agent Reinforcement Learning: Foundations and Modern Approaches',
    v: 'MIT Press, 2024',
    d: 'Моделі ігор, концепції розв\'язку, централізоване навчання з децентралізованим виконанням, декомпозиція цінності.'
  },
  {
    a: 'Dorigo, Theraulaz, Trianni',
    t: 'Swarm Robotics: Past, Present, and Future',
    v: 'Proceedings of the IEEE, 2021',
    d: 'Означення рою, властивості роєвої поведінки, історія напряму, платформи.'
  },
  {
    a: 'Azar та ін.',
    t: 'Drone Deep Reinforcement Learning: A Review',
    v: 'Electronics, 2021',
    d: 'Таксономія методів, порівняння алгоритмів у польотних задачах.'
  },
  {
    a: 'Batra та ін.',
    t: 'Decentralized Control of Quadrotor Swarms with End-to-end Deep Reinforcement Learning',
    v: 'CoRL, 2021',
    d: 'Якірна робота модуля 09: вектор спостереження, масштабування, реальні польоти.'
  }
]
</script>

<template>
  <div class="uk-hero">
    <div class="uk-hero__eyebrow">КПІ ім. Ігоря Сікорського · магістратура · 2026/2027</div>
    <h1>Машинне навчання у <em>ройових системах БПЛА</em></h1>
    <p class="uk-hero__lead">
      Тринадцять модулів — від означення рою й математики його опису до навчених
      багатоагентних політик, їхніх меж і чесного вимірювання результату. Кожна
      тема проходить один і той самий шлях: задача рою → дані апарата →
      комунікація → алгоритм або навчена політика → код і симуляція →
      колективна поведінка → метрики й обмеження.
    </p>
    <p class="uk-hero__author">Kirill Riazanovskiy, PhD</p>
  </div>

  <section v-for="b in BLOCKS" :key="b.code" class="uk-sec">
    <h2 class="uk-sec__h">Блок {{ b.code }} · {{ b.name }}</h2>
    <p class="uk-sec__lead">{{ b.lead }}</p>
    <div class="uk-tiles">
      <a v-for="l in b.items" :key="l.id" class="uk-tile" :href="withBase(`/lectures/${l.id}`)">
        <span v-html="icon(l.id, 'lg')" />
        <span class="uk-tile__n">Модуль {{ l.id }}</span>
        <span class="uk-tile__t">{{ l.t }}</span>
      </a>
    </div>
  </section>

  <div class="uk-facts">
    <div class="uk-fact"><b>13</b><span>модулів</span></div>
    <div class="uk-fact"><b>18</b><span>пар</span></div>
    <div class="uk-fact"><b>5</b><span>лабораторних</span></div>
    <div class="uk-fact"><b>4</b><span>кредити ЄКТС</span></div>
  </div>

  <div class="uk-thesis">
    <p>
      Головна теза курсу, яку варто тримати в голові від першої лекції до останньої:
      <b>жодна властивість рою не з'являється автоматично</b> — ані масштабованість,
      ані відмовостійкість, ані безпека. Кожну треба спроєктувати, реалізувати
      й виміряти.
    </p>
    <p class="uk-thesis__links">
      <a :href="withBase('/labs')">Лабораторні роботи</a> ·
      <a :href="withBase('/docs/silabus.pdf')">Робоча програма дисципліни, PDF</a>
    </p>
  </div>

  <section class="uk-sources">
    <h2>Першоджерела</h2>
    <p class="uk-sources__lead">
      Основні твердження курсу спираються на ці роботи. Під кожним запозиченим
      рисунком у лекціях стоїть рядок «Джерело: …».
    </p>
    <ul>
      <li v-for="s in SOURCES" :key="s.t">
        <span class="uk-src__a">{{ s.a }}</span>
        <b>{{ s.t }}</b>
        <span class="uk-src__v">{{ s.v }}</span>
        <span class="uk-src__d">{{ s.d }}</span>
      </li>
    </ul>
  </section>
</template>

<style scoped>
.uk-hero__author {
  margin-top: 1.4rem;
  font-size: 15px;
  color: var(--vp-c-text-2);
}

/* блоки курсу: заголовок, одне речення і плитки модулів зі значками */
.uk-sec { margin-top: 56px; }
.vp-doc .uk-sec__h {
  margin: 0 0 6px; padding: 0; border: 0;
  font-size: 28px; line-height: 1.2; letter-spacing: -0.02em; font-weight: 700; color: var(--vp-c-text-1);
}
.uk-sec__lead { margin: 0 0 18px; font-size: 16px; line-height: 1.55; color: var(--vp-c-text-2); max-width: 760px; }
.uk-tiles { display: grid; grid-template-columns: repeat(auto-fill, minmax(232px, 1fr)); gap: 16px; }
.vp-doc a.uk-tile {
  display: flex; flex-direction: column; gap: 6px; min-height: 196px; padding: 22px 22px 20px;
  border-radius: 26px; background: var(--uk-card); box-shadow: var(--nd-shadow);
  color: var(--vp-c-text-1); text-decoration: none;
  transition: transform .18s ease, box-shadow .18s ease;
}
.vp-doc a.uk-tile:hover { transform: translateY(-2px); box-shadow: 0 2px 4px rgba(0, 0, 0, .04), 0 18px 44px rgba(20, 20, 60, .13); }
.uk-tile :deep(.ic) { margin-bottom: auto; }
.uk-tile__n { margin-top: 22px; font-size: 13.5px; font-weight: 600; color: var(--vp-c-text-3); }
.uk-tile__t { font-size: 19px; line-height: 1.25; font-weight: 680; letter-spacing: -0.01em; text-wrap: balance; }

.uk-facts {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 16px;
  margin: 56px 0 0;
}
.uk-fact { text-align: center; padding: 18px 12px; border-radius: 22px; background: var(--uk-card); box-shadow: var(--nd-shadow); }
.uk-fact b {
  display: block;
  font-size: 34px;
  line-height: 1.1;
  font-weight: 720;
  letter-spacing: -0.02em;
  color: var(--uk-accent);
  font-variant-numeric: tabular-nums;
}
.uk-fact span { font-size: 14px; color: var(--vp-c-text-3); }

.uk-thesis {
  margin-top: 28px;
  padding: 22px 26px;
  border-radius: 24px;
  background: var(--uk-accent-soft);
  font-size: 17px;
  line-height: 1.6;
  color: var(--vp-c-text-1);
}
.uk-thesis p { margin: 0; }
.uk-thesis__links { margin-top: 12px !important; font-size: 15.5px; }

.uk-sources { margin-top: 56px; }
.vp-doc .uk-sources h2 {
  font-size: 28px; font-weight: 700; letter-spacing: -0.02em; color: var(--vp-c-text-1);
  margin: 0; border: 0; padding: 0;
}
.uk-sources__lead { font-size: 16px; color: var(--vp-c-text-2); margin: 6px 0 18px; max-width: 760px; }
.uk-sources ul { list-style: none; padding: 0; margin: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 16px; }
.uk-sources li {
  margin: 0; padding: 18px 20px; border-radius: 22px; background: var(--uk-card); box-shadow: var(--nd-shadow);
  font-size: 15px; line-height: 1.5;
}
.uk-src__a { display: block; font-size: 13.5px; font-weight: 600; color: var(--uk-accent); margin-bottom: 2px; }
.uk-sources li b { font-weight: 650; color: var(--vp-c-text-1); }
.uk-src__v { color: var(--vp-c-text-3); font-size: 14px; }
.uk-src__v::before { content: ' · '; }
.uk-src__d { display: block; margin-top: 6px; color: var(--vp-c-text-2); }

@media (max-width: 640px) {
  .uk-tiles { grid-template-columns: 1fr; gap: 12px; }
  .vp-doc a.uk-tile { min-height: 0; flex-direction: row; flex-wrap: wrap; align-items: center; column-gap: 14px; padding: 16px 18px; }
  .uk-tile :deep(.ic) { margin: 0; width: 48px; height: 48px; border-radius: 14px; }
  .uk-tile__n { margin: 0; flex: 1 1 auto; }
  .uk-tile__t { flex-basis: 100%; font-size: 17.5px; }
  .vp-doc .uk-sec__h, .vp-doc .uk-sources h2 { font-size: 24px; }
  .uk-sources ul { grid-template-columns: 1fr; }
}
</style>
