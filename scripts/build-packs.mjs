// Compiles questions/*.txt into public/packs/<id>.json and public/packs/index.json.
// File format:
//   id: statics
//   name: Statics
//   nameAr: الاستاتيكا
//   group: engineering   (one of engineering, cces, general, finance, law, design, humanities)
//   ## 100
//   Clue text :: Answer text
//   Clue with a picture {img:gate-and.svg} :: Answer   (picture in questions/img/, copied to public/packs/img/)
//   ## 200 ...
// Lines starting with # (but not ##) are comments. Exits non-zero on any problem.
// Course chapters (e.g. GEEN2211) add two lines after "group:":
//   course: GEEN2211   (the course code the chapter belongs to)
//   courseName: Engineering Computing   (optional, shown beside the code)
//   sub: C             (optional: the part of the course, such as a language or machine learning)
// They are shown nested in setup (course, then part, then chapter), need fewer questions per level,
// and the build also makes one pack per part ("GEEN2211 C: all") and one for the whole course,
// mixing every chapter's questions. File names sort the chapters into teaching order.
// Translations: questions/ar|ur|tr/<same file name> has the same ## headings and one
// "Clue :: Answer" line per question, in the same order as the English file (see mergeLang).
import { readFileSync, writeFileSync, readdirSync, mkdirSync, existsSync, cpSync } from 'node:fs'
import { join, dirname } from 'node:path'
import { createHash } from 'node:crypto'
import { fileURLToPath } from 'node:url'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const srcDir = join(root, 'questions')
const outDir = join(root, 'public', 'packs')
const LEVELS = ['100', '200', '300', '400', '500']
export const GROUPS = ['engineering', 'cces', 'general', 'finance', 'law', 'design', 'humanities']
const MIN = Number(process.env.MIN_PER_LEVEL ?? 1)

// Optional sections for the game modes, after the five levels:
//   ## tf         Statement :: True | False | Halal | Not halal | Legal | Not legal, then an optional reason
//   ## case       A short scenario to rule on :: The ruling
//   ## translate  A word or phrase :: Its meaning
//   ## clues      Hardest clue | easier clue | easiest clue :: Answer   (2 to 6 clues)
//   ## odd        Item | item | item | item :: The odd item, then why  (4 or 5 items; the answer starts with one of them)
export const MODES = ['tf', 'case', 'translate', 'clues', 'odd']
const VERDICTS = [['not halal', 0, 'halal'], ['halal', 1, 'halal'], ['not legal', 0, 'legal'], ['illegal', 0, 'legal'], ['legal', 1, 'legal'], ['true', 1, 'true'], ['false', 0, 'true']]

/** The verdict a true-or-false answer starts with: { v: 1 or 0, k: 'true' | 'halal' | 'legal' }, or null. */
export function verdictOf(a) {
  const low = a.toLowerCase()
  for (const [word, v, k] of VERDICTS) if (low === word || low.startsWith(word + ' ') || low.startsWith(word + ',') || low.startsWith(word + '.') || low.startsWith(word + ' (') || low.startsWith(word + ':')) return { v, k }
  return null
}

// Credits for the photos in questions/img (file name -> "Photo: author, licence, Wikimedia Commons").
let creditsCache
export function photoCredits() {
  if (!creditsCache) {
    const p = join(srcDir, 'img', 'credits.json')
    creditsCache = existsSync(p) ? JSON.parse(readFileSync(p, 'utf8')) : {}
  }
  return creditsCache
}

