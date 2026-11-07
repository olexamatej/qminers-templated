// Validated categorical palette (dataviz reference instance); fixed order, colour follows the run.
const LIGHT = ['#2a78d6', '#eb6834', '#1baf7a', '#eda100', '#e87ba4', '#008300', '#6250d6', '#e34948']
const DARK = ['#3987e5', '#d95926', '#199e70', '#c98500', '#d55181', '#008300', '#9085e9', '#e66767']

export const seriesColor = (slot: number, dark: boolean) => (dark ? DARK : LIGHT)[slot % 8]

export function chrome(dark: boolean) {
  return dark
    ? { surface: '#1b1e24', text: '#c4c8d0', muted: '#878d99', grid: '#262a31', axis: '#363b44', price: '#e6e9ee', up: '#3987e5', down: '#e66767', neutral: '#2c3038' }
    : { surface: '#ffffff', text: '#4b5160', muted: '#868c99', grid: '#eceef2', axis: '#d5d9e0', price: '#232833', up: '#2a78d6', down: '#e34948', neutral: '#eef0f3' }
}

/** Diverging blue (positive) / red (negative) cell background around a gray midpoint. */
export function diverging(value: number | null | undefined, scale: number, dark: boolean) {
  if (value === null || value === undefined || !scale) return undefined
  const a = Math.min(1, Math.abs(value) / scale) * (dark ? 0.55 : 0.45)
  const rgb = value >= 0 ? (dark ? '57,135,229' : '42,120,214') : (dark ? '230,103,103' : '227,73,72')
  return `rgba(${rgb},${a.toFixed(3)})`
}
