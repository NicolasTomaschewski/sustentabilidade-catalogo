# Acessibilidade — revisão WCAG 2.2 nível AA

Este documento registra **o que foi verificado, como, com qual resultado e o que
ainda está pendente**. Ferramentas automáticas não comprovam conformidade com a
WCAG, e a avaliação manual (seção 4) foi só parcial: houve teste com o leitor de
tela Orca no Linux, mas não com NVDA/JAWS, em dispositivos móveis, no modo de
alto contraste nem com pessoas com deficiência. Por isso, **este projeto não
declara conformidade WCAG 2.2 AA**.

Datas: revisão automatizada e auditoria de código em 01/12/2026; teste com leitor
de tela (Orca), feito pelo autor, em 06/12/2026.

## 1. Decisões de acessibilidade na implementação

| Tema | Decisão | Onde |
|---|---|---|
| Estrutura | `header`, `main`, `footer`, região de busca (`<search>`), `nav` da paginação; títulos `h1` → `h2` → `h3`; cards em lista (`<ul>`) | `App.tsx`, `pages/`, `components/` |
| Teclado | Somente elementos nativos (`a`, `button`, `input`, `select`); link "Pular para o conteúdo principal" como primeiro item | `App.tsx`, `global.css` |
| Foco visível | Contorno de 3px (`#0b5394`, ≥ 7,2:1 sobre os fundos claros; branco sobre o cabeçalho verde), nunca removido | `global.css` |
| Gestão de foco | Mantido no controle usado (buscar); levado ao campo de busca ao limpar filtros; ao título "Resultados" ao trocar de página ou tentar novamente; ao título da página ao abrir um recurso; ao card de origem ao voltar do detalhe. Não é movido no primeiro carregamento. | `SearchForm.tsx`, `CatalogPage.tsx`, `ResourceDetailPage.tsx` |
| Rótulos | Rótulo visível associado a cada campo (`<label for>`); dica associada por `aria-describedby`; placeholder não usado | `SearchForm.tsx` |
| Erros de formulário | Mensagem junto ao campo, associada por `aria-describedby`, com `aria-invalid` e foco levado ao campo; exibida dentro de uma região `aria-live` sempre presente, para ser anunciada mesmo com o foco já no campo; ícone decorativo oculto (`aria-hidden`) | `SearchForm.tsx` |
| Anúncios dinâmicos | Uma única região `role="status"`, sempre presente, com o resumo ("3 recursos encontrados. Página 1 de 1."); o texto só muda quando o resultado muda; o foco não é movido. "Buscar" com os mesmos critérios consulta de novo, para que haja retorno | `CatalogPage.tsx` |
| Cor | Tema identificado pelo nome no selo, nunca só pela cor; selos prefixados "Tema:"/"Formato:" para leitores de tela | `Badge.tsx` |
| Texto e zoom | Tamanhos em `rem`, layout fluido, alvos de toque de 44px; `prefers-reduced-motion` respeitado | `global.css` |
| Idioma e título | `lang="pt-BR"`; `document.title` específico por página | `index.html`, páginas |

## 2. Verificações automatizadas realizadas

### 2.1 Roteiro em navegador real (`npm run test:e2e`)

Chrome 158 headless controlado pelo Chrome DevTools Protocol, sem dependências
(`frontend/e2e/`). Resultado na última execução: **94 de 94 verificações
aprovadas**, incluindo, além das funcionalidades:

- percurso completo por Tab de todos os elementos focáveis, na ordem do
  documento, e retorno por Shift+Tab (sem armadilha de teclado);
