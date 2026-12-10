/**
 * Get Grilled Live: talking to the Raspberry Pi server, when the game is served by one.
 *
 * On GitHub Pages there is no server and none of this runs. On the Pi, the same page works in
 * three ways: the host's screen (after the PIN), a team's tablet (opened from its link), or a
 * projector screen (opened from the projector link).
 */
import { useEffect, useRef, useState, useSyncExternalStore } from 'react'
import type { PublicView } from './views'

export interface Hello {
  gg: number
  live: boolean
  version: string
  pinSet: boolean
  audience?: boolean
}

/** How the audience's answers stand on the question that is open (host side). */
export interface Tally {
  id: string | null
  counts: number[]
  total: number
  joined: number
}

/** A question on the audience's phones. */
export interface AudRound {
  id: string
  kind: 'clue' | 'vote'
  q: string
  choices: string[]
  /** Seconds left to answer */
  secs: number
}

/** A seat as the host sees it: a team tablet or the projector, its link, and whether a device is on it. */
export interface Seat {
  id: string
  kind: 'team' | 'screen'
  index: number
  name: string
  link: string | null
  claimed: boolean
  claimedAt: number | null
  online: boolean
  lastSeen: number | null
  device: string | null
}

/** A message a team sent from its tablet (a typed final answer, or its pick in the category vote: a category id). */
export interface TeamMsg {
  seat: string
  team: number
  type: 'final' | 'intro' | 'vote'
  text: string
  at: number
}

// The server answers at the root of the Pi's address, for the host edition (/host/) too.
const api = (path: string) => '/api/' + path

