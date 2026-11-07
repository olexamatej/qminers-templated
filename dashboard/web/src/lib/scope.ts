/**
 * The three PnL scopes the dashboard shows, always in this order and with these names:
 * the whole tape (saved audit, may be absent), the active split's reset account, and the zoomed window.
 */
export const SCOPE = {
  whole: 'Celá páska',
  split: (split: string) => `Split ${split}`,
  window: 'Okno',
} as const

export const WHOLE_MISSING = 'Výsledek celé pásky není uložen. Split PnL se za něj nedosazuje.'
