// Toda a comunicação com a API REST fica aqui.
// Em desenvolvimento, o Vite repassa /api para a API FastAPI (vite.config.ts).
import type { CatalogQuery, Resource, ResourcePage } from '../types'

const API_BASE = '/api/v1'

/** Erro de chamada à API, com mensagem pronta para exibir. */
export class ApiError extends Error {
  /** Código HTTP; null quando a API não respondeu (falha de rede). */
  readonly status: number | null

  constructor(message: string, status: number | null) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

async function getJson<T>(path: string, signal?: AbortSignal): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${API_BASE}${path}`, {
      headers: { Accept: 'application/json' },
      signal,
    })
  } catch (error) {
    // Cancelamento não é erro de comunicação: repassa para quem chamou.
    if (error instanceof DOMException && error.name === 'AbortError') throw error
    throw new ApiError(
      'Não foi possível conectar ao servidor. Verifique sua conexão e tente novamente.',
      null,
    )
  }

  if (!response.ok) {
    throw new ApiError(await errorMessage(response), response.status)
  }
  return (await response.json()) as T
}

/** Extrai a mensagem do corpo de erro da API ({"detail": ...}). */
async function errorMessage(response: Response): Promise<string> {
  // 502, 503 e 504: servidor fora do ar ou inacessível (por exemplo, quando o
  // proxy não consegue falar com a API). Mensagem sem jargão técnico.
  const unavailable = [502, 503, 504].includes(response.status)
  const fallback = unavailable
    ? 'O serviço está indisponível no momento. Tente novamente em instantes.'
    : `Ocorreu um erro no servidor (código ${response.status}). Tente novamente.`
  try {
    const body: unknown = await response.json()
    if (typeof body === 'object' && body !== null && 'detail' in body) {
      const { detail } = body
      if (typeof detail === 'string') return detail
      // 422: lista de problemas de validação, cada um com "msg".
      if (Array.isArray(detail)) {
        const messages = detail
          .map((item: unknown) =>
            typeof item === 'object' && item !== null && 'msg' in item ? String(item.msg) : '',
          )
          .filter(Boolean)
        if (messages.length > 0) return messages.join(' ')
      }
    }
  } catch {
    // corpo ausente ou não JSON: usa a mensagem genérica
  }
  return fallback
}

/** Busca uma página do catálogo: usa a busca se houver termo; senão, a listagem. */
export function fetchCatalog(
  query: CatalogQuery,
  pageSize: number,
  signal?: AbortSignal,
): Promise<ResourcePage> {
  const params = new URLSearchParams({
    page: String(query.page),
    page_size: String(pageSize),
  })
  if (query.theme) params.set('theme', query.theme)
  if (query.format) params.set('format', query.format)

  if (query.search) {
    params.set('q', query.search)
    return getJson<ResourcePage>(`/resources/search?${params}`, signal)
  }
  return getJson<ResourcePage>(`/resources?${params}`, signal)
}

export function fetchResource(id: number, signal?: AbortSignal): Promise<Resource> {
  return getJson<Resource>(`/resources/${id}`, signal)
}
