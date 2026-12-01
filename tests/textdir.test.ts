import { describe, expect, it } from 'vitest'
import { readFileSync } from 'fs'
import { arDir } from '../src/lib/textdir'

describe('arDir', () => {
  it('makes a shown Arabic translation right-to-left, whatever letter it starts or ends with', () => {
    expect(arDir('ما المكوّن الذي يرمز له الحرف A؟')).toBe('rtl')
    expect(arDir('O سالب')).toBe('rtl')
  })
  it('leaves a translation with no Arabic letters, such as a unit or a number, to the browser', () => {
    expect(arDir('12 Ω')).toBe('auto')
    expect(arDir('24')).toBe('auto')
    expect(arDir('B (O(log n))')).toBe('auto')
  })
  it('leaves English, and English kept in the Arabic game, to the browser', () => {
    expect(arDir(false)).toBe('auto')
    expect(arDir(undefined)).toBe('auto')
    expect(arDir('')).toBe('auto')
  })
  it('is used for every clue and answer that shows the Arabic translation', () => {
    for (const f of ['Board', 'Audience', 'Rounds', 'TieBreak', 'Practice']) {
      const src = readFileSync(`src/components/${f}.tsx`, 'utf8')
      // An element that prints qAr/aAr directly must not fall back to dir="auto".
      const bad = src.split('\n').filter((l, i, all) => /dir="auto"/.test(l) && /\b[qa]Ar\b/.test(l + (all[i + 1] ?? '')))
      expect(bad, f).toEqual([])
    }
  })
})

describe('isolateLatin', async () => {
  const { isolateLatin } = await import('../scripts/build-packs.mjs')
  const show = (s: string) => isolateLatin(s).replace(/⁦/g, '[').replace(/⁩/g, ']')
  it('wraps each Latin run in an Arabic line so punctuation stays on the correct side', () => {
    expect(show('ما المكوّن الذي يرمز له الحرف A؟')).toBe('ما المكوّن الذي يرمز له الحرف [A]؟')
    expect(show('ما مركّبة الوزن 100 N على المنحدر؟')).toBe('ما مركّبة الوزن [100 N] على المنحدر؟')
    expect(show('إذا كانت R = 10 kΩ وC = 100 µF كما في الرسم')).toBe('إذا كانت [R = 10 kΩ] و[C = 100 µF] كما في الرسم')
    expect(show('نحو 6.3 V (63% من 10 V)')).toBe('نحو [6.3 V] (63% من [10 V])')
    expect(show('الساعة 18:00 في المدينة A (UTC+3). كم الساعة؟')).toBe('الساعة 18:00 في المدينة [A (UTC+3)]. كم الساعة؟')
    expect(show('−20 dB لكل عقد')).toBe('[−20 dB] لكل عقد')
  })
  it('leaves digits-only runs, English-only text and already wrapped text alone', () => {
    expect(show('عام 2016')).toBe('عام 2016')
    expect(show('12 Ω')).toBe('12 Ω')
    expect(isolateLatin(isolateLatin('الحرف A؟'))).toBe(isolateLatin('الحرف A؟'))
  })
})