async function post<T = unknown>(path: string, body: unknown): Promise<{ ok: boolean; status: number; data: T }> {
  const r = await fetch(api(path), { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-GG': '1' }, body: JSON.stringify(body), credentials: 'same-origin' })
  let data = {} as T
  try {
    data = (await r.json()) as T
  } catch {
    /* empty reply */
  }
  return { ok: r.ok, status: r.status, data }
}

/** Ask whether a Get Grilled server is behind this page. Gives null on GitHub Pages or any plain host. */
export async function detectServer(timeoutMs = 2500): Promise<Hello | null> {
  if (typeof fetch === 'undefined' || location.protocol === 'file:') return null
  const ctl = new AbortController()
  const id = setTimeout(() => ctl.abort(), timeoutMs)
  try {
    const r = await fetch(api('hello'), { signal: ctl.signal, credentials: 'same-origin', cache: 'no-store' })
    if (!r.ok || !(r.headers.get('content-type') ?? '').includes('json')) return null
    const h = (await r.json()) as Hello
    return h && h.gg === 1 && h.live ? h : null
  } catch {
    return null
  } finally {
    clearTimeout(id)
  }
}

/** Which way this page is being used, from its address: ?t=… is a team link, ?s=… a projector link. */
export function deviceLink(): { kind: 'team' | 'screen'; token: string } | null {
  const q = new URLSearchParams(location.search)
  const t = q.get('t')
  const s = q.get('s')
  if (t) return { kind: 'team', token: t }
  if (s) return { kind: 'screen', token: s }
  if (q.get('device') === '1') return { kind: 'team', token: '' }
  return null
}

/** Build the link a device opens: the page's own address with the seat's key. */
export function seatUrl(seat: Seat): string | null {
  if (!seat.link) return null
  // Devices open the normal app at the root, not the host edition.
  const u = new URL('/', location.href)
  u.search = ''
  u.hash = ''
  u.searchParams.set(seat.kind === 'team' ? 't' : 's', seat.link)
  return u.toString()
}

// ----- host -----
export const hostMe = async () => {
  try {
    const r = await fetch(api('host/me'), { credentials: 'same-origin', cache: 'no-store' })
    return ((await r.json()) as { host: boolean }).host === true
  } catch {
    return false
  }
}
export const hostLogin = (pin: string) => post<{ error?: string; triesLeft?: number; retryIn?: number }>('host/login', { pin })
export const hostLogout = () => post('host/logout', {})
export const ensureSeats = (teams: string[]) => post<{ seats: Seat[] }>('host/seat', { action: 'ensure', teams })
export const reissueSeat = (id: string) => post('host/seat', { action: 'reissue', id })
export const removeSeat = (id: string) => post('host/seat', { action: 'remove', id })
export const endEvent = () => post('host/reset', {})

/** The host's live link: seats, team messages, and sending the room what it may see. */
class HostLive {
  seats: Seat[] = []
  msgs: TeamMsg[] = []
  connected = false
  /** Audience phones: playing along, and the join QR code on the projector */
  audience = { on: false, showJoin: false }
  tally: Tally = { id: null, counts: [], total: 0, joined: 0 }
  private subs = new Set<() => void>()
  private es: EventSource | null = null
  private snapshot = { seats: this.seats, msgs: this.msgs, connected: false, audience: this.audience, tally: this.tally }
  private pending: PublicView | null = null
  private last: PublicView | null = null
  private sending = false

  subscribe = (f: () => void) => {
    this.subs.add(f)
    return () => this.subs.delete(f)
  }
  get = () => this.snapshot
  private changed() {
    this.snapshot = { seats: this.seats, msgs: this.msgs, connected: this.connected, audience: this.audience, tally: this.tally }
    this.subs.forEach((f) => f())
  }

  start() {
    if (this.es) return
    const es = new EventSource(api('host/events'), { withCredentials: true })
    this.es = es
    let opened = false
    es.onopen = () => {
      this.connected = true
      this.changed()
      // Back after the Pi restarted: it has forgotten what the room sees and whether phones play along,
      // so send both again.
      if (opened) {
        if (this.last) this.publish(this.last)
        if (this.audience.on) void post('host/audience', { on: true })
      }
      opened = true
    }
    es.onerror = () => {
      this.connected = false
      this.changed()
    }
    es.addEventListener('seats', (e) => {
      try {
        this.seats = JSON.parse((e as MessageEvent).data) as Seat[]
        this.changed()
      } catch {
        /* ignore a broken message */
      }
    })
    es.addEventListener('tally', (e) => {
      try {
        this.tally = JSON.parse((e as MessageEvent).data) as Tally
        this.changed()
      } catch {
        /* ignore */
      }
    })
    es.addEventListener('msg', (e) => {
      try {
        // Stamp with this browser's clock: the Pi's clock can be far off (no internet time on an
        // offline router), and the final question compares this time with the host's start time.
        const m = { ...(JSON.parse((e as MessageEvent).data) as TeamMsg), at: Date.now() }
        this.msgs = [...this.msgs.filter((x) => !(x.team === m.team && x.type === m.type)), m]
        this.changed()
      } catch {
        /* ignore */
      }
    })
  }

  stop() {
    this.es?.close()
    this.es = null
    this.connected = false
    this.changed()
  }

  /** Turn audience play on or off, or show or hide the join QR code on the projector. */
  setAudience(p: Partial<{ on: boolean; showJoin: boolean }>) {
    this.audience = { ...this.audience, ...p }
    if (!this.audience.on) this.audience.showJoin = false
    this.changed()
    if (p.on !== undefined) void post('host/audience', { on: this.audience.on })
  }
  /** Put a question on the phones (or take it off with null). */
  audRound(r: AudRound | null) {
    if (!this.audience.on && r) return
    void post('host/audience', { round: r })
  }
  audClose(id: string) {
    void post('host/audience', { close: id })
  }
  audReveal(id: string, correct: number) {
    void post('host/audience', { reveal: { id, correct } })
  }

  clearMsgs(type: TeamMsg['type']) {
    this.msgs = this.msgs.filter((m) => m.type !== type)
    this.changed()
  }

  /** Send the room's view; if one is on its way, only the newest waiting one goes next. */
  publish(v: PublicView) {
    this.last = v
    this.pending = v
    if (this.sending) return
    void this.flush()
  }
  private async flush() {
    this.sending = true
    while (this.pending) {
      const v = this.pending
      this.pending = null
      try {
        // sentAt lets each device move the view's times (timers, game clock) onto its own clock.
        const r = await post('host/publish', { view: v, sentAt: Date.now() })
        // Signed out (the session ran out, or the host signed in on another device): back to the PIN screen.
        // The game itself is saved in this browser, so nothing is lost.
        if (r.status === 401) {
          location.reload()
          return
        }
      } catch {
        /* the server is restarting; the next change sends again */
      }
    }
    this.sending = false
  }
}

let host: HostLive | null = null
export function getHostLive(): HostLive {
  if (!host) host = new HostLive()
  return host
}
export function useHostLive() {
  const h = getHostLive()
  return useSyncExternalStore(h.subscribe, h.get, h.get)
}

// ----- devices -----
export type ClaimResult = { ok: true; kind: 'team' | 'screen'; index: number } | { ok: false; reason: 'taken' | 'invalid' | 'offline' }

export async function claim(tokenStr: string): Promise<ClaimResult> {
  try {
    const r = await post<{ kind: 'team' | 'screen'; index: number; error?: string }>('claim', { token: tokenStr })
    if (r.ok) return { ok: true, kind: r.data.kind, index: r.data.index }
    // A busy or briefly unreachable Pi (rate limit, server error) is worth another try; anything else is a bad link.
    return { ok: false, reason: r.status === 409 ? 'taken' : r.status === 429 || r.status >= 500 ? 'offline' : 'invalid' }
  } catch {
    return { ok: false, reason: 'offline' }
  }
}

export const sendFromTeam = (type: TeamMsg['type'], text: string) => post('dev/send', { type, text })

export interface DeviceState {
  status: 'connecting' | 'live' | 'lost' | 'revoked' | 'none'
  seat: { kind: 'team' | 'screen'; index: number; name: string } | null
  view: PublicView | null
  /** Projector only: the game's Wi-Fi for the join QR code, and how many phones have joined */
  join?: { wifi: { ssid: string; pass: string } | null; audience: boolean; joined: number }
}

/** Moves the host-clock times in a view (clue timer, game clock, lightning and final timers) by `ms`. */
export function shiftView(v: PublicView | null, ms: number): PublicView | null {
  if (!v || !ms) return v
  const add = (t: number | undefined) => (typeof t === 'number' ? t + ms : t)
  const out: PublicView = { ...v }
  if (v.live?.clock) out.live = { ...v.live, clock: { ...v.live.clock, start: v.live.clock.start + ms, stoppedAt: add(v.live.clock.stoppedAt) } }
  if (v.game) {
    const g = { ...v.game }
    if (g.endsAt) g.endsAt = g.endsAt + ms
    if (g.lightningState?.startedAt) g.lightningState = { ...g.lightningState, startedAt: g.lightningState.startedAt + ms }
    if (g.finalState?.startedAt) g.finalState = { ...g.finalState, startedAt: g.finalState.startedAt + ms }
    out.game = g
  }
  return out
}

/** A team tablet's or projector's live feed from the server. */
export function useDeviceFeed(enabled: boolean): DeviceState {
  const [st, setSt] = useState<DeviceState>({ status: 'connecting', seat: null, view: null })
  const esRef = useRef<EventSource | null>(null)
  const shiftRef = useRef(0)
  useEffect(() => {
    if (!enabled) return
    let stopped = false
    const es = new EventSource(api('dev/events'), { withCredentials: true })
    esRef.current = es
    es.addEventListener('view', (e) => {
      try {
        const d = JSON.parse((e as MessageEvent).data) as { seat: DeviceState['seat']; view: PublicView | null; join?: DeviceState['join']; clock?: { now: number; off: number } }
        // The host's clock and this device's can differ: shift the view's times by the difference, so the
        // timers match the host's. The shift is kept unless it moves by more than a second (a new one each
        // message would restart the final-answer box, which is keyed by its start time).
        if (d.clock && Number.isFinite(d.clock.now) && Number.isFinite(d.clock.off)) {
          const shift = Date.now() - d.clock.now + d.clock.off
          if (Math.abs(shift - shiftRef.current) > 1000) shiftRef.current = shift
        }
        setSt({ status: 'live', seat: d.seat, view: shiftView(d.view, shiftRef.current), join: d.join })
      } catch {
        /* ignore */
      }
    })
    es.addEventListener('revoked', () => {
      stopped = true
      es.close()
      setSt((s) => ({ ...s, status: 'revoked' }))
    })
    es.onerror = () => {
      if (stopped) return
      // The server refuses a device with no seat (401): EventSource then closes for good.
      if (es.readyState === EventSource.CLOSED) setSt((s) => ({ ...s, status: s.seat ? 'revoked' : 'none' }))
      else setSt((s) => ({ ...s, status: 'lost' }))
    }
    return () => {
      stopped = true
      es.close()
    }
  }, [enabled])
  return st
}

// ----- audience phones -----
export interface AudState {
  /** The Pi's clock when it sent this (closesAt is on that clock) */
  now?: number
  theme: PublicView['theme']
  lang: PublicView['lang']
  on: boolean
  score: number
  round: {
    id: string
    kind: 'clue' | 'vote'
    q: string
    choices: string[]
    open: boolean
    closesAt: number
    correct: number | null
    mine: number | null
    counts: number[] | null
  } | null
}

/** The link the projector shows for phones to join. */
export const joinUrl = () => new URL('/?a=1', location.href).toString()

export async function joinAudience(): Promise<'ok' | 'closed' | 'full' | 'offline'> {
  try {
    const r = await post('aud/join', {})
    return r.ok ? 'ok' : r.status === 403 ? 'closed' : r.status === 503 ? 'full' : 'offline'
  } catch {
    return 'offline'
  }
}
export const answerAudience = (id: string, choice: number) => post<{ mine?: number; error?: string }>('aud/answer', { id, choice })

/** A phone's live feed: the question, its own pick, and the result after the reveal. */
export function useAudienceFeed(enabled: boolean): { status: 'connecting' | 'live' | 'lost' | 'out'; state: AudState | null; skew: number } {
  const [st, setSt] = useState<{ status: 'connecting' | 'live' | 'lost' | 'out'; state: AudState | null; skew: number }>({ status: 'connecting', state: null, skew: 0 })
  useEffect(() => {
    if (!enabled) return
    let stopped = false
    const es = new EventSource(api('aud/events'), { withCredentials: true })
    es.addEventListener('state', (e) => {
      try {
        const d = JSON.parse((e as MessageEvent).data) as AudState
        // closesAt is on the Pi's clock, which can be minutes or days off this phone's clock:
        // move it onto this phone's clock so the countdown and the answer buttons follow the Pi.
        const skew = typeof d.now === 'number' ? Date.now() - d.now : 0
        if (d.round) d.round = { ...d.round, closesAt: d.round.closesAt + skew }
        setSt((s) => ({ ...s, status: 'live', state: d, skew }))
      } catch {
        /* ignore */
      }
    })
    es.onerror = () => {
      if (stopped) return
      setSt((s) => ({ ...s, status: es.readyState === EventSource.CLOSED ? 'out' : 'lost' }))
    }
    return () => {
      stopped = true
      es.close()
    }
  }, [enabled])
  return st
}
