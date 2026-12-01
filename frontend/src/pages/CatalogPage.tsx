import { useEffect, useRef, useState } from 'react'
import { Link, useLocation, useNavigate, useSearchParams } from 'react-router'
import { Pagination } from '../components/Pagination'
import { ResourceList } from '../components/ResourceList'
import { SearchForm } from '../components/SearchForm'
import { StatusMessage } from '../components/StatusMessage'
import { catalogSearchString, parseCatalogQuery } from '../catalogUrl'
import { useApiRequest, type RequestState } from '../hooks/useApiRequest'
import { fetchCatalog } from '../services/api'
import type { CatalogQuery, ResourcePage } from '../types'

/** Itens por página: 6 preenche duas linhas da grade de três colunas. */
const PAGE_SIZE = 6
const DOCUMENT_TITLE = 'Catálogo de Recursos sobre Sustentabilidade'

/** Carrega o catálogo a partir dos critérios em forma de texto (query string). */
function loadCatalog(criteria: string, signal: AbortSignal): Promise<ResourcePage> {
  return fetchCatalog(parseCatalogQuery(new URLSearchParams(criteria)), PAGE_SIZE, signal)
}

/** Id do recurso cujo card deve receber o foco ao voltar do detalhe, se houver. */
function returnFocusId(state: unknown): number | null {
  if (typeof state === 'object' && state !== null && 'focusResourceId' in state) {
    const id = Number(state.focusResourceId)
    return Number.isSafeInteger(id) ? id : null
  }
  return null
}

/** Texto da região de status: anunciado por leitores de tela quando muda. */
function statusText(state: RequestState<ResourcePage>): string {
  if (state.status === 'loading') return 'Carregando recursos…'
  if (state.status === 'error') return 'Não foi possível carregar os recursos.'
  const { total, page, total_pages: totalPages } = state.data
  if (total === 0) return 'Nenhum recurso encontrado.'
  const found = total === 1 ? '1 recurso encontrado' : `${total} recursos encontrados`
  if (page > totalPages) return `${found}. A página ${page} não existe.`
  return `${found}. Página ${page} de ${totalPages}.`
}

export function CatalogPage() {
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()
  const location = useLocation()
  const query = parseCatalogQuery(searchParams)
  const { search, theme, format, page } = query
  // Forma canônica (texto) dos critérios, já sem valores inválidos. Uma nova
  // chamada à API só acontece quando ela muda.
  const currentSearch = catalogSearchString(query)
  const { state, retry } = useApiRequest(loadCatalog, currentSearch)

  const titleRef = useRef<HTMLHeadingElement>(null)
  const resultsHeadingRef = useRef<HTMLHeadingElement>(null)
  const previousPage = useRef(page)

  // Para onde vai o foco ao montar a página (calculado uma única vez):
  // - voltando do detalhe pelo link "Voltar": para o card de onde a pessoa saiu,
  //   para que ela continue a navegação do mesmo ponto;
  // - vindo de outra página por outro caminho: para o título, como numa troca
  //   de página tradicional;
  // - no primeiro carregamento do site (location.key === 'default'): o foco não é movido.
  const [returnToCard] = useState(() => returnFocusId(location.state))
  const [focusTitleOnMount] = useState(() => location.key !== 'default' && returnToCard === null)
  const returnedFocus = useRef(false)

  useEffect(() => {
    document.title = DOCUMENT_TITLE
  }, [])

  useEffect(() => {
    if (focusTitleOnMount) titleRef.current?.focus()
  }, [focusTitleOnMount])

  useEffect(() => {
    // Só depois que os cards carregam, e uma única vez.
    if (returnToCard === null || returnedFocus.current || state.status === 'loading') return
    returnedFocus.current = true
    const cardLink = document.getElementById(`recurso-${returnToCard}`)
    if (cardLink) cardLink.focus()
    else titleRef.current?.focus() // o card não está mais na lista: vai para o título
  }, [returnToCard, state.status])

  function handleRetry() {
    retry()
    // O botão "Tentar novamente" some durante a nova tentativa; o foco vai para
    // o título "Resultados", logo acima da região que anuncia o resultado.
    resultsHeadingRef.current?.focus()
  }

  useEffect(() => {
    // Ao trocar de página de resultados, o foco vai para o título "Resultados":
    // o link clicado pode deixar de existir (ex.: "Próxima" na última página).
    if (page !== previousPage.current) resultsHeadingRef.current?.focus()
    previousPage.current = page
  }, [page])

  function goTo(next: CatalogQuery) {
    const nextSearch = catalogSearchString(next)
    // Mesmos critérios já aplicados: a URL não mudaria e nada aconteceria.
    // Consulta de novo, para que o resultado seja reanunciado e a pessoa
    // tenha um retorno da sua ação.
    if (nextSearch === currentSearch) retry()
    else navigate({ search: nextSearch })
  }

  const hrefForPage = (target: number) => ({ search: catalogSearchString({ ...query, page: target }) })
  const hasCriteria = Boolean(search || theme || format)

  return (
    <>
      {/* Sem nome acessível de propósito: assim não vira uma "região" (landmark)
          a mais; o conteúdo já está dentro do <main>. */}
      <section className="intro">
        <h1 ref={titleRef} tabIndex={-1}>
          Recursos educacionais sobre sustentabilidade
        </h1>
        <p className="intro__text">
          Encontre vídeos, jogos, textos, podcasts e infográficos para aprender sobre água,
          energia, resíduos, biodiversidade, clima e consumo consciente. Busque por
          palavra-chave ou filtre por tema e formato.
        </p>
      </section>

      <SearchForm
        initial={{ search, theme, format }}
        onSubmit={(criteria) => goTo({ ...criteria, page: 1 })}
        onClear={() => goTo({ search: '', theme: '', format: '', page: 1 })}
      />

      <section className="results" aria-labelledby="resultados-titulo">
        <h2 id="resultados-titulo" ref={resultsHeadingRef} tabIndex={-1}>
          Resultados
        </h2>
        {/* Região de status: sempre presente; leitores de tela anunciam as
            mudanças de texto sem mover o foco. Também é visível para todos.
            Usamos role="status" explícito em vez do elemento <output>, cujo
            anúncio como região "live" varia entre leitores de tela. */}
        {/* oxlint-disable-next-line jsx-a11y/prefer-tag-over-role */}
        <p className="results__summary" role="status">
          {statusText(state)}
        </p>

        <div aria-busy={state.status === 'loading'}>
          {state.status === 'error' && (
            <StatusMessage
              variant="error"
              title="Não foi possível carregar os recursos."
              onRetry={handleRetry}
            >
              <p>{state.error.message}</p>
            </StatusMessage>
          )}

          {state.status === 'success' && state.data.items.length === 0 && (
            <StatusMessage variant="empty" title="Nenhum recurso encontrado.">
              {state.data.total > 0 ? (
                <p>
                  Esta página não existe.{' '}
                  <Link to={hrefForPage(1)}>Ir para a primeira página dos resultados</Link>.
                </p>
              ) : hasCriteria ? (
                <p>Tente outra palavra-chave ou remova algum dos filtros.</p>
              ) : (
                <p>O catálogo ainda não tem recursos cadastrados.</p>
              )}
            </StatusMessage>
          )}

          {state.status === 'success' && state.data.items.length > 0 && (
            <ResourceList resources={state.data.items} catalogSearch={currentSearch} />
          )}
        </div>

        {state.status === 'success' && (
          <Pagination
            page={state.data.page}
            totalPages={state.data.total_pages}
            hrefForPage={hrefForPage}
          />
        )}
      </section>
    </>
  )
}
