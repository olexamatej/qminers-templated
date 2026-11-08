export const SCOPE = {
  whole: 'PnL · celý TRAIN dataset',
  split: (_split: string) => 'TRAIN · celá páska',
  window: 'Okno',
} as const

export const WHOLE_MISSING = 'Výsledek celého TRAIN datasetu není uložen.'
