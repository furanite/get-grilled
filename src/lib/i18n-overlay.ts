/** Every key optional, all the way down: a translation may leave words in English until they are translated. */
export type Deep<T> = { [K in keyof T]?: T[K] extends (...a: never[]) => unknown ? T[K] : T[K] extends readonly unknown[] ? T[K] : T[K] extends object ? Deep<T[K]> : T[K] }

/** The English words with a translation laid over them; anything the translation leaves out stays English. */
export function overlay<T extends object>(base: T, over: Deep<T>): T {
  const out = { ...base } as Record<string, unknown>
  for (const [k, v] of Object.entries(over)) {
    const b = (base as Record<string, unknown>)[k]
    out[k] = v && typeof v === 'object' && !Array.isArray(v) && b && typeof b === 'object' && !Array.isArray(b) ? overlay(b as object, v as object) : v
  }
  return out as T
}
