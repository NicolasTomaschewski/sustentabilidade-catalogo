// Rótulos em português para os valores de tema e formato da API.
import taxonomy from './taxonomy.json'
import type { Format, Theme } from './types'

export const THEME_LABELS: Record<Theme, string> = taxonomy.themes
export const FORMAT_LABELS: Record<Format, string> = taxonomy.formats

export const THEMES = Object.keys(THEME_LABELS) as Theme[]
export const FORMATS = Object.keys(FORMAT_LABELS) as Format[]

export function isTheme(value: string): value is Theme {
  return Object.hasOwn(THEME_LABELS, value)
}

export function isFormat(value: string): value is Format {
  return Object.hasOwn(FORMAT_LABELS, value)
}

/** "10 a 14 anos"; quando min e max são iguais, "12 anos". */
export function formatAgeRange(min: number, max: number): string {
  return min === max ? `${min} anos` : `${min} a ${max} anos`
}
