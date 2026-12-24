// Браузер для перевірок: окремий chrome-headless-shell, якщо він є, щоб не займати звичайний Chrome користувача.
// Інший шлях можна задати змінною CHROME.
import { existsSync, readdirSync } from 'node:fs'
import { homedir } from 'node:os'
import { join } from 'node:path'

function shell() {
  const root = join(homedir(), '.cache/puppeteer/chrome-headless-shell')
  if (!existsSync(root)) return
  for (const v of readdirSync(root).sort().reverse())
    for (const d of existsSync(join(root, v)) && !v.startsWith('.') ? readdirSync(join(root, v)) : []) {
      const p = join(root, v, d, 'chrome-headless-shell')
      if (existsSync(p)) return p
    }
}

export const CHROME = process.env.CHROME || shell() || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
