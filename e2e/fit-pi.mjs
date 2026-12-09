// Fit check for the Raspberry Pi version: the same scan as fit.mjs (text outside its box, boxes or text on
// top of each other, lopsided boxes, sideways scrolling) on every device the Pi serves: the host screen,
// a team's tablet or phone, the projector, an audience phone, and the pages a stranger or a cut-off device sees.
//   npm run build:pi && node e2e/fit-pi.mjs      (LANGS=ar THEMES=neon)
import { createRequire } from 'node:module'
import { spawn } from 'node:child_process'
import { writeFileSync, mkdirSync, mkdtempSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { scan } from './fit-scan.mjs'
const pw = createRequire(import.meta.url)('playwright')

const BROWSER = process.env.BROWSER || 'chromium'
const PORT = +(process.env.PORT || 4195)
const URL = `http://127.0.0.1:${PORT}/`
const PIN = '246810'
const SHOTS = process.env.SHOTS || 'e2e/fit-shots'
mkdirSync(SHOTS, { recursive: true })
const pick = (env, all) => (process.env[env] ? process.env[env].split(',') : all)
const langs = pick('LANGS', ['en', 'ar'])
const themes = pick('THEMES', ['amethyst', 'onyx'])
const HAND = { 'phone-small': [360, 640], 'phone': [390, 844], 'phone-landscape': [852, 320], 'tablet': [820, 1106], 'tablet-landscape': [1024, 768] }
const BIG = { 'svga-4x3': [800, 600], 'xga-4x3': [1024, 768], 'hd-720': [1280, 720], 'full-hd': [1920, 1080] }
const DESK = { 'laptop': [1366, 768], 'tablet-landscape': [1024, 768], 'tablet': [820, 1106] }
const TEAMS = ['The Unstoppable Thermodynamicists', 'Team Supercalifragilisticexpialidocious', 'فريق المهندسين المبدعين الأقوياء']

if (await fetch(URL).then(() => true, () => false)) throw new Error(`Port ${PORT} is already in use (an old server?). Stop it and run again.`)
// Each language and theme gets a Pi of its own, freshly started, so no seat or audience is left over from the last.
let server = null
const startPi = async () => {
  const state = mkdtempSync(join(tmpdir(), 'gg-pi-fit-'))
  server = spawn(process.execPath, ['pi/server.mjs'], { env: { ...process.env, GG_PORT: String(PORT), GG_PIN: PIN, GG_STATE: state }, stdio: ['ignore', 'pipe', 'inherit'] })
  await new Promise((ok) => server.stdout.on('data', (d) => String(d).includes('on port') && ok()))
}
const stopPi = async () => { if (!server) return; const gone = new Promise((ok) => server.once('exit', ok)); server.kill(); await gone; server = null }
const browser = await pw[BROWSER].launch()
const report = []
const errors = []

async function run(lang, theme) {
  const pages = []
  const open = async ([width, height], mobile = false) => {
    const ctx = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 1, ...(mobile && BROWSER !== 'firefox' ? { isMobile: true, hasTouch: true } : {}) })
    await ctx.addInitScript(([lang, theme]) => {
      if (localStorage.getItem('fit.seeded')) return
      localStorage.setItem('fit.seeded', '1')
      localStorage.setItem('gg.consent.v1', JSON.stringify({ version: '1.1', date: '2026-11-10T00:00:00Z' }))
      localStorage.setItem('gg.tipsSeen.v1', 'true')
      localStorage.setItem('gg.settings.v1', JSON.stringify({ theme, lang, reduceFx: true, sound: false }))
    }, [lang, theme])
    const page = await ctx.newPage()
    page.on('pageerror', (e) => errors.push(`${lang}/${theme}: ${e.message}`))
    pages.push(page)
    return page
  }
  const check = async (page, device, sizes, screen, { noScroll = false } = {}) => {
    for (const [size, [width, height]] of Object.entries(sizes)) {
      await page.bringToFront(); await page.setViewportSize({ width, height })
      // Cards that shrink their text to fit take a moment to settle after a resize.
      await page.waitForTimeout(noScroll || device === 'team' ? 2300 : 500)
      await page.waitForFunction(() => !document.querySelector('[data-fitting]'), null, { timeout: 20000 }).catch(() => {})
      const found = await page.evaluate(scan)
      if (noScroll) { const tall = await page.evaluate(() => document.documentElement.scrollHeight - innerHeight); if (tall > 1) found.push({ kind: 'screen scrolls down', by: tall, where: 'html' }) }
      for (const f of found) report.push({ browser: BROWSER, size, lang, theme, screen: `${device} ${screen}`, ...f })
      if (found.length || process.env.ALLSHOTS) await page.screenshot({ path: `${SHOTS}/${BROWSER}-pi-${device}-${size}-${lang}-${theme}-${screen}.png`, fullPage: !noScroll && !(await page.locator('.aud-clue').count()) })
      console.log(`${found.length ? 'SPILL' : 'ok   '} ${BROWSER} pi ${device} ${size} ${lang} ${theme} ${screen}${found.length ? ` (${found.length})` : ''}`)
    }
  }
  const agree = async (page) => { if (await page.getByTestId('consent-agree').count()) { await page.getByTestId('consent-agree').check(); await page.getByTestId('consent-accept').click() } }
  const has = async (page, id) => (await page.getByTestId(id).count()) > 0
  try {
    // A stranger on the Pi's address, and the host's sign-in.
    const stranger = await open(HAND.phone, true)
    await stranger.goto(URL); await stranger.waitForSelector('[data-testid="device-landing"]'); await check(stranger, 'visitor', HAND, 'landing')
    await stranger.goto(URL + '?t=' + 'x'.repeat(32)); await stranger.waitForSelector('[data-testid="device-invalid"]'); await check(stranger, 'visitor', HAND, 'bad link')
    const host = await open(DESK.laptop)
    await host.goto(URL + 'host/'); await agree(host)
    await host.waitForSelector('[data-testid="host-pin"]'); await check(host, 'host', DESK, 'sign-in')
    await host.getByTestId('host-pin').fill(PIN); await host.getByTestId('host-signin').click()
    await host.waitForSelector('[data-testid="devices-open"]'); await agree(host)
    await host.getByRole('button', { name: /new game|لعبة جديدة/i }).first().click(); await host.waitForSelector('.cat-pick')
    const builtins = await host.$$eval('.cat-pick[data-cat]:not([disabled])', (els) => els.filter((e) => !e.closest('details:not([open])') && e.getClientRects().length).map((e) => [e.dataset.cat, e.textContent.length]).sort((a, b) => b[1] - a[1]).slice(0, 6).map(([id]) => id))
    for (const id of builtins) await host.click(`[data-cat="${id}"]`)
    for (let i = 0; i < 3; i++) if (await host.locator(`#team-${i}`).count()) await host.fill(`#team-${i}`, TEAMS[i])
    await check(host, 'host', DESK, 'setup')
    await host.getByTestId('start').click(); await host.waitForSelector('.tile'); await host.waitForTimeout(1200)
    await check(host, 'host', DESK, 'board')
    await host.getByTestId('devices-open').click(); await host.waitForSelector('[data-testid="seat-team-0"]')
    // A seat left joined or removed by the run before this one gets a fresh link first.
    const linkOf = async (id) => {
      const row = host.getByTestId(id)
      if ((await row.getAttribute('data-state')) !== 'waiting') { await row.getByTestId('seat-reissue').click(); await host.waitForSelector(`[data-testid="${id}"][data-state="waiting"]`) }
      if (!(await row.getByTestId('seat-url').count())) await row.getByTestId('seat-qr').click()
      return row.getByTestId('seat-url').textContent()
    }
    const teamLink = await linkOf('seat-team-0')
    const screenLink = await linkOf('seat-screen-0')
    await check(host, 'host', DESK, 'devices')
    const team = await open(HAND.phone, true)
    await team.goto(teamLink); await team.waitForSelector('[data-testid="device-team"]'); await check(team, 'team', HAND, 'board')
    const taken = await open(HAND.phone, true)
    await taken.goto(teamLink); await taken.waitForSelector('[data-testid="device-taken"]'); await check(taken, 'visitor', HAND, 'seat taken')
    const big = await open(BIG['hd-720'])
    await big.goto(screenLink); await big.waitForSelector('[data-aud-tile="0-0"]'); await check(big, 'projector', BIG, 'board', { noScroll: true })
    // Audience phones join from the code on the projector.
    await host.getByTestId('aud-on').check(); await host.getByTestId('aud-join').check()
    await big.waitForSelector('[data-testid="join-card"] [data-testid="join-qr"] svg'); await check(big, 'projector', BIG, 'join code', { noScroll: true })
    const phone = await open(HAND.phone, true)
    await phone.goto(URL + '?a=1'); await phone.waitForSelector('[data-testid="phone-wait"]'); await check(phone, 'audience', HAND, 'waiting')
    await check(host, 'host', DESK, 'devices with audience')
    await host.getByTestId('aud-join').uncheck(); await host.getByTestId('devices-done').click()
    // A clue, on every device.
    await host.click('[data-tile="0-4"]'); await host.waitForSelector('.card.open'); await host.waitForTimeout(900)
    if (await has(host, 'intro-next')) await host.getByTestId('intro-next').click()
    await big.waitForSelector('[data-testid="audience-question"]')
    await check(host, 'host', DESK, 'clue'); await check(big, 'projector', BIG, 'clue', { noScroll: true }); await check(team, 'team', HAND, 'clue')
    await phone.waitForSelector('[data-testid="phone-round"][data-open] .phone-choice'); await check(phone, 'audience', HAND, 'choices')
    await phone.locator('.phone-choice').first().click(); await phone.waitForSelector('.phone-choice.mine')
    await host.getByTestId('reveal').click(); await big.waitForSelector('[data-testid="audience-answer"]')
    await check(host, 'host', DESK, 'answer'); await check(big, 'projector', BIG, 'answer', { noScroll: true }); await check(team, 'team', HAND, 'answer'); await check(phone, 'audience', HAND, 'result')
    await host.click('[data-judge="0-ok"]'); await host.waitForTimeout(1200)
    // A Steal tile keeps the clue open until the host picks a team: close it and move on.
    if (await host.locator('.card.open').count()) await host.keyboard.press('Escape')
    await host.waitForSelector('.card.open', { state: 'detached' })
    await host.getByTestId('end').click(); await host.getByTestId('end-confirm').click()
    // The closing rounds.
    for (let i = 0; i < 8 && !(await has(host, 'winner')); i++) {
      await host.waitForTimeout(600)
      if (await has(host, 'mode-go')) {
        await host.getByTestId('mode-go').click(); await host.waitForSelector('[data-testid="mode-a"]'); await host.waitForTimeout(600)
        await check(host, 'host', DESK, 'special round'); await check(big, 'projector', BIG, 'special round', { noScroll: true }); await check(team, 'team', HAND, 'special round')
        for (let k = 0; k < 80 && (await has(host, 'mode-next')); k++) await host.getByTestId('mode-next').click()
        await host.getByTestId('mode-done').click()
      } else if (await has(host, 'lightning-go')) {
        await host.getByTestId('lightning-go').click(); await big.waitForSelector('[data-testid="audience-lightning-q"]')
        await check(host, 'host', { laptop: DESK.laptop }, 'lightning'); await check(big, 'projector', BIG, 'lightning', { noScroll: true }); await check(team, 'team', HAND, 'lightning')
        for (let k = 0; k < 80 && (await has(host, 'lightning-next')); k++) await host.getByTestId('lightning-next').click()
        await host.getByTestId('lightning-done').click()
      } else if (await has(host, 'final-show')) {
        await host.getByTestId('final-show').click(); await team.waitForSelector('[data-testid="final-input"]')
        await check(host, 'host', DESK, 'final question'); await check(big, 'projector', BIG, 'final question', { noScroll: true }); await check(team, 'team', HAND, 'final answer box')
        await team.getByTestId('final-input').fill('Our secret guess, written out at some length to see it wrap'); await team.getByTestId('final-send').click()
        await team.waitForSelector('[data-testid="final-sent"]'); await check(team, 'team', HAND, 'final sent')
        await host.getByTestId('final-reveal').click(); await host.waitForSelector('[data-typed="0"]')
        await check(host, 'host', DESK, 'final answers'); await check(big, 'projector', BIG, 'final answer', { noScroll: true })
        await host.getByTestId('final-done').click()
      }
    }
    await host.waitForSelector('[data-testid="winner"]'); await host.waitForTimeout(1500)
    await check(host, 'host', DESK, 'results'); await check(big, 'projector', BIG, 'results', { noScroll: true }); await check(team, 'team', HAND, 'results'); await check(phone, 'audience', HAND, 'results')
    // A device whose link was taken back.
    if (await has(host, 'devices-open')) {
      await host.getByTestId('devices-open').click(); await host.getByTestId('seat-team-0').getByTestId('seat-remove').click()
      await team.waitForSelector('[data-testid="device-revoked"]'); await check(team, 'team', HAND, 'cut off')
    }
  } finally {
    for (const p of pages) await p.context().close().catch(() => {})
  }
}

try {
  for (const lang of langs) for (const theme of themes) {
    await startPi()
    try { await run(lang, theme) } catch (e) { errors.push(`${lang}/${theme}: ${String(e.message || e).split('\n')[0]}`); console.log('ERROR', lang, theme, String(e.message || e).split('\n').slice(0, 4).join(' ')) }
    await stopPi()
  }
} finally {
  await browser.close()
  await stopPi()
}
writeFileSync(`${SHOTS}/${BROWSER}-pi-report.json`, JSON.stringify({ report, errors }, null, 1))
const groups = {}
for (const r of report) (groups[`${r.screen} | ${r.kind} | ${r.where}`] ||= []).push(r)
console.log(`\n${report.length} spills in ${Object.keys(groups).length} places, ${errors.length} errors`)
for (const [k, rs] of Object.entries(groups)) console.log(`- ${k}  [${[...new Set(rs.map((r) => r.size))].join(',')}] max ${Math.max(...rs.map((r) => r.by))}px  "${rs[0].text || ''}"`)
for (const e of errors) console.log('ERROR', e)
process.exit(report.length || errors.length ? 1 : 0)
