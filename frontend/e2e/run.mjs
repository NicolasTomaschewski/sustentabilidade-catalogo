// Validação da interface em um navegador real (Chrome headless).
//
// Pré-requisitos: API em http://127.0.0.1:8000 com os dados de demonstração e
// frontend em execução (npm run dev). Uso: npm run test:e2e
//
// Variáveis opcionais:
//   E2E_BASE_URL    endereço do frontend (padrão: http://localhost:5173)
//   CHROME_PATH     executável do Chrome/Chromium (padrão: google-chrome)
//   E2E_SCREENSHOTS pasta onde salvar capturas de tela (padrão: não salva)
import { connect, launchChrome } from './cdp.mjs'

const BASE = process.env.E2E_BASE_URL ?? 'http://localhost:5173'
const SHOTS = process.env.E2E_SCREENSHOTS
const results = []
const jsErrors = []

function check(name, ok, detail = '') {
  results.push(ok)
  console.log(`${ok ? 'PASSOU' : 'FALHOU'}  ${name}${!ok && detail ? `  — obtido: ${detail}` : ''}`)
}
const section = (title) => console.log(`\n## ${title}`)

const chrome = await launchChrome()
const b = await connect(chrome.page.webSocketDebuggerUrl)
await b.send('Page.enable')
await b.send('Runtime.enable')
b.on((msg) => {
  if (msg.method === 'Runtime.exceptionThrown') {
    jsErrors.push(msg.params.exceptionDetails.exception?.description ?? 'exceção')
  }
  if (msg.method === 'Runtime.consoleAPICalled' && msg.params.type === 'error') {
    jsErrors.push(msg.params.args.map((a) => a.value ?? a.description).join(' '))
  }
})
await b.viewport(1280, 900)

// --- Utilitários de página -----------------------------------------------------

const statusText = () => b.eval(`document.querySelector('[role=status]')?.textContent ?? null`)
const cardTitles = () =>
  b.eval(`[...document.querySelectorAll('.card__title a')].map((a) => a.textContent)`)
const path = () => b.eval(`location.pathname + location.search`)
const h1 = () => b.eval(`document.querySelector('h1')?.textContent ?? null`)

/** Espera o React renderizar e a região de status sair de "Carregando". */
async function waitLoaded(timeout = 5000) {
  await b.eval(`new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))`)
  await b.waitFor(
    `(() => { const el = document.querySelector('[role=status]'); return el !== null && !el.textContent.startsWith('Carregando') })()`,
    timeout,
  )
}
/** Espera a página de detalhe (não a anterior) terminar de carregar. */
async function waitDetailLoaded() {
  await b.eval(`new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))`)
  await b.waitFor(`(() => { const h = document.querySelector('.detail h1'); return h !== null && !h.textContent.startsWith('Carregando') })()`)
}
const setSelect = (label, value) =>
  b.eval(`(() => {
    const select = [...document.querySelectorAll('select')].find((s) => s.labels[0].textContent === ${JSON.stringify(label)})
    select.value = ${JSON.stringify(value)}
    select.dispatchEvent(new Event('change', { bubbles: true }))
  })()`)
const focusControl = (text) =>
  b.eval(`[...document.querySelectorAll('button, a')].find((e) => e.textContent.trim().includes(${JSON.stringify(text)})).focus()`)
const focusSearchInput = () => b.eval(`document.querySelector('input[type=search]').focus()`)
const clearSearchInput = () =>
  b.eval(`(() => {
    const input = document.querySelector('input[type=search]')
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(input, '')
    input.dispatchEvent(new Event('input', { bubbles: true }))
  })()`)
const selectValues = () => b.eval(`[...document.querySelectorAll('select')].map((s) => s.value).join(',')`)
const shot = async (name) => SHOTS && b.screenshot(`${SHOTS}/${name}.png`)

/** Intercepta as chamadas à API: `handler` recebe o id de cada requisição retida
 *  e decide o que fazer com ela (responder, falhar ou segurar). */
let apiHandler = null
b.on((msg) => {
  if (msg.method === 'Fetch.requestPaused' && apiHandler) apiHandler(msg.params.requestId)
})
async function interceptApi(handler) {
  apiHandler = handler
  await b.send('Fetch.enable', { patterns: [{ urlPattern: '*/api/*' }] })
}
async function stopIntercepting() {
  apiHandler = null
  await b.send('Fetch.disable')
}

