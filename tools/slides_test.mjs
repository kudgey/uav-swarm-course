// Браузерна перевірка повноекранного показу: node tools/slides_test.mjs 09 [тека для знімків] [--dark]
// Перенесено з курсу IMD. Перед запуском: npm run build і сервер із dist (CHECK_URL, типово :4173). Проходить показ клавішею → (одне натискання — один повний екран) і перевіряє на кожному:
// нічого не виходить за край сцени, не перекриває заголовок і підпис, текст ≥ 14 px сцени,
// зображення завантажилися, у консолі немає помилок. Далі: ← назад, огляд, #sN після перезавантаження, Escape.
// VIEW=390x844 — той самий прохід на екрані телефона: розкладка сцени має лишитися такою самою.
import { CHROME as chrome } from './browser.mjs'
import { createRequire } from 'node:module'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
// puppeteer-core у цьому проєкті не встановлено: беремо з сусіднього курсу або з PUPPETEER_FROM
const puppeteer = createRequire(process.env.PUPPETEER_FROM || path.resolve(ROOT, '../../IMD Course/course-site/package.json'))('puppeteer-core')

const [num, dir] = process.argv.slice(2).filter(a => !a.startsWith('--'))
const dark = process.argv.includes('--dark')
const base = process.env.CHECK_URL || 'http://localhost:4173'
const b = await puppeteer.launch({ executablePath: chrome, headless: 'new', args: ['--hide-scrollbars'] })
const p = await b.newPage()
const bad = [], errs = []
p.on('console', m => m.type() === 'error' && !m.location().url?.endsWith('favicon.ico') && errs.push(m.text().slice(0, 200)))
p.on('pageerror', e => errs.push(String(e).slice(0, 200)))
p.on('response', r => r.status() >= 400 && !r.url().endsWith('favicon.ico') && errs.push(`${r.status()} ${r.url()}`))
const [VW, VH] = (process.env.VIEW || '1280x720').split('x').map(Number), phone = VW < 1000
const size = { width: VW, height: VH, isMobile: phone, hasTouch: phone }
await p.setViewport(size)
await p.evaluateOnNewDocument(d => localStorage.setItem('vitepress-theme-appearance', d ? 'dark' : 'light'), dark)
await p.goto(`${base}/slides/${num}`, { waitUntil: 'networkidle0' })
await p.addStyleTag({ content: '.dk *, .dk-slide { transition: none !important; animation: none !important }' })
if (dir) fs.mkdirSync(dir, { recursive: true })

