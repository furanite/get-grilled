// Direction for a clue or answer on screen. dir="auto" goes by the first letter only, so an Arabic line
// that starts or ends with a Latin letter ("O سالب", "D (المنحنى الأشد انحدارًا)", "... الحرف A؟") showed
// its parts and its question mark on the wrong side. When the Arabic translation is shown and has Arabic
// letters, the line is right-to-left. Everything else stays "auto": English, English kept in the Arabic
// game, and translations with no Arabic letters such as "12 Ω" or "B (O(log n))".
const ARABIC_LETTER = /[ؠ-يٮ-ۓۺ-ۿݐ-ݿࢠ-ࣿﭐ-﷿ﹰ-﻿]/

export function arDir(arabicShown: unknown): 'rtl' | 'auto' {
  return typeof arabicShown === 'string' && ARABIC_LETTER.test(arabicShown) ? 'rtl' : 'auto'
}
