import type { Resource } from '../types'
import { ResourceCard } from './ResourceCard'

interface ResourceListProps {
  resources: Resource[]
  catalogSearch: string
}

/**
 * Lista de cards. Usa <ul> para que leitores de tela informem a quantidade de
 * itens. O role="list" explícito é necessário porque o Safari (VoiceOver)
 * remove a semântica de lista de <ul> com "list-style: none".
 */
export function ResourceList({ resources, catalogSearch }: ResourceListProps) {
  return (
    // oxlint-disable-next-line jsx-a11y/no-redundant-roles
    <ul className="resource-list" role="list">
      {resources.map((resource) => (
        <li key={resource.id}>
          <ResourceCard resource={resource} catalogSearch={catalogSearch} />
        </li>
      ))}
    </ul>
  )
}
