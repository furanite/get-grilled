import { describe, expect, it } from 'vitest'
import { readFileSync } from 'fs'
import { arDir, textDir } from '../src/lib/textdir'

describe('textDir', () => {
  it('makes a shown Arabic or Urdu translation right-to-left, whatever letter it starts or ends with', () => {
    const x = { q: 'Which part is marked A?', a: 'Capacitor', qAr: 'ما المكوّن الذي يرمز له الحرف A؟', aAr: 'O سالب', qUr: 'حصہ A کون سا ہے؟' }
    expect(textDir(x, 'ar', 'q')).toBe('rtl')
    expect(textDir(x, 'ar', 'a')).toBe('rtl')
    expect(textDir(x, 'ur', 'q')).toBe('rtl')
  })
  it('leaves English, English kept in a translated game, Turkish and letterless answers to the browser', () => {
    const x = { q: 'Q?', a: '12 Ω', qAr: 'سؤال؟', aAr: '12 Ω', qTr: 'Soru?' }
    expect(textDir(x, 'en', 'q')).toBe('auto')
    expect(textDir(x, 'tr', 'q')).toBe('auto')
    expect(textDir(x, 'ur', 'q')).toBe('auto')
    expect(textDir(x, 'ar', 'a')).toBe('auto')
    expect(arDir(undefined)).toBe('auto')
  })
  it('is used for every clue and answer that shows a translation', () => {
    for (const f of ['Board', 'Audience', 'Rounds', 'TieBreak', 'Practice']) {
      const src = readFileSync(`src/components/${f}.tsx`, 'utf8').split('\n')
      const bad = src.filter((l, i) => /dir="auto"/.test(l) && /\b[qa]Of\(/.test(l + (src[i + 1] ?? '') + (src[i + 2] ?? '')))
      expect(bad, f).toEqual([])
    }
  })
})

describe('isolateLatin', async () => {
  const { isolateLatin } = await import('../scripts/build-packs.mjs')
  const show = (s: string) => isolateLatin(s).replace(/⁦/g, '[').replace(/⁩/g, ']')
  it('wraps each Latin run in an Arabic-script line so punctuation stays on the correct side', () => {
    expect(show('ما المكوّن الذي يرمز له الحرف A؟')).toBe('ما المكوّن الذي يرمز له الحرف [A]؟')
    expect(show('ما مركّبة الوزن 100 N على المنحدر؟')).toBe('ما مركّبة الوزن [100 N] على المنحدر؟')
    expect(show('إذا كانت R = 10 kΩ وC = 100 µF كما في الرسم')).toBe('إذا كانت [R = 10 kΩ] و[C = 100 µF] كما في الرسم')
    expect(show('نحو 6.3 V (63% من 10 V)')).toBe('نحو [6.3 V] (63% من [10 V])')
    expect(show('−20 dB لكل عقد')).toBe('[−20 dB] لكل عقد')
  })
  it('leaves digits-only runs, English-only text and already wrapped text alone', () => {
    expect(show('عام 2016')).toBe('عام 2016')
    expect(show('12 Ω')).toBe('12 Ω')
    expect(isolateLatin(isolateLatin('الحرف A؟'))).toBe(isolateLatin('الحرف A؟'))
  })
})
