import type { Resource } from '../types'
import { ResourceCard } from './ResourceCard'

interface ResourceListProps {
  resources: Resource[]
  catalogSearch: string
}

/** Lista de cards. Usa <ul> para que leitores de tela informem a quantidade de itens. */
export function ResourceList({ resources, catalogSearch }: ResourceListProps) {
  return (
    <ul className="resource-list">
      {resources.map((resource) => (
        <li key={resource.id}>
          <ResourceCard resource={resource} catalogSearch={catalogSearch} />
        </li>
      ))}
    </ul>
  )
}
