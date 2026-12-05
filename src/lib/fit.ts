import { useLayoutEffect, type DependencyList, type RefObject } from 'react'

/**
 * Shrinks the text inside `box` until nothing spills out of it: sets the CSS variable --fit
 * (1 = full size, down to `min`) which the stylesheet multiplies into the font sizes inside.
 * Re-fits when the box or the window changes size, when the window is shown, and once fonts have loaded.
 * Works in the audience window too, which is another window with its own ResizeObserver.
 */
export function useFitText(box: RefObject<HTMLElement | null>, deps: DependencyList, min = 0.45) {
  useLayoutEffect(() => {
    const el = box.current
    if (!el) return
    const doc = el.ownerDocument
    const win = doc.defaultView ?? window
    // The box itself, and the question and answer inside it (a question may overflow its own space
    // while the card still looks the right size). Tall letters and accents poke a little past their
    // line, so only more than a third of a letter counts.
    const spills = (e: Element) => {
      const slack = Math.max(2, parseFloat(win.getComputedStyle(e).fontSize) * 0.33)
      return e.scrollHeight > e.clientHeight + slack || e.scrollWidth > e.clientWidth + slack
    }
    // What the box reports as scrolling starts only past its padding, and browsers differ on it (Firefox
    // counted a clock hanging out of the card as inside), so the box's own children are measured as well:
    // none may reach below or beside the space inside the box's padding.
    const outside = (el: HTMLElement) => {
      const cs = win.getComputedStyle(el)
      const r = el.getBoundingClientRect()
      // While the card is still growing into place its padding is scaled like the rest of it.
      const k0 = el.offsetHeight ? r.height / el.offsetHeight : 1
      const bottom = r.bottom - (parseFloat(cs.borderBottomWidth) + parseFloat(cs.paddingBottom)) * k0 + 2
      const left = r.left + (parseFloat(cs.borderLeftWidth) + parseFloat(cs.paddingLeft)) * k0 - 2
      const right = r.right - (parseFloat(cs.borderRightWidth) + parseFloat(cs.paddingRight)) * k0 + 2
      for (const k of el.children) {
        const kc = win.getComputedStyle(k)
        if (kc.position === 'absolute' || kc.position === 'fixed' || kc.display === 'none') continue
        const b = k.getBoundingClientRect()
        if (b.height > 0 && (b.bottom > bottom || b.left < left || b.right > right)) return true
      }
      return false
    }
    // A round's item fills its card exactly, so whatever hangs out of the item is measured the same way.
    const over = () => spills(el) || outside(el) || [...el.querySelectorAll<HTMLElement>('.mode-item')].some(outside) || [...el.querySelectorAll('.q, .answer')].some(spills)
    // Changing the size moves the parts of the box; `quiet` tells those moves from ones that come from outside.
    let quiet = 0
    const set = (v: number) => {
      quiet = Date.now() + 300
      el.style.setProperty('--fit', String(Math.round(v * 1000) / 1000))
    }
    const probe = el.querySelector('.q, .answer')
    const size = () => (probe ? parseFloat(win.getComputedStyle(probe).fontSize) : 0)
    let timer = 0

    // TEMP (fit check): what the last run saw, for browsers that can only be tried on GitHub.
    let runs = 0
    const note = (how: string) => {
      el.dataset.fitLog = `${how} run${runs} t${Math.round(win.performance.now())} hid${doc.hidden ? 1 : 0} sp${spills(el) ? 1 : 0} out${outside(el) ? 1 : 0} h${el.clientHeight}/${el.scrollHeight} fit${el.style.getPropertyValue('--fit')}`
    }
    const fit = () => {
      win.clearTimeout(timer)
      runs++
      // A window in the background may not lay itself out; fit once it is shown. One that does lay itself
      // out (a projector tab behind the host's) is fitted all the same, so it is right when it comes forward.
      if (doc.hidden && !el.offsetHeight) return note('hidden')
      set(min)
      const small = size()
      set(1)
      if (!probe || size() !== small) {
        // The browser lays out at once when asked: find the size in one go.
        note('sync1')
        if (!over()) return
        let lo = min
        let hi = 1
        for (let i = 0; i < 7; i++) {
          const mid = (lo + hi) / 2
          set(mid)
          if (over()) hi = mid
          else lo = mid
        }
        set(lo)
        note('syncEnd')
        return
      }
      // Some browsers only lay a second window out on its next frame: take one step per frame.
      let lo = min
      let hi = 1
      let cur = 1
      let n = 0
      let calm = 0
      let first = true
      let rounds = 0
      // A step can also be read off a layout that had not caught up, and end on a size that is still too
      // big: look once more after the last step, and go on down from there if so.
      const verify = () => {
        note('verify')
        if (!over() || lo <= min + 0.01) return
        hi = lo
        lo = min
        n = 0
        cur = (lo + hi) / 2
        set(cur)
        timer = win.setTimeout(step, 120)
      }
      const step = () => {
        const o = over()
        note('step' + n)
        if (first && !o) {
          // Such a window can still be showing its old layout here (a big picture not yet sized): look twice more.
          if (calm++ < 2) timer = win.setTimeout(step, 250)
          return
        }
        first = false
        if (o) hi = cur
        else lo = cur
        if (++n > 7) {
          set(lo)
          if (rounds++ < 3) timer = win.setTimeout(verify, 250)
          return
        }
        cur = (lo + hi) / 2
        set(cur)
        timer = win.setTimeout(step, 120)
      }
      timer = win.setTimeout(step, 120)
    }

    fit()
    // A short timer rather than an animation frame: frames pause while a window is in the background.
    let wait = 0
    const later = () => {
      win.clearTimeout(wait)
      wait = win.setTimeout(fit, 60)
    }
    const ro = new win.ResizeObserver(later)
    ro.observe(el)
    // A part that grows on its own after it was added (results that unfold, a picture that arrives) is seen
    // here: the box keeps its size, and Firefox and Safari report no change in the box itself.
    const kids = new win.ResizeObserver(() => {
      if (Date.now() > quiet) later()
    })
    const watch = () => {
      for (const k of el.children) kids.observe(k)
    }
    watch()
    // Something added to the box later (the audience's results, the buzz order, a picture) changes what
    // has to fit. The clock's own ticking does not.
    const mo = new win.MutationObserver((recs) => {
      watch()
      if (recs.some((m) => !(m.target instanceof win.Element ? m.target : m.target.parentElement)?.closest('.timer'))) later()
    })
    mo.observe(el, { childList: true, subtree: true, characterData: true })
    // A picture that finishes loading takes its real size only then.
    el.addEventListener('load', later, true)
    win.addEventListener('resize', later)
    doc.addEventListener('visibilitychange', later)
    doc.fonts?.ready.then(later).catch(() => {})
    // A font that arrives later (Arabic or the honorific signs, fetched when first needed) changes the line heights.
    doc.fonts?.addEventListener?.('loadingdone', later)
    return () => {
      ro.disconnect()
      kids.disconnect()
      mo.disconnect()
      el.removeEventListener('load', later, true)
      win.removeEventListener('resize', later)
      doc.removeEventListener('visibilitychange', later)
      doc.fonts?.removeEventListener?.('loadingdone', later)
      win.clearTimeout(wait)
      win.clearTimeout(timer)
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps)
}
