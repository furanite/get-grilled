// Shared by fit.mjs and fit-host.mjs.
// Runs in the page: finds text that is outside the box that holds it, or outside the screen.
export function scan() {
  const out = []
  const de = document.documentElement
  const vw = de.clientWidth
  if (de.scrollWidth > vw + 1) out.push({ kind: 'page scrolls sideways', by: de.scrollWidth - vw, where: 'html' })
  const path = (el) => {
    const parts = []
    for (let e = el; e && e !== document.body && parts.length < 4; e = e.parentElement) {
      const tid = e.getAttribute('data-testid')
      parts.unshift(e.tagName.toLowerCase() + (tid ? `[${tid}]` : '') + (e.classList.length ? '.' + [...e.classList].slice(0, 2).join('.') : ''))
    }
    return parts.join(' > ')
  }
  const visible = (el) => {
    for (let e = el; e; e = e.parentElement) {
      const cs = getComputedStyle(e)
      if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) return false
      if (e.getAttribute('aria-hidden') === 'true') return false
    }
    // The inside of a closed <details> keeps its place in the layout in some browsers; it is not showing.
    if (el.checkVisibility && !el.checkVisibility()) return false
    return true
  }
  // The nearest ancestor that draws a box (background, border, or clipping) is what the text must stay inside.
  const boxOf = (el) => {
    for (let e = el; e && e !== document.body; e = e.parentElement) {
      const cs = getComputedStyle(e)
      const clips = cs.overflowX !== 'visible' || cs.overflowY !== 'visible'
      // Shiny gradient lettering paints its background inside the letters only; it is not a box.
      if ((cs.webkitBackgroundClip || cs.backgroundClip) === 'text') continue
      const drawn = (cs.backgroundColor !== 'rgba(0, 0, 0, 0)' && cs.backgroundColor !== 'transparent') || cs.backgroundImage !== 'none' || parseFloat(cs.borderLeftWidth) > 0 || parseFloat(cs.borderTopWidth) > 0
      if (clips || drawn) return { e, cs, clips }
    }
    return null
  }
  // Boxes laid out side by side (grid and flex items) must not run into each other.
  for (const box of document.body.querySelectorAll('*')) {
    const d = getComputedStyle(box).display
    if (!/grid|flex/.test(d) || box.children.length < 2 || box.children.length > 80 || !visible(box)) continue
    const kids = [...box.children].filter((k) => { const cs = getComputedStyle(k); return !['absolute', 'fixed', 'sticky'].includes(cs.position) && cs.display !== 'none' && visible(k) }).map((k) => [k, k.getBoundingClientRect()]).filter(([, r]) => r.width > 2 && r.height > 2)
    for (let i = 0; i < kids.length; i++) for (let j = i + 1; j < kids.length; j++) {
      const a = kids[i][1], b = kids[j][1]
      const ox = Math.min(a.right, b.right) - Math.max(a.left, b.left)
      const oy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top)
      if (ox > 4 && oy > 4) { out.push({ kind: 'boxes overlap', by: Math.round(Math.min(ox, oy)), where: path(kids[i][0]) + ' / ' + path(kids[j][0]).split(' > ').pop() }); i = kids.length; break }
    }
  }
  // A drawn box that is narrower than the room it has must sit in the middle of it or run from the
  // starting edge; one left with a lopsided gap (the lightning card once stopped short of its panel while
  // the score boxes under it ran the full width) is a layout slip.
  for (const el of document.body.querySelectorAll('*')) {
    const par = el.parentElement
    if (!par || par === document.body) continue
    const cs = getComputedStyle(el)
    if (!/^(block|flex|grid|list-item)$/.test(cs.display) || ['absolute', 'fixed', 'sticky'].includes(cs.position) || cs.float !== 'none') continue
    if (!(parseFloat(cs.borderTopWidth) > 0 && parseFloat(cs.borderLeftWidth) > 0)) continue
    // A control set at the starting edge on purpose (a switch, a fold-out's heading) is not a slip.
    if (el.tagName === 'SUMMARY' || /start|end|center/.test(cs.alignSelf) || /^(BUTTON|INPUT|SELECT|TEXTAREA|LABEL|A)$/.test(el.tagName)) continue
    const pcs = getComputedStyle(par)
    const column = pcs.display === 'block' || (/flex/.test(pcs.display) && pcs.flexDirection.startsWith('column'))
    if (!column || !visible(el)) continue
    const sibs = [...par.children].filter((k) => k !== el && !['absolute', 'fixed'].includes(getComputedStyle(k).position) && k.getBoundingClientRect().width > 2)
    if (!sibs.length) continue
    const r = el.getBoundingClientRect(), pr = par.getBoundingClientRect()
    const left = r.left - (pr.left + parseFloat(pcs.borderLeftWidth) + parseFloat(pcs.paddingLeft))
    const right = pr.right - parseFloat(pcs.borderRightWidth) - parseFloat(pcs.paddingRight) - r.right
    const room = r.width + left + right
    // Only a box next to a wider box in the same column is judged: that is where the eye sees the step.
    const wider = sibs.some((k) => k.getBoundingClientRect().width > r.width + 24)
    if (room < 300 || r.width < room * 0.5 || !wider) continue
    const rtl = pcs.direction === 'rtl'
    const start = rtl ? right : left, end = rtl ? left : right
    if (end - start > 24 && start < 4) out.push({ kind: 'box stops short of its panel', by: Math.round(end), where: path(el), y: Math.round(r.top + scrollY) })
    else if (Math.abs(left - right) > 24 && start >= 4) out.push({ kind: 'box off centre', by: Math.round(Math.abs(left - right)), where: path(el), y: Math.round(r.top + scrollY) })
  }
  // A drawn box (a button, a clock, a bar) must stay inside the card or panel that holds it.
  for (const el of document.body.querySelectorAll('*')) {
    const cs = getComputedStyle(el)
    if (!(parseFloat(cs.borderTopWidth) > 0 && parseFloat(cs.borderLeftWidth) > 0) || cs.position !== 'static' || !el.parentElement || !visible(el)) continue
    const b = boxOf(el.parentElement)
    if (!b || b.e === document.body) continue
    // Inside something that scrolls, or under a moved or fixed layer, a box may sit outside on purpose.
    let skip = false
    for (let e = el.parentElement; e && e !== b.e.parentElement; e = e.parentElement) { const c = getComputedStyle(e); if (/auto|scroll/.test(c.overflowX + c.overflowY) || c.transform !== 'none' && e !== b.e) skip = true }
    if (skip) continue
    const r = el.getBoundingClientRect(), br = b.e.getBoundingClientRect()
    if (r.width < 3 || r.height < 3) continue
    const by = Math.max(br.left - r.left, r.right - br.right, br.top - r.top, r.bottom - br.bottom)
    if (by > 4) {
      // Enough detail to see the cause from the log alone, for browsers that only run on GitHub.
      const R = (x) => [x.left, x.top, x.width, x.height].map(Math.round).join(',')
      const fitEl = el.closest('[style*="--fit"]')
      const text = `side ${['left', 'right', 'top', 'bottom'][[br.left - r.left, r.right - br.right, br.top - r.top, r.bottom - br.bottom].indexOf(by)]} box ${R(r)} card ${R(br)} fit ${fitEl ? fitEl.style.getPropertyValue('--fit') : '-'} log [${fitEl ? fitEl.dataset.fitLog : ''}] now ${Math.round(performance.now())} kids ${[...b.e.children].map((k) => (k.className || k.tagName).toString().split(' ')[0] + ':' + R(k.getBoundingClientRect())).join(' ')}`
      out.push({ kind: 'box pokes out of its card', by: Math.round(by), where: path(el), box: path(b.e), text, y: Math.round(r.top + scrollY) })
    }
  }
  const texts = []
  const tall = /^ur/.test(document.documentElement.lang || '')
  const seen = new Set()
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT)
  const range = document.createRange()
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    if (!n.textContent.trim()) continue
    const el = n.parentElement
    if (!el || seen.has(el) || !visible(el)) continue
    const r0 = el.getBoundingClientRect()
    if (r0.width <= 2 || r0.height <= 2) continue // screen-reader-only text
    range.selectNodeContents(n)
    const rects = [...range.getClientRects()].filter((r) => r.width > 0 && r.height > 0)
    if (!rects.length) continue
    const t = {
      left: Math.min(...rects.map((r) => r.left)), right: Math.max(...rects.map((r) => r.right)),
      top: Math.min(...rects.map((r) => r.top)), bottom: Math.max(...rects.map((r) => r.bottom)),
    }
    const text = n.textContent.trim().slice(0, 50)
    // Remembered for the overlap check below, when this text is what is really showing at its middle
    // (not something covered by a pop-up or scrolled out of view).
    {
      const m = rects[Math.floor(rects.length / 2)]
      const hit = document.elementFromPoint((m.left + m.right) / 2, (m.top + m.bottom) / 2)
      // A name cut short with "…" still measures its full length: only the part inside its box is drawn.
      // The same goes for text scrolled partly out of a box that scrolls (the Terms, a long list).
      let drawn = rects.map((r) => ({ left: r.left, right: r.right, top: r.top, bottom: r.bottom, height: r.height }))
      for (let e = el; e && e !== document.body; e = e.parentElement) {
        const c = getComputedStyle(e)
        if (c.overflowX === 'visible' && c.overflowY === 'visible') continue
        const cut = e.getBoundingClientRect()
        drawn = drawn.map((r) => ({ left: Math.max(r.left, cut.left), right: Math.min(r.right, cut.right), top: Math.max(r.top, cut.top), bottom: Math.min(r.bottom, cut.bottom), height: r.height })).filter((r) => r.right > r.left && r.bottom > r.top)
      }
      if (hit && (hit === el || el.contains(hit)) && drawn.length) texts.push({ el, rects: drawn, text })
    }
    // Text cut short with "…" on purpose is fine.
    if (getComputedStyle(el).textOverflow === 'ellipsis') continue
    if (t.right > vw + 1 || t.left < -1) {
      // Text inside a sideways scroller is fine only if the scroller itself is on screen.
      let sc = null
      for (let e = el; e && e !== document.body; e = e.parentElement) { const ox = getComputedStyle(e).overflowX; if (ox === 'auto' || ox === 'scroll') { sc = e; break } }
      if (!sc) { seen.add(el); out.push({ kind: 'off screen', by: Math.round(Math.max(t.right - vw, -t.left)), where: path(el), text }); continue }
    }
    const b = boxOf(el)
    if (!b) continue
    const br = b.e.getBoundingClientRect()
    // A box that scrolls on purpose (lists, the legal text) may hold more than it shows.
    if (b.clips && (b.cs.overflowY === 'auto' || b.cs.overflowY === 'scroll') && t.left >= br.left - 2 && t.right <= br.right + 2) continue
    if (b.clips && (b.cs.overflowX === 'auto' || b.cs.overflowX === 'scroll')) continue
    const fs = parseFloat(getComputedStyle(el).fontSize)
    const side = Math.max(br.left - t.left, t.right - br.right)
    const upDown = Math.max(br.top - t.top, t.bottom - br.bottom)
    const by = Math.max(side, upDown)
    // Tall display fonts poke a little past their line box (more so in big sizes); that is not a spill.
    // Urdu's Nastaliq script is measured by Firefox at the font's full height, far taller than its line,
    // so up and down it gets most of a letter's height before it counts.
    if (side > Math.max(3, fs * 0.15) || upDown > Math.max(3, fs * (tall ? 0.8 : 0.15))) {
      seen.add(el)
      const fe = el.closest('[style*="--fit"]')
      out.push({ kind: b.clips ? 'cut off' : 'spills out', by: Math.round(by), where: path(el), box: path(b.e), text: fe ? `${text} [${fe.dataset.fitLog}] now ${Math.round(performance.now())}` : text })
    }
  }
  // Two pieces of text must never be drawn on top of each other.
  const pinned = (el) => { for (let e = el; e && e !== document.body; e = e.parentElement) if (/sticky|fixed/.test(getComputedStyle(e).position)) return e; return null }
  const hitBy = new Set()
  for (let i = 0; i < texts.length; i++) for (let j = i + 1; j < texts.length; j++) {
    const a = texts[i], b = texts[j]
    if (a.el === b.el || a.el.contains(b.el) || b.el.contains(a.el) || hitBy.has(a.el) || hitBy.has(b.el)) continue
    // A bar pinned to the edge of the screen (a team's answer box) has the page scroll under it on purpose.
    if (pinned(a.el) !== pinned(b.el)) continue
    let worst = 0
    for (const x of a.rects) for (const y of b.rects) {
      const ox = Math.min(x.right, y.right) - Math.max(x.left, y.left)
      // Line boxes are taller than the letters in them, so lines may touch; only a real overlap counts.
      // (In Urdu the taller of the two is the one Firefox measures at the font's full height, so it sets the allowance.)
      const oy = Math.min(x.bottom, y.bottom) - Math.max(x.top, y.top) - (tall ? Math.max(x.height, y.height) * 0.6 : Math.min(x.height, y.height) * 0.35)
      if (ox > 3 && oy > 2) worst = Math.max(worst, Math.min(ox, oy))
    }
    if (worst) { hitBy.add(a.el); hitBy.add(b.el); out.push({ kind: 'text overlaps', by: Math.round(worst), where: path(a.el) + ' / ' + path(b.el).split(' > ').pop(), text: a.text + ' | ' + b.text, y: Math.round(a.rects[0].top + scrollY) }) }
  }
  return out
}