export function parsePack(text, file = 'pack') {
  const errors = []
  const meta = {}
  const levels = LEVELS.map(() => [])
  const modes = {}
  let cur = -1
  let mode = null
  text.split(/\r?\n/).forEach((raw, i) => {
    const line = raw.trim()
    const at = `${file}:${i + 1}`
    if (!line || (line.startsWith('#') && !line.startsWith('##'))) return
    if (line.startsWith('##')) {
      const v = line.slice(2).trim()
      mode = MODES.includes(v) ? v : null
      if (mode) {
        if (modes[mode]) errors.push(`${at} the "## ${v}" section appears twice`)
        modes[mode] = modes[mode] ?? []
        cur = 0
        return
      }
      cur = LEVELS.indexOf(v)
      if (cur < 0) errors.push(`${at} unknown level "${v}"`)
      return
    }
    const m = /^(id|name|nameAr|nameUr|nameTr|group|course|courseName|sub):\s*(.+)$/.exec(line)
    if (m && cur < 0) { meta[m[1]] = m[2].trim(); return }
    if (cur < 0) { errors.push(`${at} question before any "## level" heading`); return }
    const parts = line.split(/(?<=^|\s)::(?=\s|$)/)
    if (parts.length !== 2) { errors.push(`${at} needs exactly one " :: " between clue and answer`); return }
    let [q, a] = parts.map((s) => s.trim())
    let img
    const im = /\s*\{img:([a-z0-9-]+\.(?:svg|png|webp|jpg))\}\s*$/.exec(q)
    if (im) {
      img = `packs/img/${im[1]}`
      q = q.slice(0, im.index).trim()
      if (!existsSync(join(srcDir, 'img', im[1]))) errors.push(`${at} picture ${img} not found`)
      // Photos come from Wikimedia Commons under free licences; each needs its credit in questions/img/credits.json.
      else if (im[1].endsWith('.jpg') && !photoCredits()[im[1]]) errors.push(`${at} photo ${im[1]} has no credit in questions/img/credits.json`)
    } else if (/\{img:/.test(q)) errors.push(`${at} picture must be written {img:name.svg} at the end of the clue`)
    if (!q || !a) { errors.push(`${at} empty clue or answer`); return }
    if (mode) {
      const item = img ? { q, a, img, at } : { q, a, at }
      if (q.length > 360) errors.push(`${at} clue is longer than 360 characters`)
      if (a.length > 160) errors.push(`${at} answer is longer than 160 characters`)
      if (mode === 'tf') {
        const vd = verdictOf(a)
        if (!vd) errors.push(`${at} a true-or-false answer must start with True, False, Halal, Not halal, Legal or Not legal`)
        else Object.assign(item, vd)
      }
      if (mode === 'clues') {
        const n = q.split(' | ').length
        if (n < 2 || n > 6) errors.push(`${at} clue-by-clue needs 2 to 6 clues separated by " | "`)
      }
      if (mode === 'odd') {
        const items = q.split(' | ').map((x) => x.trim().toLowerCase())
        if (items.length < 4 || items.length > 5) errors.push(`${at} odd one out needs 4 or 5 items separated by " | "`)
        else if (!items.some((x) => a.toLowerCase().startsWith(x))) errors.push(`${at} the odd-one-out answer must start with one of the items`)
      }
      modes[mode].push(item)
      return
    }
    if (q.length > 260) errors.push(`${at} clue is longer than 260 characters`)
    if (a.length > 80) errors.push(`${at} answer is longer than 80 characters`)
    levels[cur].push(img ? { q, a, img, at } : { q, a, at })
  })
  if (!meta.id || !/^[a-z0-9-]+$/.test(meta.id)) errors.push(`${file}: missing or invalid "id:"`)
  if (!meta.name) errors.push(`${file}: missing "name:"`)
  if (!GROUPS.includes(meta.group)) errors.push(`${file}: "group:" must be one of ${GROUPS.join(', ')}`)
  if (!meta.course && (meta.sub || meta.courseName)) errors.push(`${file}: "sub:" and "courseName:" need a "course:" line`)
  if (meta.course && !/^[A-Za-z0-9]{2,12}$/.test(meta.course)) errors.push(`${file}: "course:" must be a code of 2 to 12 letters or digits`)
  if (meta.courseName && meta.courseName.length > 40) errors.push(`${file}: "courseName:" must be up to 40 characters`)
  if (meta.sub && meta.sub.length > 30) errors.push(`${file}: "sub:" must be up to 30 characters`)
  const seen = new Map()
  levels.forEach((lvl, li) => {
    if (lvl.length < MIN) errors.push(`${file}: level ${LEVELS[li]} has ${lvl.length} questions, needs at least ${MIN}`)
    lvl.forEach(({ q, img, at }) => {
      // The same words can ask about different pictures
      const key = clueNorm(q, !!meta.course) + (img ? ` ${img}` : '')
      if (seen.has(key)) errors.push(`${at} duplicate clue (also at ${seen.get(key)})`)
      else seen.set(key, at)
    })
  })
  for (const [m, list] of Object.entries(modes)) {
    if (!list.length) errors.push(`${file}: the "## ${m}" section is empty`)
    const seenM = new Map()
    for (const { q, at } of list) {
      const key = q.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim()
      if (seenM.has(key)) errors.push(`${at} duplicate ${m} item (also at ${seenM.get(key)})`)
      else seenM.set(key, at)
    }
  }
  const strip = ({ at, ...rest }) => rest
  const out = { meta, levels: levels.map((l) => l.map(({ q, a, img }) => (img ? { q, a, img } : { q, a }))), errors }
  if (Object.keys(modes).length) out.modes = Object.fromEntries(Object.entries(modes).map(([m, l]) => [m, l.map(strip)]))
  return out
}

/** A short key from a question's clue (and picture): the same words give the same key, whatever line they are on. */
/**
 * The words of a clue, for spotting repeats. Course chapters are full of code, where "4 < 5" and "4 > 5" or
 * 'a' and 'A' are different questions, so for them only spacing is ignored.
 */
export function clueNorm(q, code = false) {
  return code ? q.replace(/\s+/g, ' ').trim() : q.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim()
}

export function questionKey({ q, img }, code = false) {
  const norm = clueNorm(q, code) + (img ? ` ${img}` : '')
  return createHash('sha256').update(norm).digest('hex').slice(0, 10)
}

const digits = (s) => (s.replace(/[\u0660-\u0669]/g, (d) => String(d.charCodeAt(0) - 0x660)).match(/\d+/g) ?? []).sort().join(',')

// Latin inside an Arabic-script line ("الوزن 100 N على", "الحرف A؟", "R = 10 kΩ وC = 100 µF") is wrapped in
// Unicode isolates (LRI … PDI), so each run keeps its own left-to-right order and the punctuation around it
// lands on the correct side. Runs of only digits ("عام 2016", "6 أيام") are left as they are.
const LRI = '\u2066', PDI = '\u2069'
const ARABIC_RUN_END = /[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]/
const LATIN_LETTER = /[A-Za-z\u00C0-\u024F\u0370-\u03FF\u2090-\u209C]/
export function isolateLatin(s) {
  if (!ARABIC_RUN_END.test(s) || s.includes(LRI)) return s
  let out = '', i = 0
  while (i < s.length) {
    const rest = s.slice(i)
    const m = /^[−+-]?[A-Za-z0-9\u00C0-\u024F\u0370-\u03FF\u2080-\u209C\u00B5]/.exec(rest)
    if (!m || (i > 0 && /[A-Za-z0-9]/.test(s[i - 1]))) { out += s[i++]; continue }
    let j = i
    while (j < s.length && !ARABIC_RUN_END.test(s[j])) j++
    let run = s.slice(i, j)
    // Trim spaces, sentence punctuation and unmatched brackets or quotes from the end of the run.
    for (;;) {
      const opens = (run.match(/\(/g) ?? []).length, closes = (run.match(/\)/g) ?? []).length
      if (/[\s.,;:!?«»"'“”(\[-]$/.test(run) || (run.endsWith(')') && closes > opens)) run = run.slice(0, -1)
      else if (opens > closes) run = run.slice(0, run.lastIndexOf('('))
      else break
    }
    if (LATIN_LETTER.test(run)) out += LRI + run + PDI
    else out += run
    i += run.length || 1
    if (!run.length) out += s[i - 1]
  }
  return out
}

/** The other languages a question can carry, the field suffix each uses, and the folder its file lives in. */
export const LANGS = { ar: 'Ar', ur: 'Ur', tr: 'Tr' }
const LANG_NAMES = { ar: 'Arabic', ur: 'Urdu', tr: 'Turkish' }

/**
 * Reads a translation file (questions/ar|ur|tr/<same file name>) and pairs it with the parsed English.
 * It has the same "## level" headings and one "Clue :: Answer" line per English question, in the same order.
 * It may start with a "name:" line (the category's name in that language) and may add the special-round
 * sections ("## tf" and so on), each with one line per English item; a section it leaves out stays English.
 * A line that is just "=" keeps that question in English in that language.
 * In Arabic and Urdu, Latin runs inside a line are wrapped in Unicode isolates (see isolateLatin).
 */
export function mergeLang(levels, text, file = 'ar', lang = 'ar', modes = undefined) {
  const suf = LANGS[lang]
  const errors = []
  const tx = LEVELS.map(() => [])
  const txModes = {}
  let name
  let cur = -1
  let mode = null
  text.split(/\r?\n/).forEach((raw, i) => {
    const line = raw.trim()
    const at = `${file}:${i + 1}`
    if (!line || (line.startsWith('#') && !line.startsWith('##'))) return
    if (line.startsWith('##')) {
      const v = line.slice(2).trim()
      mode = MODES.includes(v) ? v : null
      if (mode) {
        if (!modes?.[mode]) errors.push(`${at} the English file has no "## ${v}" section`)
        txModes[mode] = txModes[mode] ?? []
        cur = 0
        return
      }
      cur = LEVELS.indexOf(v)
      if (cur < 0) errors.push(`${at} unknown level`)
      return
    }
    const nm = /^name:\s*(.+)$/.exec(line)
    if (nm && cur < 0 && !mode) { name = nm[1].trim(); return }
    if (cur < 0) { errors.push(`${at} line before any "## level" heading`); return }
    if (line === '=' && !mode) { tx[cur].push({ same: true, at }); return }
    const parts = line.split(/(?<=^|\s)::(?=\s|$)/)
    if (parts.length !== 2 || !parts[0].trim() || !parts[1].trim()) { errors.push(`${at} needs "clue :: answer"`); return }
    ;(mode ? txModes[mode] : tx[cur]).push({ q: parts[0].trim(), a: parts[1].trim(), at })
  })
  const out = levels.map((lvl, li) => {
    if (tx[li].length !== lvl.length) {
      errors.push(`${file}: level ${LEVELS[li]} has ${tx[li].length} ${LANG_NAMES[lang]} lines but ${lvl.length} English questions`)
      return lvl
    }
    return lvl.map((qa, qi) => {
      const t = tx[li][qi]
      if (t.same) return qa
      if (digits(qa.a) !== digits(t.a)) errors.push(`${t.at} numbers in the answer differ from the English (${qa.a}), lines may be out of step`)
      const fix = lang === 'ar' || lang === 'ur' ? isolateLatin : (x) => x
      return { ...qa, [`q${suf}`]: fix(t.q), [`a${suf}`]: fix(t.a) }
    })
  })
  let outModes = modes
  if (modes && Object.keys(txModes).length) {
    outModes = { ...modes }
    for (const [m, list] of Object.entries(txModes)) {
      const en = modes[m]
      if (!en) continue
      if (list.length !== en.length) {
        errors.push(`${file}: the "## ${m}" section has ${list.length} ${LANG_NAMES[lang]} lines but ${en.length} English items`)
        continue
      }
      outModes[m] = en.map((item, k) => {
        const t = list[k]
        const n = (s) => s.split(' | ').length
        if ((m === 'clues' || m === 'odd') && n(t.q) !== n(item.q)) errors.push(`${t.at} needs ${n(item.q)} parts separated by " | ", like the English`)
        if (m === 'odd' && !t.q.split(' | ').some((x) => t.a.toLowerCase().startsWith(x.trim().toLowerCase()))) errors.push(`${t.at} the odd-one-out answer must start with one of the items`)
        return { ...item, [`q${suf}`]: t.q, [`a${suf}`]: t.a }
      })
    }
  }
  return { levels: out, modes: outModes, name, errors }
}

/** Arabic only, kept for older callers: see mergeLang. */
export function mergeArabic(levels, text, file = 'ar') {
  const { levels: out, errors } = mergeLang(levels, text, file, 'ar')
  return { levels: out, errors }
}

export const courseSlug = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')

/**
 * The mixed packs for course chapters: one per part of a course ("GEEN2211 C: all", kept short so it fits a board heading on a small projector) and one for the
 * whole course, in the order the chapters were read. The same clue may not appear in two chapters of one course.
 */
export function coursePacks(chapters, errors = []) {
  const out = []
  const courses = [...new Set(chapters.map((c) => c.meta.course))]
  for (const course of courses) {
    const list = chapters.filter((c) => c.meta.course === course)
    const seen = new Map()
    for (const { meta, levels } of list)
      for (const l of levels)
        for (const x of l) {
          const k = clueNorm(x.q, true)
          if (seen.has(k)) errors.push(`${course}: the clue "${x.q.slice(0, 50)}" is in both ${seen.get(k)} and ${meta.id}`)
          else seen.set(k, meta.id)
        }
    const courseName = list.find((c) => c.meta.courseName)?.meta.courseName
    const mix = (id, name, sub, parts) => {
      const levels = LEVELS.map((_, li) => parts.flatMap((p) => p.levels[li]))
      const group = parts[0].meta.group
      return {
        pack: { id, name, group, levels },
        entry: { id, name, group, course, ...(courseName ? { courseName } : {}), ...(sub ? { sub } : {}), mix: true, counts: levels.map((l) => l.length) },
      }
    }
    const subs = [...new Set(list.map((c) => c.meta.sub).filter(Boolean))]
    if (subs.length && list.some((c) => !c.meta.sub)) errors.push(`${course}: either every chapter has a "sub:" line or none does`)
    for (const sub of subs) out.push(mix(`${courseSlug(course)}-${courseSlug(sub)}`, `${course} ${sub}: all`, sub, list.filter((c) => c.meta.sub === sub)))
    out.push(mix(courseSlug(course), `${course}: all chapters`, null, list))
  }
  return out
}

// Themed nights: questions/nights.json, a list of ready-made game setups.
//   { "id", "name", "nameAr"?, "nameUr"?, "nameTr"?, "about", "aboutAr"?, "aboutUr"?, "aboutTr"?, "cats": [1 to 6 category ids], "teams"?: [2 to 4 names], "teamsAr"?, "teamsUr"?, "teamsTr"?, "pictures"?: true (draw picture questions where a level has them),
//     "extras"?: { "golden": 0-3, "steal": 0-3, "crowd": 0-2, "streak", "comeback", "lightning", "final": true/false } }
export function checkNights(nights, ids) {
  const errors = []
  if (!Array.isArray(nights)) return ['nights.json must be a list']
  const seen = new Set()
  nights.forEach((n, i) => {
    const at = `nights.json #${i + 1}`
    if (!n || typeof n !== 'object') return errors.push(`${at} is not an object`)
    if (typeof n.id !== 'string' || !/^[a-z0-9-]+$/.test(n.id)) errors.push(`${at} needs an "id" of lowercase letters, digits and dashes`)
    else if (seen.has(n.id)) errors.push(`${at} duplicate id "${n.id}"`)
    else seen.add(n.id)
    if (typeof n.name !== 'string' || !n.name.trim() || n.name.length > 40) errors.push(`${at} needs a "name" of up to 40 characters`)
    if (typeof n.about !== 'string' || n.about.length > 200) errors.push(`${at} needs an "about" of up to 200 characters`)
    for (const k of ['nameAr', 'nameUr', 'nameTr']) if (n[k] !== undefined && (typeof n[k] !== 'string' || !n[k].trim() || n[k].length > 40)) errors.push(`${at} "${k}" must be up to 40 characters`)
    for (const k of ['aboutAr', 'aboutUr', 'aboutTr']) if (n[k] !== undefined && (typeof n[k] !== 'string' || n[k].length > 200)) errors.push(`${at} "${k}" must be up to 200 characters`)
    if (!Array.isArray(n.cats) || n.cats.length < 1 || n.cats.length > 6) errors.push(`${at} needs 1 to 6 "cats"`)
    else for (const c of n.cats) if (!ids.includes(c)) errors.push(`${at} unknown category "${c}"`)
    for (const k of ['teams', 'teamsAr', 'teamsUr', 'teamsTr']) if (n[k] !== undefined && (!Array.isArray(n[k]) || n[k].length < 2 || n[k].length > 4 || n[k].some((t) => typeof t !== 'string' || !t.trim() || t.length > 24))) errors.push(`${at} "${k}" must be 2 to 4 names of up to 24 characters`)
    if (n.pictures !== undefined && typeof n.pictures !== 'boolean') errors.push(`${at} "pictures" must be true or false`)
    const x = n.extras ?? {}
    for (const [k, max] of [['golden', 3], ['steal', 3], ['crowd', 2]]) if (x[k] !== undefined && !(Number.isInteger(x[k]) && x[k] >= 0 && x[k] <= max)) errors.push(`${at} extras.${k} must be 0 to ${max}`)
    for (const k of ['streak', 'comeback', 'lightning', 'final']) if (x[k] !== undefined && typeof x[k] !== 'boolean') errors.push(`${at} extras.${k} must be true or false`)
  })
  return errors
}

function main() {
  mkdirSync(outDir, { recursive: true })
  if (existsSync(join(srcDir, 'img'))) cpSync(join(srcDir, 'img'), join(outDir, 'img'), { recursive: true })
  const files = readdirSync(srcDir).filter((f) => f.endsWith('.txt')).sort()
  const index = []
  const chapters = []
  let errors = []
  for (const f of files) {
    let { meta, levels, modes, errors: errs } = parsePack(readFileSync(join(srcDir, f), 'utf8'), f)
    errors = errors.concat(errs)
    if (errs.length) continue
    const counts = {}
    let bad = false
    for (const lang of Object.keys(LANGS)) {
      const path = join(srcDir, lang, f)
      if (!existsSync(path)) continue
      const m = mergeLang(levels, readFileSync(path, 'utf8'), `${lang}/${f}`, lang, modes)
      errors = errors.concat(m.errors)
      if (m.errors.length) { bad = true; continue }
      levels = m.levels
      modes = m.modes
      const key = `name${LANGS[lang]}`
      if (m.name && !meta[key]) meta[key] = m.name
      counts[lang] = levels.reduce((s, l) => s + l.length, 0)
    }
    if (bad) continue
    // Each question gets a key made from its own words, so adding, removing or moving lines in a file
    // doesn't change which question a saved "already played" or "taken out of play" mark points to.
    levels = levels.map((l) => l.map((x) => ({ ...x, qk: questionKey(x, !!meta.course) })))
    if (modes) modes = Object.fromEntries(Object.entries(modes).map(([m, l]) => [m, l.map((x) => ({ ...x, qk: questionKey(x) }))]))
    const names = Object.fromEntries(['nameAr', 'nameUr', 'nameTr'].filter((k) => meta[k]).map((k) => [k, meta[k]]))
    const pack = { id: meta.id, name: meta.name, ...names, group: meta.group, levels, ...(modes ? { modes } : {}) }
    writeFileSync(join(outDir, `${meta.id}.json`), JSON.stringify(pack))
    const entry = { id: meta.id, name: meta.name, ...names, group: meta.group, ...(meta.course ? { course: meta.course, ...(meta.courseName ? { courseName: meta.courseName } : {}), ...(meta.sub ? { sub: meta.sub } : {}) } : {}), counts: levels.map((l) => l.length) }
    if (meta.course) chapters.push({ meta, levels })
    if (modes) entry.modes = Object.fromEntries(Object.entries(modes).map(([m, l]) => [m, l.length]))
    // How many picture questions the category has, for the picture round
    const pics = levels.reduce((n, l) => n + l.filter((q) => q.img).length, 0)
    if (pics) entry.pics = pics
    index.push(entry)
    console.log(`${meta.id.padEnd(18)} ${levels.map((l) => String(l.length).padStart(4)).join(' ')}  total ${levels.reduce((s, l) => s + l.length, 0)}  ${Object.keys(LANGS).map((l) => `${l} ${counts[l] ?? 0}`).join('  ')}`)
  }
  for (const m of coursePacks(chapters, errors)) {
    writeFileSync(join(outDir, `${m.pack.id}.json`), JSON.stringify(m.pack))
    index.push(m.entry)
    console.log(`${m.pack.id.padEnd(18)} ${m.pack.levels.map((l) => String(l.length).padStart(4)).join(' ')}  (mix)`)
  }
  const ids = index.map((c) => c.id)
  ids.forEach((id, i) => { if (ids.indexOf(id) !== i) errors.push(`duplicate category id "${id}"`) })
  if (errors.length) {
    console.error(errors.join('\n'))
    console.error(`\n${errors.length} problem(s) found`)
    process.exit(1)
  }
  writeFileSync(join(outDir, 'index.json'), JSON.stringify(index))
  const nightsPath = join(srcDir, 'nights.json')
  const nights = existsSync(nightsPath) ? JSON.parse(readFileSync(nightsPath, 'utf8')) : []
  const nightErrors = checkNights(nights, ids)
  if (nightErrors.length) {
    console.error(nightErrors.join('\n'))
    process.exit(1)
  }
  writeFileSync(join(outDir, 'nights.json'), JSON.stringify(nights))
  console.log(`${nights.length} themed nights`)
}

if (process.argv[1] === fileURLToPath(import.meta.url)) main()
