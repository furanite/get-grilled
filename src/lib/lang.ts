import nastaliq from '@fontsource/noto-nastaliq-urdu/files/noto-nastaliq-urdu-arabic-400-normal.woff2?url'
import type { Lang } from './types'

/** Every language the app speaks, in the order the language menu lists them. */
export const LANGS: readonly Lang[] = ['en', 'ar', 'ur', 'tr']
/** Each language's name in its own words, for the language menu. */
export const LANG_LABEL: Record<Lang, string> = { en: 'English', ar: 'العربية', ur: 'اردو', tr: 'Türkçe' }
export const isLang = (v: unknown): v is Lang => typeof v === 'string' && (LANGS as readonly string[]).includes(v)

/** Arabic and Urdu read right to left. */
export const isRtl = (l: Lang) => l === 'ar' || l === 'ur'
export const dirOf = (l: Lang): 'rtl' | 'ltr' => (isRtl(l) ? 'rtl' : 'ltr')
/** Dates and times in the chosen language, with the digits players already use. */
export const localeOf = (l: Lang) => (l === 'ar' ? 'ar-SA-u-nu-latn' : l === 'ur' ? 'ur-PK-u-nu-latn' : l === 'tr' ? 'tr-TR' : 'en-GB')

export interface Texts {
  q: string
  a: string
  qAr?: string
  aAr?: string
  qUr?: string
  aUr?: string
  qTr?: string
  aTr?: string
}
export interface Names {
  name: string
  nameAr?: string
  nameUr?: string
  nameTr?: string
}

/** A clue in the chosen language, or the English when it has not been translated yet. */
export const qOf = (x: Texts, l: Lang) => (l === 'ar' && x.qAr) || (l === 'ur' && x.qUr) || (l === 'tr' && x.qTr) || x.q
export const aOf = (x: Texts, l: Lang) => (l === 'ar' && x.aAr) || (l === 'ur' && x.aUr) || (l === 'tr' && x.aTr) || x.a
/** Whether a clue has its own wording in the chosen language (English always has). */
export const hasLang = (x: Texts, l: Lang) => l === 'en' || !!(l === 'ar' ? x.qAr : l === 'ur' ? x.qUr : x.qTr)
export const nameOf = (c: Names, l: Lang) => (l === 'ar' && c.nameAr) || (l === 'ur' && c.nameUr) || (l === 'tr' && c.nameTr) || c.name
/** A category's name in the chosen language, with a second name beneath it: the English, or the Arabic when English is on. */
export const namePair = (c: Names, l: Lang): [string, string | undefined] => {
  const main = nameOf(c, l)
  return main !== c.name ? [main, c.name] : [c.name, l === 'en' ? c.nameAr : undefined]
}
/** The language a category's second name is written in. */
export const subLang = (l: Lang): Lang => (l === 'en' ? 'ar' : 'en')
/** Just the names of a category, to copy into a game. */
export const namesOf = <T extends Names & { id: string }>({ id, name, nameAr, nameUr, nameTr }: T) => ({
  id,
  name,
  ...(nameAr ? { nameAr } : {}),
  ...(nameUr ? { nameUr } : {}),
  ...(nameTr ? { nameTr } : {}),
})

/**
 * Urdu is written in Nastaliq. Every theme's font list starts with 'GG Honorifics', so while Urdu is on, a
 * Nastaliq face is added to that family for Arabic-script letters (the honorific signs keep their own face).
 * It has the same descriptors as the honorifics face (no weight), because the browser only mixes faces of one
 * family by letter range when their weight and style match. Switching to another language takes it away
 * again, so Arabic keeps its Naskh fonts.
 */
const RANGE = 'U+0600-06FF,U+0750-077F,U+08A0-08FF,U+FB50-FD3F,U+FD50-FDF9,U+FDFB-FDFF,U+FE70-FEFF'
const URDU_FACES = `@font-face{font-family:'GG Honorifics';src:url('${nastaliq}') format('woff2');font-display:swap;unicode-range:${RANGE}}`

/** Sets a page's language, direction and, for Urdu, the Nastaliq letters. */
export function setDocLang(html: HTMLElement, l: Lang) {
  html.lang = l
  html.dir = dirOf(l)
  const doc = html.ownerDocument
  let style = doc.getElementById('gg-urdu-font')
  if (l === 'ur' && !style) {
    style = doc.createElement('style')
    style.id = 'gg-urdu-font'
    style.textContent = URDU_FACES
    doc.head.appendChild(style)
  } else if (l !== 'ur' && style) style.remove()
}

/** A special-round item worded in the chosen language (clue, answer and category), where it has been translated. */
export function itemIn<T extends Texts & { cat?: string; catAr?: string; catUr?: string; catTr?: string }>(item: T, l: Lang): T {
  if (l === 'en') return item
  const cat = (l === 'ar' && item.catAr) || (l === 'ur' && item.catUr) || (l === 'tr' && item.catTr) || item.cat
  return { ...item, q: qOf(item, l), a: aOf(item, l), ...(cat ? { cat } : {}) }
}
