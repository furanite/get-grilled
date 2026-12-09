// @vitest-environment jsdom
import { afterEach, describe, expect, it, vi } from 'vitest'
import { act, createElement } from 'react'
import { createRoot, type Root } from 'react-dom/client'
import { TimerBar } from '../src/components/Timer'

;(globalThis as { IS_REACT_ACT_ENVIRONMENT?: boolean }).IS_REACT_ACT_ENVIRONMENT = true

let root: Root | null = null
afterEach(() => {
  act(() => root?.unmount())
  root = null
  vi.useRealTimers()
  vi.restoreAllMocks()
})

/** Renders the clue timer and counts the 250 ms tickers it keeps running. */
function mount(clock: { start: number; total: number; stoppedAt?: number } | null, total: number, onTick?: (s: number) => void) {
  const live = new Set<number>()
  const set = window.setInterval.bind(window)
  const clear = window.clearInterval.bind(window)
  vi.spyOn(window, 'setInterval').mockImplementation(((fn: () => void, ms?: number) => {
    const id = set(fn, ms) as unknown as number
    if (ms === 250) live.add(id)
    return id
  }) as typeof window.setInterval)
  vi.spyOn(window, 'clearInterval').mockImplementation(((id?: number) => {
    if (id !== undefined) live.delete(id)
    clear(id)
  }) as typeof window.clearInterval)
  const el = document.createElement('div')
  document.body.appendChild(el)
  root = createRoot(el)
  const render = (c: typeof clock) => act(() => root!.render(createElement(TimerBar, { clock: c, total, lang: 'en', timeUpText: "Time's up", onTick })))
  render(clock)
  return { el, live, render }
}

describe('clue timer', () => {
  it('counts down, says time is up, then stops ticking', () => {
    vi.useFakeTimers()
    vi.setSystemTime(1_000_000)
    const ticks: number[] = []
    const { el, live } = mount({ start: Date.now(), total: 3 }, 3, (s) => ticks.push(s))
    expect(live.size).toBe(1)
    expect(el.querySelector('[data-testid="timer-secs"]')!.textContent).toBe('3')
    act(() => vi.advanceTimersByTime(1100))
    expect(el.querySelector('[data-testid="timer-secs"]')!.textContent).toBe('2')
    act(() => vi.advanceTimersByTime(2500))
    expect(el.querySelector('[data-testid="timer-secs"]')!.textContent).toBe("Time's up")
    expect(el.querySelector('[data-testid="timer"]')!.className).toContain('out')
    // Nothing on screen can change any more, so no ticker is left running.
    expect(live.size).toBe(0)
    // The time-up tick (0) still reached the card, once.
    expect(ticks.filter((s) => s === 0)).toHaveLength(1)
    act(() => vi.advanceTimersByTime(5000))
    expect(el.querySelector('[data-testid="timer-secs"]')!.textContent).toBe("Time's up")
  })

  it('a new clock after time ran out counts down again', () => {
    vi.useFakeTimers()
    vi.setSystemTime(2_000_000)
    const { el, live, render } = mount({ start: Date.now(), total: 2 }, 2)
    act(() => vi.advanceTimersByTime(3000))
    expect(live.size).toBe(0)
    render({ start: Date.now(), total: 2 })
    expect(el.querySelector('[data-testid="timer-secs"]')!.textContent).toBe('2')
    expect(live.size).toBe(1)
    act(() => vi.advanceTimersByTime(1100))
    expect(el.querySelector('[data-testid="timer-secs"]')!.textContent).toBe('1')
  })

  it('a stopped clock does not tick', () => {
    vi.useFakeTimers()
    vi.setSystemTime(3_000_000)
    const { el, live } = mount({ start: Date.now() - 1000, total: 5, stoppedAt: Date.now() }, 5)
    expect(live.size).toBe(0)
    expect(el.querySelector('[data-testid="timer-secs"]')!.textContent).toBe('4')
  })
})