- ordem de tabulação do início da página até o primeiro card;
- "Pular para o conteúdo" visível ao receber foco e levando o foco ao `main`;
- foco após buscar, limpar filtros, paginar, tentar novamente, abrir e voltar do detalhe;
- `aria-invalid` e `aria-describedby` no erro de validação;
- textos da região `role="status"` em cada estado (carregando, resultados, vazio, erro);
- `aria-busy` durante o carregamento e texto de carregamento sem repetição;
- ausência de rolagem horizontal em 1280, 1024, 640 (equivale a zoom de 200%), 375 e 320px (reflow, 1.4.10);
- opções dos filtros sem corte de texto em todas essas larguras.

### 2.2 axe-core 4.14.1

Regras das tags `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22aa` e
`best-practice`, executadas no Chrome em 12 estados: catálogo (desktop e
celular), filtrado, página 2, nenhum resultado, página inexistente, erro de
validação, erro da API (503 simulado), detalhe (desktop e celular), recurso
inexistente e rota inexistente.

**Resultado: 0 violações em todos os estados.** O axe marcou para revisão
manual o contraste das setas decorativas "←" e "→" (motivo: "conteúdo só com
caracteres não textuais"). Medido manualmente: `#14532d` sobre branco = 9,11:1
e `#166534` sobre `#f5f7f6` = 6,63:1 — ambos acima de 4,5:1; as setas também
estão ocultas para leitores de tela (`aria-hidden`).

O axe-core foi executado a partir de uma cópia temporária e **não é dependência
do projeto**.

### 2.3 Contraste (cálculo pela fórmula da WCAG)

| Par de cores | Contraste | Mínimo |
|---|---|---|
| Texto `#1f2933` sobre branco / sobre `#f5f7f6` | 14,76:1 / 13,71:1 | 4,5:1 |
| Texto secundário `#4a5560` sobre branco / sobre `#f5f7f6` | 7,61:1 / 7,07:1 | 4,5:1 |
| Links `#166534` sobre branco / sobre `#f5f7f6` | 7,13:1 / 6,63:1 | 4,5:1 |
| Botão primário (branco sobre `#166534`) | 7,13:1 | 4,5:1 |
| Cabeçalho (branco sobre `#14532d`) | 9,11:1 | 4,5:1 |
| Erro `#b42318` sobre branco; `#8a1c1c` sobre `#fdecec` | 6,57:1; 8,12:1 | 4,5:1 |
| Aviso `#713f12` sobre `#fef6e4` | 8,06:1 | 4,5:1 |
| Selos de tema (6 pares texto/fundo) | 7,79:1 a 9,22:1 | 4,5:1 |
| Contorno de foco `#0b5394` sobre branco / sobre `#f5f7f6` | 7,84:1 / 7,28:1 | 3:1 |
| Borda dos campos `#6b7680` sobre branco | 4,64:1 | 3:1 |

A borda dos cards (`#d5dbd8`, 1,31:1) é decorativa: os cards não são controles
e não dependem da borda para serem identificados.

### 2.4 Apresentação do texto

| Verificação | Método | Resultado |
|---|---|---|
| Texto ampliado a 200% (1.4.4) | Tamanho de fonte padrão do navegador alterado de 16 para 32px (`Page.setFontSizes`), catálogo e detalhe | Sem rolagem horizontal; o formulário passa para o layout empilhado; nenhum texto cortado (capturas revisadas) |
| Espaçamento de texto (1.4.12) | CSS do critério injetado (altura de linha 1,5; letras 0,12em; palavras 0,16em; parágrafos 2em), em 1280 e 375px | Sem rolagem horizontal nem texto cortado |
| Reflow (1.4.10) | Largura de 320px | Sem rolagem horizontal (roteiro) |

### 2.5 Árvore de acessibilidade (o que os leitores de tela recebem)

Extraída do Chrome (`Accessibility.getFullAXTree`) no catálogo, no catálogo
com erro de validação, no detalhe e em recurso inexistente:

| Aspecto | Resultado |
|---|---|
| Regiões (landmarks) | Catálogo: banner, busca "Buscar e filtrar recursos", principal, região "Resultados", navegação "Paginação dos resultados", rodapé. Detalhe: banner, principal, rodapé |
| Títulos | Catálogo: h1 → h2 "Resultados" → h3 por card. Detalhe: h1 → h2 "Informações do recurso". Sem saltos de nível |
| Campos | Busca: caixa de pesquisa "Palavra-chave", com a dica como descrição; no erro, `invalid=true` e o erro incluído na descrição. Tema e Formato: caixas de combinação com nome |
| Botões e links | Nenhum sem nome; nomes descritivos ("Próxima página", títulos dos recursos, "Acessar o recurso (link ilustrativo): {título}") |
| Regiões live | `status` (polite, atômica) para resultados; região polite do formulário para erros |
| Tamanho dos alvos (2.5.8) | Todos com 24px ou mais, exceto "Ver todos os recursos" (22px), que está dentro de uma frase — caso isento pelo critério |

## 3. Problemas encontrados e corrigidos nesta revisão

| Problema | Critério | Correção |
|---|---|---|
| Foco perdido (ia para o `body`) depois de "Buscar": o formulário era recriado a cada busca | 2.4.3 | O formulário não é mais recriado; os campos se sincronizam com a URL apenas em navegações externas |
| Foco perdido depois de "Limpar filtros" (o botão deixa de existir) | 2.4.3 | Foco levado ao campo "Palavra-chave" |
| Foco perdido ao clicar em "Tentar novamente" (o botão some durante a nova tentativa) | 2.4.3 | Foco levado ao título "Resultados" (catálogo) ou ao título da página (detalhe) |
| Ao voltar do detalhe, foco ia para o topo da página | Usabilidade com teclado | Foco devolvido ao card de origem |
| Opções "Consumo consciente" e "Mudanças climáticas" cortadas nos selects entre 1024 e ~1150px | 1.4.4 / perda de conteúdo | Colunas de tema e formato com largura em `rem`; verificação incluída no roteiro |
| Contorno de foco do "Pular para o conteúdo" com 1,16:1 sobre o cabeçalho verde | 1.4.11 | Contorno branco (9,11:1) |
| Texto "Carregando…" repetido na tela | Clareza | Indicado uma única vez |

**Auditoria de código e da árvore de acessibilidade (segunda rodada):**

| Problema | Arquivo / componente | Critério | Correção |
|---|---|---|---|
| Erro de validação não anunciado quando o foco já está no campo: só a descrição do campo mudava, e mudar a descrição de um elemento já focado não gera anúncio | `SearchForm.tsx` | 4.1.3, 3.3.1 | Erro exibido dentro de uma região `aria-live` sempre presente |
| "Buscar" com os mesmos critérios não fazia nada (sem consulta, sem anúncio, sem retorno) | `CatalogPage.tsx` | 4.1.3 / previsibilidade | Consulta de novo; o resultado é reanunciado e o foco permanece em "Buscar" |
| A introdução virava uma "região" (landmark) a mais por ter `aria-labelledby` | `CatalogPage.tsx` | 1.3.1 (boa prática) | Seção sem nome acessível |
| Lista de cards poderia perder a semântica de lista no Safari/VoiceOver (`list-style: none`) | `ResourceList.tsx` | 1.3.1 | `role="list"` explícito (regra de lint de papel redundante desativada só nessa linha, com justificativa) |
| "Voltar ao catálogo" com 22px de altura (aprovado apenas pela exceção de espaçamento) | `global.css` | 2.5.8 | Altura mínima de 24px |
| Link "Acessar o recurso" vago na lista de links do leitor de tela | `ResourceDetailPage.tsx` | 2.4.4 (melhoria; já atendido pelo contexto) | Nome acessível "Acessar o recurso (link ilustrativo): {título}" |
| O aviso de que o link é fictício vinha depois do botão: a pessoa só descobria ao sair do catálogo (encontrado em uso pelo autor) | `ResourceDetailPage.tsx` | 3.2 Previsibilidade / clareza | Aviso antes do botão e "(link ilustrativo)" no texto do botão |

## 3.1 Matriz dos 12 itens da atividade

| # | Item | Evidência | Situação |
|---|---|---|---|
| 1 | Navegação completa por teclado | Roteiro: Tab percorre todos os 13 elementos focáveis; Shift+Tab volta; todas as operações executadas com teclado (Enter em links e botões) | Verificado (automatizado) |
| 2 | Ordem lógica de tabulação | Roteiro: ordem igual à do documento e à visual (pular → logotipo → busca → tema → formato → Buscar → cards → paginação) | Verificado (automatizado) |
| 3 | Foco visível | Contorno de 3px verificado no roteiro; contraste do foco ≥ 7,2:1 (branco 9,1:1 sobre o cabeçalho) | Verificado (automatizado + cálculo) |
| 4 | Contraste | Cálculo de todos os pares (seção 2.3); axe sem violações de contraste | Verificado (automatizado + cálculo) |
| 5 | Rótulos associados | Árvore de acessibilidade: todos os campos com nome; axe sem violações | Verificado (automatizado) |
| 6 | Semântica HTML | Árvore: regiões e lista corretas; revisão de código | Verificado (automatizado + revisão) |
| 7 | Hierarquia de títulos | Árvore: h1 → h2 → h3, sem saltos | Verificado (automatizado) |
| 8 | Nomes acessíveis | Árvore: nenhum botão/link sem nome | Verificado (automatizado) |
| 9 | Compatibilidade com leitores de tela | Árvore de acessibilidade correta; teste com Orca 49.4 + Firefox 161: títulos, regiões, rótulos, cards e detalhe lidos como esperado | Verificado com Orca (seção 4.1); NVDA, JAWS e leitores móveis não testados |
| 10 | Anúncio dos resultados | Região `status` presente e atualizada (roteiro e árvore); anúncio "3 recursos encontrados. Página 1 de 1." ouvido no Orca, sem mover o foco | Verificado (roteiro + Orca, seção 4.1) |
| 11 | Responsivo e ampliação | Reflow em 320px, larguras 375–1280px, texto a 200%, espaçamento de texto, opções sem corte | Verificado (automatizado + capturas revisadas); zoom manual não testado |
| 12 | Mensagens de erro compreensíveis | Mensagens em português, com orientação (busca, filtros sem resultado, página/recurso inexistente, API indisponível, falha de conexão) | Verificado (roteiro + revisão) |

## 4. Pendências — avaliação manual

### 4.1 Leitor de tela (realizado pelo autor em 06/12/2026)

**Ambiente usado:** Firefox + Orca (instalado: Orca 49.4). Inicie a API e o
frontend, abra <http://localhost:5173> no Firefox e ative o Orca (comando
`orca` no terminal). Preencha a coluna "Observado" com o que foi efetivamente
ouvido; não preencha passos que não foram testados.

