// Fit check for the host edition's audience window: the same spill scan as fit.mjs, on the big screen
// at common projector and TV sizes, in English and Arabic, with long category and team names.
//   npm run build:host && node e2e/fit-host.mjs      (BROWSER=webkit|firefox, LANGS=ar, THEMES=neon)
import { createRequire } from 'node:module'
import { spawn } from 'node:child_process'
import { writeFileSync, mkdirSync } from 'node:fs'
import { scan } from './fit-scan.mjs'
const pw = createRequire(import.meta.url)('playwright')

const BROWSER = process.env.BROWSER || 'chromium'
const PORT = +(process.env.PORT || 4193)
const URL = `http://localhost:${PORT}/`
const SHOTS = process.env.SHOTS || 'e2e/fit-shots'
mkdirSync(SHOTS, { recursive: true })
const SCREENS = {
  'svga-4x3': { width: 800, height: 600 },
  'xga-4x3': { width: 1024, height: 768 },
  'hd-720': { width: 1280, height: 720 },
  'wxga-16x10': { width: 1280, height: 800 },
  'full-hd': { width: 1920, height: 1080 },
  '4k': { width: 3840, height: 2160 },
  'ultrawide': { width: 2560, height: 1080 },
}
const pick = (env, all) => (process.env[env] ? process.env[env].split(',') : all)
const langs = pick('LANGS', ['en', 'ar'])
const themes = pick('THEMES', ['amethyst', 'neon'])
const screens = pick('SCREENS', Object.keys(SCREENS))

const longQ = 'This clue is deliberately long, with a long unbroken word like Pneumonoultramicroscopicsilicovolcanoconiosis, to check that it wraps inside the card on every screen and still leaves room for the timer and the scores.'
const q = (i, l) => ({ id: `${i}-${l}`, q: longQ, a: 'An answer that is also rather long, to see that it wraps neatly', qAr: 'سؤال طويل جدًا لنرى أن النص العربي يلتف داخل البطاقة ولا يخرج من حدودها أبدًا على الشاشة الكبيرة', aAr: 'جواب طويل' })
const cat = (id, name, nameAr) => ({ id, name, nameAr, builtIn: false, levels: [0, 1, 2, 3, 4].map((l) => [0, 1].map((i) => q(`${id}${i}`, l))) })
const CUSTOM = [
  cat('c-long', 'Thermodynamics, Fluid Mechanics & Heat Transfer Fundamentals', 'أساسيات الهندسة الكهربائية والإلكترونيات والاتصالات المتقدمة'),
  cat('c-word', 'Electroencephalography', 'تخطيط_كهربية_الدماغ'),
]
const TEAMS = ['The Unstoppable Thermodynamicists', 'Team Supercalifragilisticexpialidocious', 'فريق المهندسين المبدعين الأقوياء']

// A server left over from an earlier run would answer instead of this build (and this one would fail to
// start on the taken port), so the tests would quietly check old code: refuse to run then.
if (await fetch(`http://localhost:${PORT}/`).then(() => true, () => false)) throw new Error(`Port ${PORT} is already in use (an old preview server?). Stop it and run again.`)
// vite is started with node itself (not through npx), so server.kill() really stops it at the end.
const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', 'preview', '--outDir', 'dist-host', '--port', String(PORT), '--strictPort'], { stdio: 'ignore' })
await new Promise((r) => setTimeout(r, 2500))
const browser = await pw[BROWSER].launch(BROWSER === 'chromium' ? { args: ['--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--disable-background-timer-throttling'] } : {})
const report = []
const errors = []

