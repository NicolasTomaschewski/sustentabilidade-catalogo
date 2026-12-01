// Tipos que espelham os schemas da API (backend/app/schemas.py).
import taxonomy from './taxonomy.json'

// Os valores aceitos de tema e formato vêm das chaves de taxonomy.json,
// que um teste do backend compara com os enums da API.
export type Theme = keyof typeof taxonomy.themes
export type Format = keyof typeof taxonomy.formats

export interface AgeRange {
  min: number
  max: number
}

export interface Resource {
  id: number
  title: string
  description: string
  theme: Theme
  format: Format
  age_range: AgeRange
  link: string
  license: string
}

export interface ResourcePage {
  items: Resource[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

/** Critérios do catálogo, lidos da URL e enviados à API. */
export interface CatalogQuery {
  search: string
  theme: Theme | ''
  format: Format | ''
  page: number
}
