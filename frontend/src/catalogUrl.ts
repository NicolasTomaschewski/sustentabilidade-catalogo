// Conversão entre a query string da página (?busca=&tema=&formato=&pagina=)
// e os critérios do catálogo. A URL é a única fonte do estado dos filtros:
// assim, voltar/avançar no navegador, recarregar e compartilhar o link funcionam.
import { isFormat, isTheme } from './labels'
import { normalizeSpaces, validateSearch } from './searchRules'
import type { CatalogQuery } from './types'

export function parseCatalogQuery(params: URLSearchParams): CatalogQuery {
  const theme = params.get('tema') ?? ''
  const format = params.get('formato') ?? ''
  const page = Number(params.get('pagina'))
  const search = normalizeSpaces(params.get('busca') ?? '')
  return {
    // Valores inválidos digitados na URL são ignorados em vez de gerar erro.
    search: validateSearch(search) === null ? search : '',
    theme: isTheme(theme) ? theme : '',
    format: isFormat(format) ? format : '',
    page: Number.isSafeInteger(page) && page >= 1 ? page : 1,
  }
}

export function catalogSearchString(query: CatalogQuery): string {
  const params = new URLSearchParams()
  if (query.search) params.set('busca', query.search)
  if (query.theme) params.set('tema', query.theme)
  if (query.format) params.set('formato', query.format)
  if (query.page > 1) params.set('pagina', String(query.page))
  const text = params.toString()
  return text ? `?${text}` : ''
}