const look = () => p.evaluate(() => {
  const s = document.querySelector('.dk-cell.cur'), r = []
  if (!s) return { n: 0, r: ['немає поточного екрана'] }
  const slide = s.querySelector('.dk-slide').getBoundingClientRect(), sc = slide.width / 1280     // пороги — у пікселях сцени
  const head = s.querySelector('header')?.getBoundingClientRect(), cap = s.querySelector('.dk-cap')?.getBoundingClientRect()
  const num = s.querySelector('.dk-slide > footer')       // номер екрана стоїть у рядку розділу, у смузі шапки
  const vis = el => { const c = getComputedStyle(el); return c.visibility !== 'hidden' && c.display !== 'none' && Number(c.opacity) > 0.05 }
  const seen = new Set()
  const say = m => { if (!seen.has(m) && seen.size < 6) { seen.add(m); r.push(m) } }
  const walk = document.createTreeWalker(s, NodeFilter.SHOW_TEXT)
  while (walk.nextNode()) {
    const t = walk.currentNode, el = t.parentElement
    if (!t.data.trim() || !el || el.closest('mjx-assistive-mml, style, script') || !vis(el)) continue
    const range = document.createRange(); range.selectNodeContents(t)
    const q = range.getBoundingClientRect(); if (!q.width) continue
    const name = t.data.trim().slice(0, 32)
    if (q.right > slide.right - 12 * sc || q.left < slide.left + 12 * sc || q.bottom > slide.bottom - 8 * sc || q.top < slide.top + 4 * sc) say(`за краєм: «${name}»`)
    if (head && !el.closest('header') && !num?.contains(el) && q.top < head.bottom + 4 * sc) say(`на заголовку: «${name}»`)
    if (cap && !el.closest('.dk-cap') && q.bottom > cap.top + 3 * sc && q.top < cap.bottom - 3 * sc && q.right > cap.left + 3 * sc && q.left < cap.right - 3 * sc) say(`на підписі: «${name}»`)
    const svg = el.closest('svg:not(mjx-container svg)'), k = svg && svg.viewBox.baseVal.width ? svg.getBoundingClientRect().width / svg.viewBox.baseVal.width / sc : (el.closest('.dk-zoom') ? parseFloat(getComputedStyle(el.closest('.dk-zoom')).zoom) || 1 : 1)
    const px = parseFloat(getComputedStyle(el).fontSize) * k
    if (px < 13 && !el.closest('mjx-container')) say(`дрібно ${px.toFixed(1)} px: «${name}»`)
  }
  if (num && vis(num)) {                                   // номер не накриває розділ, заголовок і вміст: порівнюємо самі рядки тексту, а не блок шапки з відступом
    const lines = n => { const g = document.createRange(); g.selectNodeContents(n); return [...g.getClientRects()].filter(q => q.width) }
    const own = lines(num), hit = q => own.some(o => q.right > o.left + sc && q.left < o.right - sc && q.bottom > o.top + 2 * sc && q.top < o.bottom - 2 * sc)
    const w = document.createTreeWalker(s, NodeFilter.SHOW_TEXT)
    while (w.nextNode()) {
      const t = w.currentNode, el = t.parentElement
      if (t.data.trim() && el && !num.contains(el) && !el.closest('mjx-assistive-mml, style, script') && vis(el) && lines(t).some(hit)) say(`номер екрана на тексті: «${t.data.trim().slice(0, 32)}»`)
    }
    for (const e of s.querySelectorAll('img, canvas, table, pre, input, button, mjx-container > svg, .dk-widget svg, .dk-tile')) if (vis(e) && hit(e.getBoundingClientRect())) say(`номер екрана на вмісті: ${e.tagName.toLowerCase()}`)
  }
  for (const f of s.querySelectorAll('.dk-formula .f, .dk-cols > div, .dk-tile, .dk-pair > div, .dk-chain > div, .dk-map .row > div, .dk-flow > div, .dk-terms > div, td')) {   // формула чи довге слово не вилазить зі своєї рамки
    const b = f.getBoundingClientRect()
    for (const e of f.querySelectorAll('mjx-container, .h, .t, .d')) if (vis(e) && (e.scrollWidth > e.clientWidth + 2 && !e.matches('mjx-container') || e.getBoundingClientRect().right > b.right + 2)) say(`не вміщається в рамку: ${e.textContent.trim().slice(0, 28) || 'формула'}`)
    for (const e of f.querySelectorAll('mjx-container > svg, mjx-container > mjx-math')) if (vis(e)) { const q = e.getBoundingClientRect(); if (q.right > b.right + 2 || q.left < b.left - 2) say('формула вилазить за рамку') }
  }
  for (const e of s.querySelectorAll('img, canvas, .dk-widget svg, .dk-tile, .dk-pair > div, .dk-chain, table, pre, input, button, .dk-formula, .dk-formula .f, .dk-terms, .dk-map, .dk-flow, .dk-plan')) {   // картинка чи плитка не налазить на заголовок і не виходить за край
    const q = e.getBoundingClientRect(); if (!q.width || !vis(e) || e.closest('header')) continue
    const name = e.tagName.toLowerCase() + ' ' + (e.getAttribute('src') || e.textContent.trim()).split('/').pop().slice(0, 28)
    if (head && q.top < head.bottom + 4 * sc) say(`на заголовку: ${name}`)
    if (q.bottom > slide.bottom + 1 || q.right > slide.right + 1 || q.left < slide.left - 1) say(`за краєм: ${name}`)
  }
  for (const box of s.querySelectorAll('.dk-formula, .dk-terms, .dk-map, .dk-flow, .dk-plan, td')) {        // вузький блок не рве слово посередині
    const w = document.createTreeWalker(box, NodeFilter.SHOW_TEXT)
    while (w.nextNode()) {
      const t = w.currentNode; if (t.parentElement.closest('mjx-container') || !vis(t.parentElement)) continue
      for (const m of t.data.matchAll(/[\p{L}\p{N}’]{4,}/gu)) {
        const g = document.createRange(); g.setStart(t, m.index); g.setEnd(t, m.index + m[0].length)
        const q = [...g.getClientRects()].filter(x => x.width > 1)
        if (q.length > 1 && q.at(-1).top > q[0].top + q[0].height / 2) say(`розірвано слово: «${m[0]}»`)
      }
    }
  }
  if (cap && cap.bottom > slide.bottom - 6 * sc) say('підпис кроку виходить за край')
  for (const e of s.querySelectorAll('.dk-body pre, .dk-body div[class*="language-"]')) {              // код чи вивід обрізано всередині блока
    const o = getComputedStyle(e); if (vis(e) && o.overflowY !== 'visible' && e.scrollHeight > e.clientHeight + 4) say(`обрізано ${e.scrollHeight - e.clientHeight} px: ${e.tagName.toLowerCase()} «${e.textContent.trim().slice(0, 24)}»`)
  }
  for (const c of s.querySelectorAll('.dk-cols > div, .dk-tile')) {                      // колонка не налазить на сусідню
    const box = c.getBoundingClientRect()
    for (const e of c.querySelectorAll('mjx-container, table, img, pre, p, li')) if (vis(e) && e.getBoundingClientRect().right > box.right + 3) say(`ширше за колонку: ${e.tagName.toLowerCase()} «${e.textContent.trim().slice(0, 24)}»`)
  }
  const head2 = s.querySelector('header h2')?.getBoundingClientRect()
  for (const e of s.querySelectorAll('.k-widget button, .k-widget canvas')) if (head2 && e.getBoundingClientRect().top < head2.bottom + 4 * sc) say('керування віджета впритул до заголовка')
  for (const e of s.querySelectorAll('[data-s], .dk-tile, .dk-body p, .dk-body li')) {              // екран відкривається цілим: нічого блідого чи схованого
    const c = getComputedStyle(e); if (Number(c.opacity) < .3 && !e.hasAttribute('opacity') || c.visibility === 'hidden') say(`не видно одразу: ${e.tagName.toLowerCase()} «${e.textContent.trim().slice(0, 24)}»`)
  }
  for (const im of s.querySelectorAll('img')) if (!im.complete || !im.naturalWidth) say(`не завантажено ${im.src.split('/').pop()}`)
  return { n: Number(s.id.slice(1)), r }
})
const meta = await p.evaluate(() => document.querySelectorAll('.dk-cell').length)
let last = '', count = 0, stuck = 0, per = {}
while (count < 600) {
  await new Promise(r => setTimeout(r, 60))
  const o = await look()
  if (!per[o.n]) {                                                                        // віджет і знімки вантажаться окремо: без очікування розкладку не перевірено
    per[o.n] = 0
    const ready = () => { const s = document.querySelector('.dk-cell.cur'), w = s?.querySelector('.k-widget')
      return (!w || !!w.querySelector('.dk-body button, .dk-body input, .dk-body canvas, .dk-body svg')) && [...(s?.querySelectorAll('img') || [])].every(i => i.complete) }
    await p.waitForFunction(ready, { timeout: 15000, polling: 100 }).catch(() => bad.push(`екран ${o.n}: віджет або знімок не завантажився за 15 с`))
    await new Promise(r => setTimeout(r, 160))
  }
  per[o.n]++
  for (const m of (await look()).r) if (!bad.some(x => x.startsWith(`екран ${o.n}:`) && x.endsWith(m))) bad.push(`екран ${o.n}: ${m}`)
  if (dir) await p.screenshot({ path: path.join(dir, `${String(o.n).padStart(2, '0')}.${per[o.n]}.png`) })
  count++
  const sig = await p.evaluate(() => document.querySelector('.dk-cell.cur')?.outerHTML.length + '|' + location.hash + [...document.querySelectorAll('.dk-cell.cur .is-on, .dk-cell.cur .is-next, .dk-cell.cur .dk-dots .on, .dk-cell.cur .rev')].length)
  await p.keyboard.press('ArrowRight')
  const h = await p.evaluate(() => location.hash)
  if (o.n === meta && h === `#s${meta}`) { stuck++; if (stuck > 1) break } else stuck = 0
  last = sig
}
const reached = Object.keys(per).length
for (const [n, k] of Object.entries(per)) if (k > 1 && Number(n) !== meta) bad.push(`екран ${n}: ${k} натискання замість одного`)
if (reached !== meta) bad.push(`стрілкою пройдено ${reached} екранів з ${meta}`)
await p.keyboard.press('Home'); await p.keyboard.press('PageDown'); await p.keyboard.press('ArrowLeft')
if (await p.evaluate(() => location.hash) !== '#s1') bad.push('← не повертає на перший екран')
await p.keyboard.press('o'); await new Promise(r => setTimeout(r, 200))
const tiles = await p.evaluate(() => [...document.querySelectorAll('.dk-cell')].filter(c => c.getBoundingClientRect().width > 100).length)
if (tiles !== meta) bad.push(`в огляді ${tiles} екранів з ${meta}`)
const row = await p.evaluate(() => { const c = [...document.querySelectorAll('.dk-cell')].map(x => x.getBoundingClientRect()); return c.filter(r => Math.abs(r.top - c[0].top) < 2).length })
if (row < (phone ? 2 : 3)) bad.push(`огляд не сіткою: у першому рядку ${row}`)
if (dir) { await p.setViewport({ ...size, width: 1280, height: 1500 }); await p.screenshot({ path: path.join(dir, 'overview.png') }); await p.setViewport(size) }
await p.evaluate(() => document.querySelector('#s5').click())
if (await p.evaluate(() => location.hash) !== '#s5') bad.push('клік в огляді не відкриває екран')
await p.goto(`${base}/slides/${num}#s7`); await p.reload({ waitUntil: 'networkidle0' })
if (await p.evaluate(() => document.querySelector('.dk-cell.cur')?.id) !== 's7') bad.push('#sN після перезавантаження не відкриває екран')
if (await p.$('.k-quiz')) bad.push('у показі є тест')
// Escape — на крок назовні: затемнення → огляд → повний екран → текст лекції
const wait = ms => new Promise(r => setTimeout(r, ms)), has = q => p.evaluate(q => !!document.querySelector(q), q)
await p.keyboard.press('b'); await wait(80); await p.keyboard.press('Escape'); await wait(80)
if (await has('.dk-black') || !await has('.dk')) bad.push('Escape не знімає затемнення або заодно закриває показ')
await p.keyboard.press('o'); await wait(80); await p.keyboard.press('Escape'); await wait(80)
if (await has('.dk.over') || !await has('.dk')) bad.push('Escape не закриває огляд або заодно закриває показ')
await p.keyboard.press('f'); await wait(500)
if (!await p.evaluate(() => !!document.fullscreenElement)) bad.push('F не відкриває показ на весь екран')
await p.keyboard.press('Escape'); await wait(500)
if (await p.evaluate(() => !!document.fullscreenElement)) bad.push('перший Escape не виходить із повного екрана')
if (!await has('.dk')) bad.push('перший Escape закриває показ разом із повним екраном')
if (await has('.dk.idle')) bad.push('після виходу з повного екрана кнопок не видно')
await p.keyboard.press('f'); await wait(500); await p.evaluate(() => document.exitFullscreen()); await p.keyboard.press('Escape'); await wait(300)
if (!await has('.dk')) bad.push('натискання, яким браузер вийшов із повного екрана, закрило й показ')
await p.keyboard.press('Escape')
await p.waitForFunction(() => !document.querySelector('.dk'), { timeout: 10000 }).catch(() => {})
await wait(300)
if (await has('.dk') || !(await p.evaluate(() => location.pathname)).includes(`/lectures/${num}`)) bad.push('другий Escape не відкриває текст лекції')
if (!await has('.vp-doc h1')) bad.push('після Escape лекція порожня')
await b.close()
console.log(`${num}: екранів ${meta}, станів ${count - stuck + 1}${dark ? ', темна тема' : ''}${phone ? `, телефон ${VW}×${VH}` : ''}`)
for (const m of [...new Set(bad)]) console.log('  ✗', m)
for (const m of [...new Set(errs)].slice(0, 8)) console.log('  ✗ консоль:', m)
if (!bad.length && !errs.length) console.log('  помилок немає ✓')
process.exit(bad.length || errs.length ? 1 : 0)
