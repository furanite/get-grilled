import credits from '../../questions/img/credits.json'

/** The credit line for a built-in photo (author, licence, Wikimedia Commons), or nothing for drawings and host pictures. */
export function photoCredit(img?: string): string | undefined {
  if (!img || !img.startsWith('packs/img/')) return undefined
  return (credits as Record<string, string>)[img.slice('packs/img/'.length)]
}

/**
 * The credit line for a question's photo. On the Raspberry Pi the room's devices get pictures under random
 * names (so a file name can't give the answer away), so the host sends the credit with the question.
 */
export const creditOf = (q?: { img?: string; credit?: string } | null): string | undefined => q?.credit ?? photoCredit(q?.img)
