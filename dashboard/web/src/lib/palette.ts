// Validated categorical palette (dataviz reference instance); fixed order, colour follows the run.
const LIGHT = ['#2a78d6', '#eb6834', '#1baf7a', '#eda100', '#e87ba4', '#008300', '#6250d6', '#e34948']
const DARK = ['#3987e5', '#d95926', '#199e70', '#c98500', '#d55181', '#008300', '#9085e9', '#e66767']

export const seriesColor = (slot: number, dark: boolean) => (dark ? DARK : LIGHT)[slot % 8]

export function chrome(dark: boolean) {
  return dark
    ? { surface: '#1a1a19', text: '#c3c2b7', muted: '#8b8a83', grid: '#2c2c2a', axis: '#3d3d3a', price: '#e8e7e2', up: '#3987e5', down: '#e66767', neutral: '#383835' }
    : { surface: '#fcfcfb', text: '#52514e', muted: '#8b8a83', grid: '#ecebe8', axis: '#d6d5d0', price: '#2a2a28', up: '#2a78d6', down: '#e34948', neutral: '#f0efec' }
}

/** Diverging blue (positive) / red (negative) cell background around a gray midpoint. */
export function diverging(value: number | null | undefined, scale: number, dark: boolean) {
  if (value === null || value === undefined || !scale) return undefined
  const a = Math.min(1, Math.abs(value) / scale) * (dark ? 0.55 : 0.45)
  const rgb = value >= 0 ? (dark ? '57,135,229' : '42,120,214') : (dark ? '230,103,103' : '227,73,72')
  return `rgba(${rgb},${a.toFixed(3)})`
}
