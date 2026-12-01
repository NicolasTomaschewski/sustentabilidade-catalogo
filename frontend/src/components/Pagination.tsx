import { Link, type To } from 'react-router'

interface PaginationProps {
  page: number
  totalPages: number
  /** Gera o endereço (query string) de uma página. */
  hrefForPage: (page: number) => To
}

/**
 * Navegação entre páginas com links reais (funcionam com teclado, nova aba e
 * histórico do navegador). Links indisponíveis não são exibidos.
 */
export function Pagination({ page, totalPages, hrefForPage }: PaginationProps) {
  // Sem paginação quando há uma página só ou quando a página pedida não existe.
  if (totalPages <= 1 || page > totalPages) return null
  return (
    <nav className="pagination" aria-label="Paginação dos resultados">
      {page > 1 ? (
        <Link className="button button--secondary" to={hrefForPage(page - 1)}>
          <span aria-hidden="true">← </span>Página anterior
        </Link>
      ) : (
        <span />
      )}
      <p className="pagination__current">
        Página {page} de {totalPages}
      </p>
      {page < totalPages ? (
        <Link className="button button--secondary" to={hrefForPage(page + 1)}>
          Próxima página<span aria-hidden="true"> →</span>
        </Link>
      ) : (
        <span />
      )}
    </nav>
  )
}
