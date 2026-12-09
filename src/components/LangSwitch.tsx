import type { Lang } from '../lib/types'
import { LANGS, LANG_LABEL } from '../lib/lang'

/** The language menu: each language is listed in its own words. */
export function LangSwitch({ lang, setLang, testid = 'lang-select' }: { lang: Lang; setLang: (l: Lang) => void; testid?: string }) {
  return (
    <select className="ghost lang-select" value={lang} onChange={(e) => setLang(e.target.value as Lang)} aria-label="Language · اللغة · زبان · Dil" data-testid={testid}>
      {LANGS.map((l) => (
        <option key={l} value={l} lang={l}>
          {LANG_LABEL[l]}
        </option>
      ))}
    </select>
  )
}