| # | Ação | Esperado | Observado |
|---|---|---|---|
| 1 | Carregar a página | Título "Catálogo de Recursos sobre Sustentabilidade"; idioma português | Conforme o esperado (relato do autor) |
| 2 | Navegar por títulos (tecla **H**) | "Recursos educacionais sobre sustentabilidade" (nível 1), "Resultados" (nível 2), títulos dos cards (nível 3) | Conforme o esperado (relato do autor). O Orca anuncia o nível junto ao texto ("título 1"…), como previsto |
| 3 | Navegar por regiões (tecla **M** no Orca) | Banner, busca "Buscar e filtrar recursos", principal, navegação "Paginação dos resultados", informações de conteúdo | Conforme o esperado (relato do autor) |
| 4 | **Tab** até o campo de busca | "Palavra-chave", campo de texto, e a dica "Procura no título e na descrição…" | Conforme o esperado (relato do autor) |
| 5 | Digitar "a" e **Enter** | O erro "Digite pelo menos 2 caracteres para buscar." é lido (região live). Registrar se é lido uma vez, duas vezes ou nenhuma | Erro lido ao menos uma vez; o autor não reparou se houve repetição |
| 5b | **Tab** até "Buscar" com "a" no campo e **Enter** | O foco volta ao campo; o erro é lido. Pode ser lido duas vezes (descrição do campo + região live) — registrar | Não realizado (não fazia parte do roteiro resumido usado no teste) |
| 6 | Escolher o tema "Água", **Tab** até "Buscar", **Enter** | Anúncio "3 recursos encontrados. Página 1 de 1." sem perder a posição (foco continua em "Buscar") | Conforme o esperado (relato do autor): resultado anunciado sem perder a posição |
| 7 | Navegar pelos cards (tecla **H** ou **Tab**) | Título do card como link; depois "Tema: Água", "Formato: Vídeo" e a faixa etária | Conforme o esperado (relato do autor) |
| 8 | **Enter** em um card | Abre o detalhe e lê o título do recurso | Conforme o esperado (relato do autor) |
| 9 | Ativar "Voltar ao catálogo" | Volta à lista com o filtro e lê o card de onde saiu | Conforme o esperado (relato do autor) |
| 10 | Limpar o filtro e ativar "Próxima página" | Lê "Resultados" e anuncia "12 recursos encontrados. Página 2 de 2." | Conforme o esperado (relato do autor) |
| 11 | Parar a API e recarregar | Anuncia "Não foi possível carregar os recursos."; botão "Tentar novamente" | Não realizado |
| 12 | Algum anúncio repetido ou ausente? | Registrar (por exemplo, se "Carregando recursos…" incomoda a cada busca) | Nenhum anúncio ausente ou repetido notado. Observações que não são do site: a voz do sintetizador do sistema é robótica e difícil de entender; o Orca lê cada tecla digitada (eco de teclado, configuração padrão do Orca) |

