import type { Lang } from './types'
import { aOf, isRtl, qOf, type Texts } from './lang'

// Direction for a clue or answer on screen. dir="auto" goes by the first letter only, so an Arabic or Urdu line
// that starts or ends with a Latin letter ("O سالب", "D (المنحنى الأشد انحدارًا)", "... الحرف A؟") showed its
// parts and its question mark on the wrong side. When the shown text is a translation with Arabic-script letters,
// the line is right-to-left. Everything else stays "auto": English, English kept in a translated game, and
// translations with no Arabic-script letters such as "12 Ω" or "B (O(log n))".
const ARABIC_LETTER = /[ؠ-يٮ-ۓۺ-ۿݐ-ݿࢠ-ࣿﭐ-﷿ﹰ-﻿]/

export function arDir(shown: unknown): 'rtl' | 'auto' {
  return typeof shown === 'string' && ARABIC_LETTER.test(shown) ? 'rtl' : 'auto'
}

/** The direction for a question's clue ('q') or answer ('a') in the chosen language. */
export function textDir(x: Texts | undefined, l: Lang, part: 'q' | 'a'): 'rtl' | 'auto' {
  if (!x || !isRtl(l)) return 'auto'
  const shown = part === 'q' ? qOf(x, l) : aOf(x, l)
  return shown === (part === 'q' ? x.q : x.a) ? 'auto' : arDir(shown)
}
