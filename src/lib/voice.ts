import type { Lang } from './types'

const VOICE_LANG: Record<Lang, string> = { en: 'en-GB', ar: 'ar-SA', ur: 'ur-PK', tr: 'tr-TR' }
/**
 * Read-aloud: the device's own built-in voice reads a clue when it opens. Off unless the host switches it on
 * (Display options). Nothing is recorded or sent anywhere; the browser speaks the text on the device.
 *
 * Clues that name a Prophet or a Companion (they carry an honorific sign or phrase) are never read aloud:
 * the host reads those. The voice only ever narrates the clue text; it never speaks as any person.
 */
let enabled = false
export const setVoiceEnabled = (on: boolean) => {
  enabled = on
  if (!on) stopSpeaking()
}
export const voiceAvailable = () => typeof window !== 'undefined' && 'speechSynthesis' in window && typeof SpeechSynthesisUtterance !== 'undefined'

/** Honorific signs (﵀ ﵁ ﵂ ﵃ ﵄ ﵇ ﵈ ...), ﷺ, and the honorifics written out. */
const HONOURED = /[﵀-﵏ﷺﷻ]|عليه(?:ا|م)? السلام|رضي الله|رضوان الله|صلى الله عليه|peace be upon|may allah be pleased/i

/** Whether read-aloud leaves this clue to the host. */
export const hostReads = (text: string) => HONOURED.test(text)

/** Text as it should be spoken: no picture markers or stray symbols. */
const speakable = (text: string) => text.replace(/\{img:[^}]*\}/g, '').replace(/[_*#|]+/g, ' ').replace(/\s+/g, ' ').trim()

/**
 * Reads `text` aloud. `versions` are the clue's other languages: if any of them names a Prophet or Companion,
 * the host reads it, even if this language's wording happens to leave the sign out.
 */
export function speakClue(text: string, lang: Lang, versions: (string | undefined)[] = []) {
  if (!enabled || !voiceAvailable() || !text || [text, ...versions].some((v) => v && hostReads(v))) return
  const say = speakable(text)
  if (!say) return
  try {
    const synth = window.speechSynthesis
    synth.cancel()
    const u = new SpeechSynthesisUtterance(say)
    const want = lang !== 'en' ? lang : /[؀-ۿ]/.test(say) ? 'ar' : 'en'
    const v = synth.getVoices().find((x) => x.lang.toLowerCase().startsWith(want) && x.default) ?? synth.getVoices().find((x) => x.lang.toLowerCase().startsWith(want))
    if (v) u.voice = v
    u.lang = v?.lang ?? VOICE_LANG[want]
    u.rate = 0.9
    synth.speak(u)
  } catch {
    // A browser that refuses to speak simply stays quiet.
  }
}

export function stopSpeaking() {
  try {
    if (voiceAvailable()) window.speechSynthesis.cancel()
  } catch {
    /* nothing to stop */
  }
}
