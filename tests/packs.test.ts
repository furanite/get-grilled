import { describe, expect, it } from 'vitest'
import { existsSync, readdirSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
// @ts-expect-error plain JS build script
import { parsePack, mergeArabic, mergeLang, coursePacks } from '../scripts/build-packs.mjs'

const dir = join(__dirname, '..', 'questions')

describe('course chapters', () => {
  const ch = (id: string, sub: string | null, clue: string) =>
    parsePack(`id: ${id}\nname: ${id}\ngroup: engineering\ncourse: GEEN2211\ncourseName: Engineering Computing\n${sub ? `sub: ${sub}\n` : ''}## 100\n${clue} A :: a\n## 200\n${clue} B :: b\n## 300\n${clue} C :: c\n## 400\n${clue} D :: d\n## 500\n${clue} E :: e\n`, id)
  it('reads course, course name and part', () => {
    const r = ch('geen2211-c-loops', 'C', 'Loop')
    expect(r.errors).toEqual([])
    expect(r.meta).toMatchObject({ course: 'GEEN2211', courseName: 'Engineering Computing', sub: 'C' })
    expect(parsePack('id: x\nname: X\ngroup: general\nsub: C\n## 100\nA :: a\n## 200\nB :: b\n## 300\nC :: c\n## 400\nD :: d\n## 500\nE :: e\n', 'x').errors.join()).toMatch(/need a "course:"/)
  })
  it('mixes chapters into one pack per part and one for the whole course', () => {
    const errors: string[] = []
    const out = coursePacks([ch('geen2211-c-loops', 'C', 'Loop'), ch('geen2211-c-arrays', 'C', 'Array'), ch('geen2211-py-lists', 'Python', 'List')], errors)
    expect(errors).toEqual([])
    expect(out.map((m: { pack: { id: string } }) => m.pack.id)).toEqual(['geen2211-c', 'geen2211-python', 'geen2211'])
    expect(out[0].entry).toMatchObject({ course: 'GEEN2211', courseName: 'Engineering Computing', sub: 'C', mix: true, counts: [2, 2, 2, 2, 2] })
    expect(out[2].entry.sub).toBeUndefined()
    expect(out[2].entry.counts).toEqual([3, 3, 3, 3, 3])
  })
  it('refuses the same clue in two chapters of a course', () => {
    const errors: string[] = []
    coursePacks([ch('geen2211-c-loops', 'C', 'Loop'), ch('geen2211-py-loops', 'Python', 'Loop')], errors)
    expect(errors.join()).toMatch(/in both geen2211-c-loops and geen2211-py-loops/)
  })
})

describe('question file parser', () => {
  it('reads a valid file', () => {
    const r = parsePack('id: t\nname: T\nnameAr: ت\ngroup: cces\n## 100\nA? :: a\n## 200\nB? :: b\n## 300\nC? :: c\n## 400\nD? :: d\n## 500\nE? :: e\n')
    expect(r.errors).toEqual([])
    expect(r.meta).toEqual({ id: 't', name: 'T', nameAr: 'ت', group: 'cces' })
    expect(r.levels.map((l: unknown[]) => l.length)).toEqual([1, 1, 1, 1, 1])
  })
  it('reports every kind of problem', () => {
    const r = parsePack('name: T\nbefore :: x\n## 100\nno separator\na :: \nx :: y :: z\nSame clue! :: 1\nsame clue :: 2\n## 600\n', 'f')
    const all = r.errors.join('\n')
    expect(all).toMatch(/invalid "id:"/)
    expect(all).toMatch(/before any "## level"/)
    expect(all).toMatch(/exactly one " :: "/)
    expect(all).toMatch(/empty clue or answer/)
    expect(all).toMatch(/duplicate clue/)
    expect(all).toMatch(/unknown level "600"/)
    expect(all).toMatch(/level 200 has 0 questions/)
    expect(all).toMatch(/"group:" must be one of/)
  })
})

describe('answers that contain "::"', () => {
  it('only a standalone " :: " separates clue and answer, so IPv6 addresses work', () => {
    const r = parsePack('id: t\nname: T\ngroup: cces\n## 100\nLoopback? :: ::1\n## 200\nPrefix? :: fe80::/10\n## 300\nC? :: c\n## 400\nD? :: d\n## 500\nE? :: 2001:db8::1\n')
    expect(r.errors).toEqual([])
    expect(r.levels[0][0]).toEqual({ q: 'Loopback?', a: '::1' })
    expect(r.levels[4][0].a).toBe('2001:db8::1')
  })
})

describe('Arabic question files', () => {
  const en = parsePack('id: t\nname: T\ngroup: general\n## 100\nOne :: 1938\nTwo :: b\n## 200\nB :: b\n## 300\nC :: c\n## 400\nD :: d\n## 500\nE :: e\n').levels
  it('pairs each Arabic line with its English question', () => {
    const r = mergeArabic(en, '## 100\nواحد :: ١٩٣٨\nاثنان :: ب\n## 200\nب :: ب\n## 300\nج :: ج\n## 400\nد :: د\n## 500\nه :: ه\n')
    expect(r.errors).toEqual([])
    expect(r.levels[0][0]).toEqual({ q: 'One', a: '1938', qAr: 'واحد', aAr: '١٩٣٨' })
    expect(r.levels[0][1].aAr).toBe('ب')
  })
  it('catches missing lines and lines out of step', () => {
    const short = mergeArabic(en, '## 100\nواحد :: 1938\n## 200\nب :: ب\n## 300\nج :: ج\n## 400\nد :: د\n## 500\nه :: ه\n')
    expect(short.errors.join()).toMatch(/level 100 has 1 Arabic lines but 2/)
    const swapped = mergeArabic(en, '## 100\nاثنان :: ب\nواحد :: 1938\n## 200\nب :: ب\n## 300\nج :: ج\n## 400\nد :: د\n## 500\nه :: ه\n')
    expect(swapped.errors.join()).toMatch(/out of step/)
    expect(mergeArabic(en, 'بلا عنوان :: x\n').errors.join()).toMatch(/before any/)
    // "=" keeps a question English in the Arabic game, and still counts as its line
    const same = mergeArabic(en, '## 100\nواحد :: ١٩٣٨\n=\n## 200\nب :: ب\n## 300\nج :: ج\n## 400\nد :: د\n## 500\nه :: ه\n')
    expect(same.errors).toEqual([])
    expect(same.levels[0][1].qAr).toBeUndefined()
    expect(same.levels[0][0].qAr).toBe('واحد')
  })
})

describe('built-in question files', () => {
  const files = readdirSync(dir).filter((f) => f.endsWith('.txt'))
  it('a picture is written {img:name} at the end of a clue', () => {
    const r = parsePack('id: t\nname: T\ngroup: cces\n## 100\nName this gate. {img:gate-and.svg} :: AND\nName this gate. {img:gate-or.svg} :: OR\n## 200\nB :: b\n## 300\nC :: c\n## 400\nD :: d\n## 500\nE :: e\n')
    expect(r.errors).toEqual([])
    expect(r.levels[0]).toEqual([{ q: 'Name this gate.', a: 'AND', img: 'packs/img/gate-and.svg' }, { q: 'Name this gate.', a: 'OR', img: 'packs/img/gate-or.svg' }])
    const bad = parsePack('id: t\nname: T\ngroup: cces\n## 100\nX {img:nope.svg} :: a\nY {img:../x} :: b\n## 200\nB :: b\n## 300\nC :: c\n## 400\nD :: d\n## 500\nE :: e\n')
    expect(bad.errors.join()).toMatch(/not found/)
    expect(bad.errors.join()).toMatch(/must be written/)
  })
  it('exist', () => expect(files.length).toBeGreaterThanOrEqual(6))
  // New categories are English-only by the owner's choice (2026-11-10), so Arabic files are optional,
  // but every Arabic file must belong to an English file.
  it('every group has categories and every Arabic file has an English file', () => {
    const groups = files.map((f) => /^group:\s*(\S+)/m.exec(readFileSync(join(dir, f), 'utf8'))?.[1])
    for (const g of ['engineering', 'cces', 'general', 'finance', 'law', 'design', 'humanities']) expect(groups).toContain(g)
    for (const f of readdirSync(join(dir, 'ar')).filter((n) => n.endsWith('.txt'))) expect(files, f).toContain(f)
  })
  for (const f of files) {
    it(`${f} has no problems`, () => {
      const r = parsePack(readFileSync(join(dir, f), 'utf8'), f)
      expect(r.errors).toEqual([])
      // 100 per level, plus a few picture questions in some CCES categories.
      // A category where every question is a picture (drawn by hand, e.g. flags) needs at least 30 per level.
      const allPics = r.levels.every((l: { img?: string }[]) => l.every((q) => q.img))
      // A course chapter (GEEN2211, CS1) needs 50 per level, the owner's choice on 2026-11-29.
      const chapter = !!r.meta.course
      const min = chapter ? 50 : allPics ? 30 : 100
      r.levels.forEach((l: unknown[]) => expect(l.length).toBeGreaterThanOrEqual(min))
      for (const l of r.levels) for (const q of l as { img?: string }[]) if (q.img) expect(existsSync(join(dir, 'img', q.img.replace('packs/img/', ''))), q.img).toBe(true)
      for (const lang of ['ar', 'ur', 'tr']) {
        const path = join(dir, lang, f)
        if (existsSync(path)) expect(mergeLang(r.levels, readFileSync(path, 'utf8'), `${lang}/${f}`, lang, r.modes).errors).toEqual([])
      }
    })
  }
})

describe('picture nights', () => {
  it('every level of every category in a picture night has at least one picture question', () => {
    const nights = JSON.parse(readFileSync(join(dir, 'nights.json'), 'utf8')) as { id: string; cats: string[]; pictures?: boolean }[]
    const pic = nights.filter((n) => n.pictures)
    expect(pic.length).toBeGreaterThan(0)
    for (const n of pic)
      for (const c of n.cats) {
        const { levels } = parsePack(readFileSync(join(dir, `${c}.txt`), 'utf8'), `${c}.txt`)
        levels.forEach((l: { img?: string }[], i: number) => expect(l.some((q) => q.img), `${n.id}: ${c} level ${i + 1} has no picture`).toBe(true))
      }
  })
})

describe('Urdu and Turkish question files', () => {
  const text = `id: t\nname: T\ngroup: general\n## 100\nOne :: 1\n## 200\nTwo :: b\n## 300\nThree :: c\n## 400\nFour :: d\n## 500\nFive :: e\n## clues\nHard | easy :: X\n## odd\nA | B | C | D :: D, because\n`
  const en = parsePack(text, 't.txt')
  it('pairs each line with its English question, and takes the name and special rounds', () => {
    const tr = `name: Tee\n## 100\nBir :: 1\n## 200\nİki :: b\n## 300\nÜç :: c\n## 400\nDört :: d\n## 500\nBeş :: e\n## clues\nZor | kolay :: X\n## odd\nA | B | C | D :: D, çünkü\n`
    const r = mergeLang(en.levels, tr, 'tr/t.txt', 'tr', en.modes)
    expect(r.errors).toEqual([])
    expect(r.name).toBe('Tee')
    expect(r.levels[0][0]).toMatchObject({ q: 'One', qTr: 'Bir', aTr: '1' })
    expect(r.modes!.clues![0]).toMatchObject({ q: 'Hard | easy', qTr: 'Zor | kolay' })
    expect(r.modes!.odd![0].aTr).toBe('D, çünkü')
  })
  it('keeps the special rounds English when a section is left out, and checks the clue count', () => {
    const ur = `## 100\nایک :: 1\n## 200\nدو :: b\n## 300\nتین :: c\n## 400\nچار :: d\n## 500\nپانچ :: e\n`
    const r = mergeLang(en.levels, ur, 'ur/t.txt', 'ur', en.modes)
    expect(r.errors).toEqual([])
    expect(r.modes!.clues![0].qUr).toBeUndefined()
    const bad = mergeLang(en.levels, ur + '## clues\nصرف ایک :: X\n', 'ur/t.txt', 'ur', en.modes)
    expect(bad.errors.join()).toMatch(/needs 2 parts/)
  })
})
