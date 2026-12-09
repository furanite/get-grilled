import type { Texts } from './lang'
import type { Category, CategorySummary, ItemMode, ModeItem, Question } from './types'

interface PackFile {
  id: string
  name: string
  nameAr?: string
  nameUr?: string
  nameTr?: string
  levels: (Texts & { img?: string; qk?: string })[][]
  modes?: Partial<Record<ItemMode, (ModeItem & { qk?: string })[]>>
}

const base = import.meta.env.BASE_URL

/**
 * Turns a pack file into a category, giving each question a stable id. Built packs carry a key made from
 * each clue's words (qk), so ids survive lines being added or moved; older files fall back to the position.
 */
export function packToCategory(p: PackFile): Category {
  const cat: Category = {
    id: p.id,
    name: p.name,
    nameAr: p.nameAr,
    ...(p.nameUr ? { nameUr: p.nameUr } : {}),
    ...(p.nameTr ? { nameTr: p.nameTr } : {}),
    builtIn: true,
    levels: p.levels.map((lvl, li) => lvl.map(({ qk, ...x }, qi): Question => ({ id: `${p.id}-${li}-${qk ?? qi}`, ...x }))),
  }
  if (p.modes) cat.modes = Object.fromEntries(Object.entries(p.modes).map(([m, list]) => [m, (list ?? []).map(({ qk, ...x }, i) => ({ ...x, id: `${p.id}-${m}-${qk ?? i}` }))]))
  return cat
}

export async function loadIndex(): Promise<CategorySummary[]> {
  const res = await fetch(`${base}packs/index.json`)
  if (!res.ok) throw new Error('Could not load the built-in categories')
  const list = (await res.json()) as Omit<CategorySummary, 'builtIn'>[]
  return list.map((c) => ({ ...c, builtIn: true }))
}

const cache = new Map<string, Promise<Category>>()
export function loadPack(id: string): Promise<Category> {
  if (!cache.has(id)) {
    cache.set(
      id,
      fetch(`${base}packs/${id}.json`).then(async (r) => {
        if (!r.ok) {
          cache.delete(id)
          throw new Error(`Could not load the category "${id}"`)
        }
        return packToCategory((await r.json()) as PackFile)
      }),
    )
  }
  return cache.get(id)!
}

/** A ready-made game setup from questions/nights.json. */
export interface Night {
  id: string
  name: string
  nameAr?: string
  nameUr?: string
  nameTr?: string
  about: string
  aboutAr?: string
  aboutUr?: string
  aboutTr?: string
  cats: string[]
  teams?: string[]
  teamsAr?: string[]
  teamsUr?: string[]
  teamsTr?: string[]
  /** Draw picture questions wherever a level has them. */
  pictures?: boolean
  extras?: { golden?: number; steal?: number; crowd?: number; streak?: boolean; comeback?: boolean; lightning?: boolean; final?: boolean }
}

/** Themed nights. A missing or broken file just means no nights are offered. */
export async function loadNights(): Promise<Night[]> {
  try {
    const res = await fetch(`${base}packs/nights.json`)
    if (!res.ok) return []
    const list = (await res.json()) as unknown
    if (!Array.isArray(list)) return []
    return list.filter((n): n is Night => !!n && typeof n.id === 'string' && typeof n.name === 'string' && Array.isArray(n.cats))
  } catch {
    return []
  }
}
