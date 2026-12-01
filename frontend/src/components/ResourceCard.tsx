import { Link } from 'react-router'
import { formatAgeRange } from '../labels'
import type { Resource } from '../types'
import { Badge } from './Badge'

interface ResourceCardProps {
  resource: Resource
  /** Query string atual do catálogo, para o "Voltar" do detalhe restaurar os filtros. */
  catalogSearch: string
}

export function ResourceCard({ resource, catalogSearch }: ResourceCardProps) {
  return (
    <article className="card">
      <h3 className="card__title">
        {/* O id permite devolver o foco a este link ao voltar do detalhe. */}
        <Link id={`recurso-${resource.id}`} to={`/recursos/${resource.id}`} state={{ catalogSearch }}>
          {resource.title}
        </Link>
      </h3>
      <p className="card__badges">
        <Badge kind="theme" value={resource.theme} />
        <Badge kind="format" value={resource.format} />
      </p>
      <p className="card__description">{resource.description}</p>
      <p className="card__meta">
        <span className="visually-hidden">Faixa etária: </span>
        {formatAgeRange(resource.age_range.min, resource.age_range.max)}
      </p>
    </article>
  )
}
