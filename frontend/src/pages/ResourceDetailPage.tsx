import { useEffect, useRef, useState } from 'react'
import { Link, useLocation, useParams } from 'react-router'
import { Badge } from '../components/Badge'
import { StatusMessage } from '../components/StatusMessage'
import { useApiRequest } from '../hooks/useApiRequest'
import { FORMAT_LABELS, THEME_LABELS, formatAgeRange } from '../labels'
import { ApiError, fetchResource } from '../services/api'
import type { Resource } from '../types'

const SITE_TITLE = 'Catálogo de Recursos sobre Sustentabilidade'

/** Carrega o recurso; um id inválido na URL é tratado como recurso inexistente. */
function loadResource(id: number | null, signal: AbortSignal): Promise<Resource> {
  if (id === null) return Promise.reject(new ApiError('Recurso não encontrado.', 404))
  return fetchResource(id, signal)
}

/** Lê o id da URL; retorna null se não for um inteiro positivo. */
function parseId(value: string | undefined): number | null {
  const id = Number(value)
  return Number.isSafeInteger(id) && id >= 1 ? id : null
}

export function ResourceDetailPage() {
  const params = useParams()
  const location = useLocation()
  const id = parseId(params.id)

  // Se o usuário veio do catálogo, "Voltar" restaura a busca e os filtros.
  const state: unknown = location.state
  const catalogSearch =
    typeof state === 'object' && state !== null && 'catalogSearch' in state
      ? String(state.catalogSearch)
      : ''

  const { state: request, retry } = useApiRequest(loadResource, id)
  const titleRef = useRef<HTMLHeadingElement>(null)

  const notFound = request.status === 'error' && request.error.status === 404
  const heading =
    request.status === 'success'
      ? request.data.title
      : notFound
        ? 'Recurso não encontrado'
        : request.status === 'error'
          ? 'Não foi possível carregar o recurso'
          : 'Carregando recurso…'

  // Navegou até aqui (não abriu o endereço diretamente)? Calculado uma vez.
  const [navigatedHere] = useState(() => location.key !== 'default')

  useEffect(() => {
    document.title = `${heading} | ${SITE_TITLE}`
    // Quando o conteúdo termina de carregar, o foco vai para o título da
    // página: leitores de tela começam a leitura pelo recurso aberto.
    if (navigatedHere && request.status !== 'loading') titleRef.current?.focus()
  }, [heading, request.status, navigatedHere])

  function handleRetry() {
    retry()
    // O botão "Tentar novamente" some durante a nova tentativa: foco no título.
    titleRef.current?.focus()
  }

  return (
    <article className="detail">
      <p>
        <Link
          to={{ pathname: '/', search: catalogSearch }}
          // Ao voltar, o catálogo devolve o foco ao card deste recurso.
          state={id === null ? undefined : { focusResourceId: id }}
          className="back-link"
        >
          <span aria-hidden="true">← </span>Voltar ao catálogo
        </Link>
      </p>

      <h1 ref={titleRef} tabIndex={-1}>
        {heading}
      </h1>

      {notFound && (
        <StatusMessage variant="empty" title="Não encontramos este recurso.">
          <p>
            O endereço pode estar incorreto ou o recurso pode ter sido removido.{' '}
            <Link to="/">Ver todos os recursos</Link>.
          </p>
        </StatusMessage>
      )}

      {request.status === 'error' && !notFound && (
        <StatusMessage variant="error" title="Não foi possível carregar o recurso." onRetry={handleRetry}>
          <p>{request.error.message}</p>
        </StatusMessage>
      )}

      {request.status === 'success' && (
        <>
          <p className="detail__badges">
            <Badge kind="theme" value={request.data.theme} />
            <Badge kind="format" value={request.data.format} />
          </p>
          <p className="detail__description">{request.data.description}</p>

          <h2>Informações do recurso</h2>
          <dl className="detail__info">
            <div>
              <dt>Tema</dt>
              <dd>{THEME_LABELS[request.data.theme]}</dd>
            </div>
            <div>
              <dt>Formato</dt>
              <dd>{FORMAT_LABELS[request.data.format]}</dd>
            </div>
            <div>
              <dt>Faixa etária recomendada</dt>
              <dd>{formatAgeRange(request.data.age_range.min, request.data.age_range.max)}</dd>
            </div>
            <div>
              <dt>Licença</dt>
              <dd>{request.data.license}</dd>
            </div>
          </dl>

          {/* O aviso vem ANTES do botão: a pessoa sabe que o link é ilustrativo
              antes de clicar, e não depois de sair do catálogo. */}
          <p className="notice">
            Este é um recurso fictício de demonstração. O link abaixo leva a{' '}
            <span className="nowrap">example.org</span>, um domínio reservado para exemplos, e
            não a um conteúdo publicado.
          </p>
          <p className="detail__access">
            <a className="button button--primary" href={request.data.link}>
              Acessar o recurso (link ilustrativo)
              {/* Na lista de links do leitor de tela, o nome fica claro mesmo
                  fora de contexto; o texto visível continua no início do nome. */}
              <span className="visually-hidden">: {request.data.title}</span>
            </a>
          </p>
        </>
      )}
    </article>
  )
}