// --- Roteiro -----------------------------------------------------------------------

try {
  section('Página principal e listagem')
  await b.goto(`${BASE}/`)
  // Na primeira visita o Vite pode pré-empacotar dependências e recarregar a página.
  await waitLoaded(20000)
  await b.eval(`new Promise((r) => setTimeout(r, 1000))`)
  await waitLoaded()
  check('h1 do catálogo', (await h1()) === 'Recursos educacionais sobre sustentabilidade', await h1())
  check('Título da aba', (await b.eval('document.title')) === 'Catálogo de Recursos sobre Sustentabilidade')
  check('Resumo na região de status', (await statusText()) === '12 recursos encontrados. Página 1 de 2.', await statusText())
  check('6 cards na página 1', (await cardTitles()).length === 6)
  check('Ordem alfabética', (await cardTitles())[0] === 'Caminho da água: do rio à torneira')
  check(
    'Selo de tema com texto (e prefixo para leitores de tela)',
    (await b.eval(`document.querySelector('.card .badge--theme').textContent`)) === 'Tema: Água',
  )
  const { nodes } = await b.send('Accessibility.getFullAXTree')
  const regions = nodes.filter((n) => !n.ignored && n.role?.value === 'region').map((n) => n.name?.value)
  check('Uma única região nomeada ("Resultados"), sem regiões supérfluas', JSON.stringify(regions) === JSON.stringify(['Resultados']), JSON.stringify(regions))
  check('Lista de cards com role="list" explícito (preserva a lista no Safari)', (await b.eval(`document.querySelector('.resource-list').getAttribute('role')`)) === 'list')
  check('Faixa etária no card', (await b.eval(`document.querySelector('.card__meta').textContent`)) === 'Faixa etária: 10 a 14 anos')
  await shot('01-inicio-desktop')

  section('Paginação')
  await focusControl('Próxima página')
  await b.enter()
  await b.waitFor(`location.search === '?pagina=2'`)
  await waitLoaded()
  check('URL ?pagina=2', (await path()) === '/?pagina=2')
  check('Resumo da página 2', (await statusText()) === '12 recursos encontrados. Página 2 de 2.', await statusText())
  check('6 cards na página 2', (await cardTitles()).length === 6)
  check('Foco no título "Resultados"', (await b.focused()) === 'h2: Resultados', await b.focused())
  check('Sem "Próxima página" na última página', !(await b.eval(`[...document.querySelectorAll('a')].some((a) => a.textContent.includes('Próxima'))`)))
  await focusControl('Página anterior')
  await b.enter()
  await b.waitFor(`location.search === ''`)
  await waitLoaded()
  check('Volta à página 1', (await statusText()) === '12 recursos encontrados. Página 1 de 2.')

  section('Filtros')
  await setSelect('Tema', 'agua')
  check('Mudar o select não aplica o filtro sozinho', (await path()) === '/')
  await focusControl('Buscar')
  await b.enter()
  await b.waitFor(`location.search === '?tema=agua'`)
  await waitLoaded()
  check('Filtro por tema: 3 resultados', (await statusText()) === '3 recursos encontrados. Página 1 de 1.', await statusText())
  check('Filtro por tema: todos de Água', await b.eval(`[...document.querySelectorAll('.card .badge--theme')].every((e) => e.textContent === 'Tema: Água')`))
  check('Foco permanece em "Buscar" após enviar', (await b.focused()) === 'button: Buscar', await b.focused())
  check('Sem paginação quando há 1 página', !(await b.eval(`Boolean(document.querySelector('nav.pagination'))`)))
  const apiCalls = () => b.eval(`performance.getEntriesByType('resource').filter((e) => e.name.includes('/api/')).length`)
  const callsBefore = await apiCalls()
  await focusControl('Buscar')
  await b.enter()
  await b.waitFor(`performance.getEntriesByType('resource').filter((e) => e.name.includes('/api/')).length > ${callsBefore}`)
  await waitLoaded()
  check('"Buscar" sem mudar os critérios consulta de novo (e reanuncia)', (await apiCalls()) > callsBefore)
  check('... mantendo o resultado e o foco', (await statusText()) === '3 recursos encontrados. Página 1 de 1.' && (await b.focused()) === 'button: Buscar', `${await statusText()} / ${await b.focused()}`)

  await setSelect('Formato', 'video')
  await focusControl('Buscar')
  await b.enter()
  await b.waitFor(`location.search === '?tema=agua&formato=video'`)
  await waitLoaded()
  check('Filtros combinados: 1 resultado', (await statusText()) === '1 recurso encontrado. Página 1 de 1.', await statusText())
  check('Filtros combinados: recurso certo', JSON.stringify(await cardTitles()) === JSON.stringify(['Caminho da água: do rio à torneira']))

  await setSelect('Tema', '')
  await setSelect('Formato', 'jogo')
  await focusControl('Buscar')
  await b.enter()
  await b.waitFor(`location.search === '?formato=jogo'`)
  await waitLoaded()
  check('Filtro por formato: 3 jogos', (await statusText()) === '3 recursos encontrados. Página 1 de 1.', await statusText())

  section('Nenhum resultado e limpar filtros')
  await b.goto(`${BASE}/?tema=mudancas_climaticas&formato=jogo`)
  await waitLoaded()
  check('Status "Nenhum recurso encontrado."', (await statusText()) === 'Nenhum recurso encontrado.')
  check('Orientação para o usuário', await b.eval(`document.querySelector('.status-message--empty').textContent.includes('remova algum dos filtros')`))
  await shot('02-sem-resultados')
  await focusControl('Limpar filtros')
  await b.enter()
  await b.waitFor(`location.search === ''`)
  await waitLoaded()
  check('Limpar filtros: listagem completa', (await statusText()) === '12 recursos encontrados. Página 1 de 2.')
  check('Limpar filtros: campos voltam a "Todos"', (await selectValues()) === ',')
  check('Limpar filtros: foco vai para "Palavra-chave"', (await b.focused()) === 'input: Palavra-chave', await b.focused())

  section('Busca por palavra-chave')
  await focusSearchInput()
  await b.type('solar energia')
  await b.enter()
  await b.waitFor(`location.search.startsWith('?busca=')`)
  await waitLoaded()
  check('Enter no campo envia a busca', (await path()) === '/?busca=solar+energia', await path())
  check('Resultado certo', JSON.stringify(await cardTitles()) === JSON.stringify(['Energia solar explicada para iniciantes']))
  check('Campo mantém o termo', (await b.eval(`document.querySelector('input[type=search]').value`)) === 'solar energia')
  check('Foco permanece no campo após buscar', (await b.focused()) === 'input: Palavra-chave', await b.focused())

  await focusSearchInput()
  await clearSearchInput()
  await b.type('água')
  await setSelect('Formato', 'jogo')
  await focusControl('Buscar')
  await b.enter()
  await b.waitFor(`location.search.includes('formato=jogo')`)
  await waitLoaded()
  check('Busca + filtro', JSON.stringify(await cardTitles()) === JSON.stringify(['Detetives do desperdício de água']), JSON.stringify(await cardTitles()))

  section('Validação do termo de busca')
  await b.goto(`${BASE}/`)
  await waitLoaded()
  check(
    'Região live para erros do formulário já existe (vazia) antes do erro',
    await b.eval(`(() => { const r = document.querySelector('.search-form [aria-live]'); return r !== null && r.textContent.trim() === '' })()`),
  )
  await focusSearchInput()
  await b.type(' a ')
  await b.enter()
  await b.waitFor(`document.querySelector('.field-error')`)
  check('Mensagem de erro junto ao campo', (await b.eval(`document.querySelector('.field-error').textContent`)).includes('pelo menos 2 caracteres'))
  check('aria-invalid="true"', (await b.eval(`document.querySelector('input[type=search]').getAttribute('aria-invalid')`)) === 'true')
  check(
    'Erro associado por aria-describedby',
    await b.eval(`document.querySelector('input[type=search]').getAttribute('aria-describedby').split(' ').includes(document.querySelector('.field-error').id)`),
  )
  check('Foco no campo com erro', (await b.focused()) === 'input: Palavra-chave', await b.focused())
  check(
    'Erro dentro da região live (anunciado mesmo com o foco já no campo)',
    await b.eval(`Boolean(document.querySelector('.field-error')?.closest('[aria-live]'))`),
  )
  check('Nenhuma chamada feita (URL inalterada)', (await path()) === '/')
  await shot('03-erro-validacao')

  section('Detalhe do recurso')
  await b.goto(`${BASE}/?tema=energia`)
  await waitLoaded()
  const origin = (await cardTitles())[1]
  await b.eval(`document.querySelectorAll('.card__title a')[1].focus()`)
  await b.enter()
  await b.waitFor(`location.pathname.startsWith('/recursos/')`)
  await waitDetailLoaded()
  check('h1 com o título do recurso', (await h1()) === origin, await h1())
  check('Foco no h1 ao abrir', (await b.focused()) === `h1: ${origin}`, await b.focused())
  check('Título da aba', (await b.eval('document.title')).startsWith(origin))
  check(
    'Dados do recurso',
    JSON.stringify(await b.eval(`[...document.querySelectorAll('dt')].map((e) => e.textContent)`)) ===
      JSON.stringify(['Tema', 'Formato', 'Faixa etária recomendada', 'Licença']),
  )
  check(
    'Botão do recurso avisa que o link é ilustrativo e inclui o título no nome acessível',
    (await b.eval(`document.querySelector('.detail__access a').textContent`)) === `Acessar o recurso (link ilustrativo): ${origin}`,
    await b.eval(`document.querySelector('.detail__access a').textContent`),
  )
  check(
    'Aviso de recurso fictício aparece ANTES do botão (a pessoa sabe antes de clicar)',
    await b.eval(`Boolean(document.querySelector('.notice').compareDocumentPosition(document.querySelector('.detail__access a')) & Node.DOCUMENT_POSITION_FOLLOWING)`),
  )
  check('Link do recurso (example.org)', (await b.eval(`document.querySelector('.detail__access a').href`)).startsWith('https://example.org/'))
  check('"Voltar ao catálogo" com alvo de pelo menos 24px de altura (2.5.8)', (await b.eval(`document.querySelector('.back-link').getBoundingClientRect().height`)) >= 24)
  check('Aviso de recurso fictício', await b.eval(`document.querySelector('.notice').textContent.includes('fictício')`))
  await shot('04-detalhe-desktop')
  await focusControl('Voltar ao catálogo')
  await b.enter()
  await b.waitFor(`location.pathname === '/'`)
  await waitLoaded()
  check('"Voltar" restaura o filtro', (await path()) === '/?tema=energia', await path())
  check('"Voltar" restaura o select', (await selectValues()) === 'energia,')
  check('"Voltar" devolve o foco ao card de origem', (await b.focused()) === `a: ${origin}`, await b.focused())

  section('Histórico do navegador')
  await b.goto(`${BASE}/?tema=agua`)
  await waitLoaded()
  await b.goto(`${BASE}/?formato=podcast`)
  await waitLoaded()
  await b.eval('history.back()')
  await b.waitFor(`location.search === '?tema=agua'`)
  await waitLoaded()
  check('Voltar do navegador sincroniza o formulário', (await selectValues()) === 'agua,', await selectValues())
  check('... e os resultados', (await statusText()) === '3 recursos encontrados. Página 1 de 1.', await statusText())

  section('Recurso, página e rota inexistentes')
  await b.goto(`${BASE}/recursos/999`)
  await waitDetailLoaded()
  check('Recurso 999: "Recurso não encontrado"', (await h1()) === 'Recurso não encontrado')
  check('Recurso 999: sem "Tentar novamente"', !(await b.eval(`[...document.querySelectorAll('button')].some((e) => e.textContent === 'Tentar novamente')`)))
  await b.goto(`${BASE}/recursos/abc`)
  await waitDetailLoaded()
  check('Id inválido: não encontrado', (await h1()) === 'Recurso não encontrado')
  await b.goto(`${BASE}/nao-existe`)
  check('Rota inexistente', (await h1()) === 'Página não encontrada')
  await b.goto(`${BASE}/?pagina=9`)
  await waitLoaded()
  check(
    'Página além do fim: mensagem e link',
    (await statusText()) === '12 recursos encontrados. A página 9 não existe.' &&
      (await b.eval(`[...document.querySelectorAll('a')].some((a) => a.textContent.includes('primeira página'))`)),
    await statusText(),
  )

  section('Estado de carregamento (resposta da API retida)')
  const held = []
  await interceptApi((requestId) => held.push(requestId))
  await b.goto(`${BASE}/`)
  await b.waitFor(`document.querySelector('[role=status]')`)
  check('Status "Carregando recursos…" durante a espera', (await statusText()) === 'Carregando recursos…', await statusText())
  check('Texto de carregamento aparece uma única vez', (await b.eval(`document.body.innerText.split('Carregando recursos').length - 1`)) === 1)
  check('Região de resultados com aria-busy="true"', (await b.eval(`document.querySelector('[aria-busy]')?.getAttribute('aria-busy')`)) === 'true')
  // Libera as requisições retidas e só então desliga a interceptação.
  // Em desenvolvimento, o React (StrictMode) dispara o efeito duas vezes e cancela a
  // primeira requisição; liberar uma requisição já cancelada gera erro, que é ignorado.
  for (const requestId of held) await b.send('Fetch.continueRequest', { requestId }).catch(() => {})
  await stopIntercepting()
  await waitLoaded()
  check('Depois da resposta, os resultados aparecem', (await statusText()) === '12 recursos encontrados. Página 1 de 2.', await statusText())

  section('Falhas da API (simuladas)')
  await interceptApi((requestId) =>
    b.send('Fetch.fulfillRequest', { requestId, responseCode: 503, body: '' }).catch(() => {}),
  )
  await b.goto(`${BASE}/`)
  await waitLoaded()
  check('503: status de erro', (await statusText()) === 'Não foi possível carregar os recursos.', await statusText())
  check('503: mensagem sem jargão técnico', (await b.eval(`document.querySelector('.status-message--error').textContent`)).includes('indisponível no momento'))
  await shot('05-erro-api')
  await interceptApi((requestId) =>
    b.send('Fetch.failRequest', { requestId, errorReason: 'ConnectionRefused' }).catch(() => {}),
  )
  await focusControl('Tentar novamente')
  await b.enter()
  await waitLoaded()
  check('Falha de conexão: mensagem própria', (await b.eval(`document.querySelector('.status-message--error').textContent`)).includes('Não foi possível conectar ao servidor'))
  check('Foco não se perde ao tentar de novo', (await b.focused()) !== 'body', await b.focused())
  await b.goto(`${BASE}/recursos/1`)
  await waitDetailLoaded()
  check('Detalhe com falha: título e "Tentar novamente"', (await h1()) === 'Não foi possível carregar o recurso' && (await b.eval(`Boolean(document.querySelector('.status-message--error button'))`)))
  await b.goto(`${BASE}/`)
  await waitLoaded()
  await stopIntercepting()
  await focusControl('Tentar novamente')
  await b.enter()
  await waitLoaded()
  check('"Tentar novamente" recupera sem recarregar a página', (await statusText()) === '12 recursos encontrados. Página 1 de 2.', await statusText())

  section('Teclado e foco')
  await b.goto(`${BASE}/`)
  await waitLoaded()
  const order = []
  for (let i = 0; i < 7; i++) {
    await b.tab()
    order.push(await b.focused())
  }
  const expected = [
    'a: Pular para o conteúdo principal',
    'a: Catálogo de Recursos sobre Sustentabilidade',
    'input: Palavra-chave',
    'select: Tema',
    'select: Formato',
    'button: Buscar',
    'a: Caminho da água: do rio à torneira',
  ]
  check('Ordem de tabulação', JSON.stringify(order) === JSON.stringify(expected), order.join(' | '))
  // Percurso completo: o Tab precisa passar por TODOS os elementos focáveis, na
  // ordem do documento, e o Shift+Tab precisa voltar (sem armadilha de teclado).
  await b.goto(`${BASE}/`)
  await waitLoaded()
  const focusables = await b.eval(`[...document.querySelectorAll('a[href], button, input, select')].filter((e) => e.offsetParent !== null || e.classList.contains('skip-link')).length`)
  const visited = []
  for (let i = 0; i < focusables; i++) {
    await b.tab()
    visited.push(await b.eval(`[...document.querySelectorAll('a[href], button, input, select')].indexOf(document.activeElement)`))
  }
  const inOrder = visited.every((index, i) => index === i)
  check(`Tab percorre os ${focusables} elementos focáveis na ordem do documento`, inOrder, JSON.stringify(visited))
  const back = []
  for (let i = 0; i < focusables - 1; i++) {
    await b.tab(true)
    back.push(await b.eval(`[...document.querySelectorAll('a[href], button, input, select')].indexOf(document.activeElement)`))
  }
  check('Shift+Tab volta até o início (sem armadilha)', back.at(-1) === 0, JSON.stringify(back))
  await b.goto(`${BASE}/`)
  await waitLoaded()
  await b.tab()
  check('"Pular para o conteúdo" visível ao receber foco', await b.eval(`(() => { const r = document.querySelector('.skip-link').getBoundingClientRect(); return r.top >= 0 && r.height > 0 })()`))
  check(
    'Contorno de foco do "Pular" contrasta com o cabeçalho (branco)',
    (await b.eval(`getComputedStyle(document.activeElement).outlineColor`)) === 'rgb(255, 255, 255)',
    await b.eval(`getComputedStyle(document.activeElement).outlineColor`),
  )
  await b.enter()
  check('"Pular para o conteúdo" leva o foco ao <main>', (await b.eval(`document.activeElement.id`)) === 'conteudo')
  check(
    'Contorno de foco de 3px nos links',
    await b.eval(`(() => { document.querySelector('.card__title a').focus(); const s = getComputedStyle(document.activeElement); return s.outlineStyle === 'solid' && parseFloat(s.outlineWidth) >= 3 })()`),
  )

  section('Responsividade (sem rolagem horizontal)')
  for (const [width, label] of [[1280, '1280px'], [1024, '1024px'], [640, '640px (zoom 200% de 1280px)'], [375, '375px (celular)'], [320, '320px (reflow, WCAG 1.4.10)']]) {
    await b.viewport(width, 800)
    await b.goto(`${BASE}/`)
    await waitLoaded()
    const overflow = await b.eval(`document.documentElement.scrollWidth - document.documentElement.clientWidth`)
    check(`Listagem em ${label}`, overflow <= 0, `${overflow}px a mais`)
    // O texto da opção mais longa de cada select precisa caber no campo
    // (descontados o preenchimento e ~24px da seta), para não ser cortado.
    const cut = await b.eval(`[...document.querySelectorAll('select')].flatMap((sel) => {
      const style = getComputedStyle(sel)
      const context = document.createElement('canvas').getContext('2d')
      context.font = style.font
      const usable = sel.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight) - 24
      return [...sel.options].filter((o) => context.measureText(o.text).width > usable).map((o) => o.text)
    })`)
    check(`Opções dos filtros sem corte em ${label}`, cut.length === 0, cut.join(', '))
    await b.goto(`${BASE}/recursos/4`)
    await waitDetailLoaded()
    const overflowDetail = await b.eval(`document.documentElement.scrollWidth - document.documentElement.clientWidth`)
    check(`Detalhe em ${label}`, overflowDetail <= 0, `${overflowDetail}px a mais`)
    if (width === 375) await shot('06-detalhe-celular')
  }
  await b.viewport(1280, 900)
} catch (error) {
  check('Roteiro executado sem exceções', false, error.message)
} finally {
  // Erros de rede das falhas simuladas são esperados; erros de JavaScript, não.
  const unexpected = jsErrors.filter((e) => !/Failed to load resource|net::ERR_/.test(e))
  check('Nenhum erro de JavaScript no console', unexpected.length === 0, unexpected.join(' || ').slice(0, 300))
  const failed = results.filter((ok) => !ok).length
  console.log(`\nRESUMO: ${results.length - failed} passaram, ${failed} falharam (${results.length} verificações)`)
  await chrome.close(b)
  b.close()
  process.exitCode = failed > 0 ? 1 : 0
}