Versões usadas no teste: Orca 49.4 · Firefox 161.0 (Linux, sessão Wayland) · Data 06/12/2026

### 4.2 Outras verificações manuais

| Verificação | Situação |
|---|---|
| Modo de alto contraste do Windows (`forced-colors`) | **Não testado.** O Chrome no Linux não aplica a paleta forçada; a emulação só ativa a media query. Análise do CSS: os selos de tema usam borda transparente, que nesse modo é desenhada na cor do sistema; o contorno de foco é substituído pela cor de destaque do sistema. Requer teste em Windows. |
| Zoom real do navegador (Ctrl + +) a 200% e 400% | **Não testado manualmente.** Equivalente simulado pelas larguras de 640 e 320px no roteiro. |
| NVDA ou JAWS (Windows) | Não testado. |
| Dispositivos móveis reais (VoiceOver, TalkBack) | Não testado. |

## 5. Limitações conhecidas

- **Ordem visual × ordem no código nos cards:** os selos aparecem acima do
  título, mas vêm depois dele no HTML, para que o título seja a primeira
  informação lida. Os selos não são focáveis, então a ordem de foco não é
  afetada; o impacto para quem usa leitor de tela com baixa visão deve ser
  observado no teste manual.
- **Anúncio de carregamento:** a região de status passa por "Carregando
  recursos…" a cada busca; com respostas rápidas, o leitor de tela pode ler
  esse texto ou interrompê-lo. No teste com o Orca (passo 12), isso não foi
  notado como incômodo.
- **Possível anúncio duplo do erro de validação:** quando o erro surge a
  partir do botão "Buscar", o foco vai ao campo (que lê a descrição, com o
  erro) e a região live também anuncia o erro. Foi uma troca consciente: é
  preferível ouvir o erro duas vezes a não ouvi-lo. Não confirmado: o passo 5b
  não foi realizado.
- **Links dos recursos** apontam para `example.org` (dados fictícios).
