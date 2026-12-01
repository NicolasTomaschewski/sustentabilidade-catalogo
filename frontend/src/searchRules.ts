// Regras do termo de busca, iguais às da API (backend/app/schemas.py).

export const SEARCH_MIN_LENGTH = 2
export const SEARCH_MAX_LENGTH = 100
const HAS_LETTER_OR_NUMBER = /[\p{L}\p{N}]/u

/** Normaliza espaços como a API: remove das pontas e reduz repetidos a um. */
export function normalizeSpaces(value: string): string {
  return value.trim().replace(/\s+/g, ' ')
}

/** Mensagem de erro do termo já normalizado, ou null se for válido.
 *  Termo vazio é válido: significa "sem busca" (listagem com filtros). */
export function validateSearch(term: string): string | null {
  if (term === '') return null
  if (term.length < SEARCH_MIN_LENGTH) {
    return `Digite pelo menos ${SEARCH_MIN_LENGTH} caracteres para buscar.`
  }
  if (!HAS_LETTER_OR_NUMBER.test(term)) {
    return 'O termo de busca deve conter ao menos uma letra ou um número.'
  }
  return null
}
