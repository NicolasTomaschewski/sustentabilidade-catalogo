import { Route, Routes } from 'react-router'
import { SiteFooter } from './components/SiteFooter'
import { SiteHeader } from './components/SiteHeader'
import { CatalogPage } from './pages/CatalogPage'
import { NotFoundPage } from './pages/NotFoundPage'
import { ResourceDetailPage } from './pages/ResourceDetailPage'

function App() {
  return (
    <>
      {/* Primeiro elemento focável: permite pular direto para o conteúdo. */}
      <a className="skip-link" href="#conteudo">
        Pular para o conteúdo principal
      </a>
      <SiteHeader />
      <main id="conteudo" className="container" tabIndex={-1}>
        <Routes>
          <Route path="/" element={<CatalogPage />} />
          <Route path="/recursos/:id" element={<ResourceDetailPage />} />
          <Route path="*" element={<NotFoundPage />} />
        </Routes>
      </main>
      <SiteFooter />
    </>
  )
}

export default App