async function run(lang, theme) {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1 })
  await ctx.addInitScript(([custom, lang, theme]) => {
    if (localStorage.getItem('fit.seeded')) return
    localStorage.setItem('fit.seeded', '1')
    localStorage.setItem('gg.consent.v1', JSON.stringify({ version: '1.1', date: '2026-11-10T00:00:00Z' }))
    localStorage.setItem('gg.tipsSeen.v1', 'true')
    localStorage.setItem('gg.settings.v1', JSON.stringify({ theme, lang, reduceFx: true, sound: false }))
    localStorage.setItem('gg.custom.v1', JSON.stringify(custom))
  }, [CUSTOM, lang, theme])
  const page = await ctx.newPage()
  if (theme === 'heritage') await page.clock.setSystemTime(new Date('2026-11-13T10:00:00Z'))
  try {
    await page.goto(URL)
    // Accept the Terms pop-up if this edition's Terms version is newer than the one we saved.
    // (It can take a moment to appear; pressing on before it does leaves it covering the buttons.)
    await page.waitForSelector('.legal-panel', { timeout: 4000 }).catch(() => {})
    if (await page.getByTestId('consent-agree').count()) { await page.getByTestId('consent-agree').check(); await page.getByTestId('consent-accept').click() }
    // Safari's engine now and then never reports the new window on the first try (the job then timed out).
    // Wait a short while for it, and if it hasn't come, close whatever half-opened and ask again.
    let aud = null
    for (let attempt = 0; attempt < 3 && !aud; attempt++) {
      const opened = ctx.waitForEvent('page', { timeout: 10000 }).catch(() => null)
      await page.getByTestId('audience-toggle').click()
      aud = await opened
      if (!aud) {
        aud = ctx.pages().find((p) => p !== page) ?? null
        // Still nothing: if the button now reads as "open", press it once more to close before the next try.
        if (!aud && (await page.getByTestId('audience-toggle').getAttribute('aria-pressed')) === 'true') await page.getByTestId('audience-toggle').click()
      }
    }
    if (!aud) throw new Error('the audience window did not open after three tries')
    await aud.waitForSelector('[data-testid="audience"]')
    aud.on('pageerror', (e) => errors.push(`audience ${lang}/${theme}: ${e.message}`))
    const check = async (stage) => {
      for (const size of screens) {
        await aud.bringToFront(); await aud.setViewportSize(SCREENS[size])
        await aud.waitForTimeout(2300); await aud.waitForFunction(() => !document.querySelector('[data-fitting]'), null, { timeout: 20000 }).catch(() => {})
        const found = await aud.evaluate(scan)
        // The audience screen must fit without scrolling at all.
        const tall = await aud.evaluate(() => document.documentElement.scrollHeight - innerHeight)
        if (tall > 1) found.push({ kind: 'screen scrolls down', by: tall, where: 'html' })
        for (const f of found) report.push({ browser: BROWSER, size, lang, theme, screen: 'audience ' + stage, ...f })
        if (found.length || process.env.ALLSHOTS) await aud.screenshot({ path: `${SHOTS}/${BROWSER}-audience-${size}-${lang}-${theme}-${stage}.png` })
        console.log(`${found.length ? 'SPILL' : 'ok   '} ${BROWSER} audience ${size} ${lang} ${theme} ${stage}${found.length ? ` (${found.length})` : ''}`)
      }
    }
    await check('waiting')
    await page.getByRole('button', { name: /new game|لعبة جديدة/i }).click()
    await page.waitForSelector('.cat-pick')
    // Our two long custom categories and the four built-ins with the longest names.
    const builtins = await page.$$eval('.cat-pick[data-cat]:not([disabled])', (els) => els.filter((e) => !e.closest('details:not([open])') && e.getClientRects().length).map((e) => [e.dataset.cat, e.textContent.length]).filter(([id]) => !id.startsWith('c-')).sort((a, b) => b[1] - a[1]).slice(0, 4).map(([id]) => id))
    for (const id of ['c-long', 'c-word', ...builtins]) await page.click(`[data-cat="${id}"]`)
    for (let i = 0; i < 3; i++) if (await page.locator(`#team-${i}`).count()) await page.fill(`#team-${i}`, TEAMS[i])
    const extras = page.locator('#extras'); if (await extras.isChecked()) await extras.uncheck()
    await page.getByTestId('start').click(); await page.waitForSelector('.tile')
    await aud.waitForSelector('[data-aud-tile]'); await check('board')
    await page.click('[data-tile="0-4"]'); await page.waitForSelector('.card.open')
    // A golden tile says what it is first.
    await page.waitForTimeout(900); if (await page.getByTestId('intro-next').count()) await page.getByTestId('intro-next').click()
    await aud.waitForSelector('[data-testid="audience-clue"]'); await check('clue')
    await page.getByTestId('reveal').click(); await aud.waitForSelector('[data-testid="audience-answer"]'); await check('answer')
    await page.keyboard.press('Digit1'); await aud.waitForSelector('[data-testid="audience-clue"]', { state: 'detached' })
    await page.getByTestId('end').click(); await page.getByTestId('end-confirm').click()
    await page.waitForSelector('[data-testid="winner"]'); await aud.waitForTimeout(1500); await check('results')

    // A second game with the closing rounds on: each of their states is checked on the big screen too.
    const has = async (id) => (await page.getByTestId(id).count()) > 0
    const pickCats = async () => { for (const id of ['c-long', 'c-word', ...builtins]) if ((await page.locator(`[data-cat="${id}"]`).getAttribute('aria-pressed')) !== 'true') await page.click(`[data-cat="${id}"]`) }
    const newGame = async () => { await page.locator('.brand').first().click(); await page.getByRole('button', { name: /new game|لعبة جديدة/i }).first().click(); await page.waitForSelector('.cat-pick') }
    await newGame(); await pickCats()
    for (let i = 0; i < 3; i++) if (await page.locator(`#team-${i}`).count()) await page.fill(`#team-${i}`, TEAMS[i])
    if (!(await extras.isChecked())) await extras.check()
    await page.getByTestId('start').click(); await page.waitForSelector('.tile')
    await page.getByTestId('end').click(); await page.getByTestId('end-confirm').click()
    for (let i = 0; i < 8 && !(await has('winner')); i++) {
      await page.waitForTimeout(600)
      if (await has('mode-go')) {
        await check('mode round')
        await page.getByTestId('mode-go').click(); await page.waitForSelector('[data-testid="mode-a"]'); await check('mode round question')
        await page.getByTestId('mode-reveal').click(); await check('mode round answer')
        for (let k = 0; k < 80 && (await has('mode-next')); k++) await page.getByTestId('mode-next').click()
        await page.waitForSelector('[data-testid="mode-done"]'); await check('mode round over'); await page.getByTestId('mode-done').click()
      } else if (await has('lightning-go')) {
        await check('lightning round')
        await page.getByTestId('lightning-go').click(); await aud.waitForSelector('[data-testid="audience-lightning-q"]'); await check('lightning question')
        // The lightning card must fill its panel, as wide as the row of scores under it.
        const gap = await aud.evaluate(() => { const c = document.querySelector('.round-card').getBoundingClientRect(), s = document.querySelector('.round-stage .scores').getBoundingClientRect(); return Math.round(Math.abs(c.width - s.width)) })
        if (gap > 2) report.push({ browser: BROWSER, size: 'all', lang, theme, screen: 'audience lightning question', kind: 'card and scores differ in width', by: gap, where: '.round-card' })
        for (let k = 0; k < 80 && (await has('lightning-next')); k++) await page.getByTestId('lightning-next').click()
        await page.waitForSelector('[data-testid="lightning-done"]'); await check('lightning over'); await page.getByTestId('lightning-done').click()
      } else if (await has('final-show')) {
        await check('final category')
        await page.getByTestId('final-show').click(); await aud.waitForSelector('[data-testid="audience-final-q"]'); await check('final question')
        await page.getByTestId('final-reveal').click(); await page.waitForSelector('[data-testid="final-done"]'); await check('final answer')
        await page.getByTestId('final-done').click()
      }
    }
    await page.waitForSelector('[data-testid="winner"]')
    if (await has('tie-start')) {
      await page.getByTestId('tie-start').click(); await aud.waitForSelector('[data-testid="audience-tiebreak"]'); await check('tie-break')
      if (await has('tie-show')) { await page.getByTestId('tie-show').click(); await aud.waitForSelector('[data-testid="audience-tie-q"]'); await check('tie-break question') }
    }
    // Tournament: the round title card and a special round.
    {
      await newGame()
      if (await has('type-tour')) {
        await pickCats()
        await page.getByTestId('type-tour').click()
        await page.getByTestId('start').click(); await aud.waitForSelector('[data-testid="audience-round"]'); await check('tournament title card')
        await page.getByTestId('round-start').click(); await page.waitForSelector('.tile')
        await page.getByTestId('end').click(); await page.getByTestId('end-confirm').click()
        await aud.waitForSelector('[data-testid="audience-round"]'); await check('tournament standings')
        await page.getByTestId('round-start').click(); await page.waitForTimeout(900)
        if (await has('mode-go')) { await page.getByTestId('mode-go').click(); await page.waitForSelector('[data-testid="mode-a"]'); await check('picture round question') }
      }
    }
  } catch (e) {
    await page.screenshot({ path: `${SHOTS}/${BROWSER}-host-error-${lang}-${theme}.png` }).catch(() => {})
    throw e
  } finally {
    await ctx.close()
  }
}

try {
  for (const lang of langs) for (const theme of themes) {
    try { await run(lang, theme) } catch (e) { errors.push(`${lang}/${theme}: ${String(e.message || e).split('\n')[0]}`); console.log('ERROR', lang, theme, String(e.message || e).split('\n').slice(0, 4).join(' ')) }
  }
} finally {
  await browser.close()
  server.kill()
}
writeFileSync(`${SHOTS}/${BROWSER}-audience-report.json`, JSON.stringify({ report, errors }, null, 1))
const groups = {}
for (const r of report) (groups[`${r.screen} | ${r.kind} | ${r.where}`] ||= []).push(r)
console.log(`\n${report.length} spills in ${Object.keys(groups).length} places, ${errors.length} errors`)
for (const [k, rs] of Object.entries(groups)) console.log(`- ${k}  [${[...new Set(rs.map((r) => r.size))].join(',')}] max ${Math.max(...rs.map((r) => r.by))}px  "${rs[0].text || ''}"`)
for (const e of errors) console.log('ERROR', e)
process.exit(report.length || errors.length ? 1 : 0)
