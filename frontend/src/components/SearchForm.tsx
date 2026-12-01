import { useId, useRef, useState, type FormEvent } from 'react'
import { FORMATS, FORMAT_LABELS, THEMES, THEME_LABELS, isFormat, isTheme } from '../labels'
import { SEARCH_MAX_LENGTH, normalizeSpaces, validateSearch } from '../searchRules'
import type { CatalogQuery } from '../types'

type Criteria = Omit<CatalogQuery, 'page'>

interface SearchFormProps {
  initial: Criteria
  onSubmit: (criteria: Criteria) => void
  onClear: () => void
}

/**
 * Formulário de busca e filtros. Os critérios só são aplicados ao enviar o
 * formulário (botão "Buscar" ou Enter), e não a cada mudança de um <select>:
 * com teclado, as setas mudam a opção uma a uma, e aplicar a cada mudança
 * geraria várias requisições e anúncios para leitores de tela.
 */
export function SearchForm({ initial, onSubmit, onClear }: SearchFormProps) {
  const [search, setSearch] = useState(initial.search)
  const [theme, setTheme] = useState(initial.theme)
  const [format, setFormat] = useState(initial.format)
  const [error, setError] = useState<string | null>(null)
  const searchInput = useRef<HTMLInputElement>(null)
  const id = useId()

  // Quando os critérios aplicados mudam por fora do formulário (por exemplo,
  // botões Voltar/Avançar do navegador), os campos são atualizados para refleti-los.
  // O formulário NÃO é recriado: recriá-lo destruiria o elemento com foco
  // (o botão "Buscar"), e o foco se perderia. Padrão do React para ajustar
  // estado quando uma prop muda: comparar com o valor anterior durante a renderização.
  const appliedKey = `${initial.search}|${initial.theme}|${initial.format}`
  const [syncedKey, setSyncedKey] = useState(appliedKey)
  if (syncedKey !== appliedKey) {
    setSyncedKey(appliedKey)
    setSearch(initial.search)
    setTheme(initial.theme)
    setFormat(initial.format)
    setError(null)
  }

  const hasCriteria = Boolean(initial.search || initial.theme || initial.format)

  function handleClear() {
    onClear()
    // O botão "Limpar filtros" deixa de existir depois de limpar; o foco vai
    // para o início do formulário, em vez de se perder.
    searchInput.current?.focus()
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const term = normalizeSpaces(search)
    const problem = validateSearch(term)
    setError(problem)
    if (problem) {
      // Leva o foco ao campo com problema; a mensagem é lida por estar
      // associada ao campo (aria-describedby).
      searchInput.current?.focus()
      return
    }
    setSearch(term)
    onSubmit({ search: term, theme, format })
  }

  return (
    // <search> é o elemento HTML nativo para a região de busca (landmark).
    <search aria-label="Buscar e filtrar recursos">
      <form className="search-form" onSubmit={handleSubmit} noValidate>
      <div className="search-form__field search-form__field--search">
        <label htmlFor={`${id}-busca`}>Palavra-chave</label>
        <input
          ref={searchInput}
          id={`${id}-busca`}
          type="search"
          value={search}
          maxLength={SEARCH_MAX_LENGTH}
          onChange={(event) => setSearch(event.target.value)}
          aria-invalid={error ? true : undefined}
          aria-describedby={error ? `${id}-busca-dica ${id}-busca-erro` : `${id}-busca-dica`}
        />
        <p id={`${id}-busca-dica`} className="field-hint">
          Procura no título e na descrição. Ex.: energia solar
        </p>
        {/* Região live sempre presente (vazia quando não há erro): o erro é
            anunciado mesmo quando o foco já está no campo. Só mudar a
            descrição (aria-describedby) de um campo já focado não gera anúncio. */}
        <div aria-live="polite">
          {error && (
            <p id={`${id}-busca-erro`} className="field-error">
              <span aria-hidden="true">⚠ </span>
              {error}
            </p>
          )}
        </div>
      </div>

      <div className="search-form__field">
        <label htmlFor={`${id}-tema`}>Tema</label>
        <select
          id={`${id}-tema`}
          value={theme}
          onChange={(event) => setTheme(isTheme(event.target.value) ? event.target.value : '')}
        >
          <option value="">Todos os temas</option>
          {THEMES.map((value) => (
            <option key={value} value={value}>
              {THEME_LABELS[value]}
            </option>
          ))}
        </select>
      </div>

      <div className="search-form__field">
        <label htmlFor={`${id}-formato`}>Formato</label>
        <select
          id={`${id}-formato`}
          value={format}
          onChange={(event) => setFormat(isFormat(event.target.value) ? event.target.value : '')}
        >
          <option value="">Todos os formatos</option>
          {FORMATS.map((value) => (
            <option key={value} value={value}>
              {FORMAT_LABELS[value]}
            </option>
          ))}
        </select>
      </div>

      <div className="search-form__actions">
        <button type="submit" className="button button--primary">
          Buscar
        </button>
        {hasCriteria && (
          <button type="button" className="button button--secondary" onClick={handleClear}>
            Limpar filtros
          </button>
        )}
      </div>
      </form>
    </search>
  )
}
