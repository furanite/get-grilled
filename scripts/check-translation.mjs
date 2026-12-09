// Checks translation files without building anything: node scripts/check-translation.mjs <ar|ur|tr> [file.txt ...]
// With no file names it checks every file in questions/<lang>/. Prints each problem and exits non-zero if any.
import { readFileSync, readdirSync, existsSync } from 'node:fs'
import { join, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'
import { parsePack, mergeLang, LANGS } from './build-packs.mjs'

const src = join(dirname(fileURLToPath(import.meta.url)), '..', 'questions')
const [lang, ...names] = process.argv.slice(2)
if (!LANGS[lang]) {
  console.error('usage: node scripts/check-translation.mjs <ar|ur|tr> [file.txt ...]')
  process.exit(2)
}
const files = names.length ? names.map((n) => n.replace(/^.*\//, '')) : readdirSync(join(src, lang)).filter((f) => f.endsWith('.txt'))
let bad = 0
for (const f of files) {
  const p = join(src, lang, f)
  if (!existsSync(p)) { console.error(`${lang}/${f}: missing`); bad++; continue }
  const en = parsePack(readFileSync(join(src, f), 'utf8'), f)
  const m = mergeLang(en.levels, readFileSync(p, 'utf8'), `${lang}/${f}`, lang, en.modes)
  const errs = [...m.errors]
  const same = []
  // Each translated line must actually be in that language (not English left behind).
  const script = lang === 'tr' ? null : /[؀-ۿ]/
  m.levels.flat().forEach((q, i) => {
    const t = q[`q${LANGS[lang]}`]
    if (t && t === q.q && !/^[\d\s\p{P}\p{S}]+$/u.test(t)) same.push(`${lang}/${f}: question ${i + 1} is the same as the English: ${t.slice(0, 60)}`)
    if (t && script && !script.test(t)) errs.push(`${lang}/${f}: question ${i + 1} has no ${lang === 'ar' ? 'Arabic' : 'Urdu'} letters: ${t.slice(0, 60)}`)
  })
  // A few clues may be pure code or a name, the same in every language; many means English was left behind.
  if (same.length > Math.max(3, m.levels.flat().length * 0.02)) errs.push(...same)
  else if (same.length) console.warn(same.join('\n'))
  if (errs.length) { bad += errs.length; console.error(errs.slice(0, 40).join('\n')) }
  else console.log(`${lang}/${f}: OK (${m.levels.flat().length} questions${m.name ? `, name "${m.name}"` : ''})`)
}
process.exit(bad ? 1 : 0)
