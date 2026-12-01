import { Link } from 'react-router'

export function SiteHeader() {
  return (
    <header className="site-header">
      <div className="container site-header__inner">
        <Link to="/" className="site-header__brand">
          Catálogo de Recursos sobre Sustentabilidade
        </Link>
      </div>
    </header>
  )
}
