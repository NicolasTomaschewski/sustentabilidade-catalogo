import { useEffect } from 'react'
import { Link } from 'react-router'

export function NotFoundPage() {
  useEffect(() => {
    document.title = 'Página não encontrada | Catálogo de Recursos sobre Sustentabilidade'
  }, [])

  return (
    <section className="detail">
      <h1>Página não encontrada</h1>
      <p>
        O endereço acessado não existe. <Link to="/">Ir para o catálogo de recursos</Link>.
      </p>
    </section>
  )
}
