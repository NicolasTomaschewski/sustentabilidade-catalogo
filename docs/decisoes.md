# Decisões do projeto

Registro das decisões aprovadas pelo autor, com o motivo de cada uma. Serve de
base para o PDF de entrega e para a explicação técnica na entrevista.

## Fonte dos requisitos

A fonte principal dos requisitos é o **enunciado da atividade enviado por
e-mail** pela coordenação. O texto original do enunciado **não está neste
repositório**; os requisitos foram trabalhados a partir de um resumo dele
(arquivo de instruções do projeto). Nenhum requisito adicional foi criado:
onde o resumo não definia um comportamento, a decisão tomada está registrada
abaixo como decisão de modelagem ou de projeto, e não como requisito.

## Arquitetura

| Decisão | Motivo |
|---|---|
| FastAPI + Pydantic | Documentação OpenAPI gerada a partir dos tipos; validação de parâmetros com resposta 422 sem código extra. |
| SQLAlchemy 2 + SQLite | Nenhum servidor de banco para instalar: o avaliador clona e executa. |
| `create_all`, sem Alembic | Uma única tabela, sem migrações. Limitação documentada no README. |
| React + TypeScript + Vite | Tipos no frontend espelhando os schemas da API; build rápido. |
| Proxy `/api` do Vite | Frontend usa URLs relativas; dispensa CORS em desenvolvimento. |
| `create_app(engine)` | A aplicação recebe o banco que deve usar: a real usa `DATABASE_URL`; os testes, um banco em memória. Não há engine global que um teste possa usar por engano. |
| `httpx==0.28.1` nos testes | Usado apenas pelo `TestClient`. É a versão mais recente dentro da faixa que o Starlette 1.10 declara suportar (`>=0.27,<0.29`). O Starlette recomenda migrar para o `httpx2` (por isso o aviso de depreciação nos testes); por decisão do autor, a migração não foi feita nesta etapa. |

## Modelo e dados

| Id | Decisão |
|---|---|
| B | **Dados exclusivamente fictícios**, com links em `example.org` (domínio reservado pela RFC 2606) e licença declarada como "recurso fictício de demonstração — sem licença de uso". Um teste garante essa regra. |
| C | **Faixa etária** em duas colunas, `age_min` e `age_max`, com `0 ≤ age_min ≤ age_max ≤ 99`; na API, exposta como `age_range: {min, max}`. O máximo de 99 é decisão de modelagem para impedir valores absurdos, não exigência do enunciado. |
| D | **Taxonomia**: 6 temas (`agua`, `energia`, `residuos`, `biodiversidade`, `mudancas_climaticas`, `consumo_consciente`) e 5 formatos (`video`, `jogo`, `texto`, `podcast`, `infografico`). Valores ASCII estáveis na API; rótulos em português na interface. |
| E | **Carga automática** na inicialização da API, somente com o banco vazio; reinicializações não duplicam registros. Comando manual `python -m app.seed` mantido para desenvolvimento. |
| — | **Limites de tamanho** (título 200, descrição 2000, licença 200, link 2048 caracteres) garantidos por `CHECK` no banco, porque o SQLite ignora o tamanho de `VARCHAR(n)`. Os limites são decisão de modelagem. |
| — | **Busca sem acentos**: coluna interna `search_text` com título e descrição normalizados, mantida por eventos do ORM. |

## API REST

| Id | Decisão |
|---|---|
| A | Busca em rota separada: `GET /api/v1/resources/search?q=termo`, aceitando também `theme`, `format`, `page` e `page_size`. |
| H | Busca com várias palavras: **todas** as palavras devem aparecer no título ou na descrição, em qualquer ordem e em qualquer um dos dois campos. |
| I | Termo de busca: espaços das extremidades removidos; deve ter de 2 a 100 caracteres; termo vazio ou fora do limite → HTTP 422. |
| J | Página além do fim → HTTP 200 com `items: []` e o total real. |
| K | `page ≥ 1`; `page_size` entre 1 e 50, padrão 10. |
| L | Erros 404 e 500 no formato `{"detail": "mensagem em português"}`, sem stack trace. Validação 422 pelo mecanismo padrão do FastAPI, com mensagens em português e indicação dos campos inválidos. |
| M | Parâmetros de consulta desconhecidos são ignorados (comportamento padrão do FastAPI) e isso é documentado. |
| N | Rótulos de tema e formato fixos no frontend, com teste garantindo consistência com os enums do backend. Sem rota adicional para rótulos. *(etapa do frontend)* |

Decisões de implementação tomadas na etapa da API:

| Decisão | Motivo |
|---|---|
| Camadas: `routers/` (HTTP), `schemas.py` (contrato público), `crud.py` (consultas), `models.py` (banco), `errors.py` (erros) | Cada arquivo tem uma responsabilidade; as rotas não montam SQL e as consultas não conhecem HTTP. |
| Ordenação pela coluna `search_text`, com `id` como desempate | `search_text` começa pelo título normalizado, então a ordem é alfabética sem diferenciar acentos e maiúsculas (a ordenação nativa do SQLite poria "Água" depois de "Zebra"). Ordem fixa é necessária para a paginação não repetir nem pular itens. |
| Palavra de busca = sequência de letras/números (`\w+`); pontuação separa palavras | "energia, solar" funciona como "energia solar"; termo sem nenhuma letra ou número ("!!") é inválido (422). |
| `%` e `_` escapados no `LIKE` | Sem escape, `_` e `%` funcionariam como curingas e trariam resultados indevidos. |
| 404 de rota inexistente e 405 também em português | Mantém o formato `{"detail": ...}` consistente em todos os erros, não apenas nos gerados pelas rotas. |
| Mensagens 422 traduzidas por tipo de erro; tipos sem tradução mantêm a mensagem original | Preserva a informação útil (`loc`, `type`) e evita perder detalhes em casos não previstos. |
| Página além do fim é respondida sem consultar o banco; id acima de 2⁶³−1 é tratado como inexistente | Corrige um erro encontrado na revisão: números enormes causavam `OverflowError` no SQLite e HTTP 500. A correção aplica as regras já aprovadas (J: página além do fim → 200 vazio; id inexistente → 404) em vez de criar limites novos. |
| Erros 500 registrados apenas pelo servidor (uvicorn) | O Starlette relança a exceção depois que o handler responde, e o uvicorn grava o stack trace. Um log próprio no handler duplicava o registro. |
| `operationId` = nome da função da rota (`list_resources`, `search_resources`, `get_resource`) | Identificadores curtos e estáveis na especificação OpenAPI, úteis para geradores de cliente. |

## Interface web

| Decisão | Motivo |
|---|---|
| Estado da busca e dos filtros na URL (`?busca=&tema=&formato=&pagina=`) | Uma única fonte de estado; Voltar/Avançar, recarregar e compartilhar funcionam. |
| Filtros aplicados ao enviar o formulário, não ao mudar o `<select>` | Com teclado, as setas trocam a opção uma a uma; aplicar a cada troca geraria várias requisições e anúncios. |
| `taxonomy.json` como fonte dos rótulos e dos tipos `Theme`/`Format` | O TypeScript deriva os tipos das chaves; um teste do backend compara as chaves com os enums (decisão N). |
| `services/api.ts` concentra a comunicação; `useApiRequest` concentra os estados | Sem chamadas `fetch` espalhadas; carregamento, erro e "Tentar novamente" iguais nas duas páginas. Requisições antigas são canceladas (`AbortController`). |
| `useApiRequest(loader, arg)` com função de carga fixa e argumento primitivo | Evita memorização manual (`useCallback`) e qualquer supressão de regras de lint dos hooks. |
| Região `role="status"` explícita, e não o elemento `<output>` | O anúncio de `<output>` como região "live" varia entre leitores de tela; a regra de lint que sugere `<output>` foi desativada só nessa linha, com a justificativa no código. |
| Foco: título "Resultados" ao paginar; título da página ao navegar para outra rota; não move o foco no primeiro carregamento | O link de paginação clicado pode desaparecer; numa troca de rota, o leitor de tela começa pelo conteúdo novo. |
| 6 itens por página | Preenche duas linhas da grade de três colunas e permite demonstrar a paginação com os 12 recursos. |
| Mensagem própria para 502/503/504 | Com a API fora do ar, o usuário vê "serviço indisponível", e não um código técnico. |
| Formulário de busca não é recriado a cada busca; sincroniza com a URL só em navegações externas | Recriá-lo destruía o botão com foco e o foco se perdia (encontrado na revisão de acessibilidade). |
| Foco: campo de busca após "Limpar filtros"; título "Resultados" após "Tentar novamente"; card de origem ao voltar do detalhe | O controle usado deixa de existir nesses casos; o foco nunca deve cair no `body`. |
| Colunas de tema e formato com largura em `rem` no layout de uma linha | Evita cortar o texto das opções mais longas entre 1024 e ~1150px. |
| Validação em navegador real com Chrome DevTools Protocol, sem dependências (`frontend/e2e/`), em vez de Vitest | Testa a aplicação real (API + interface) de ponta a ponta, inclusive foco e teclado, sem bibliotecas novas; as falhas da API são simuladas pelo próprio navegador. |
| axe-core executado de uma cópia temporária, fora do projeto | Ferramenta de verificação, não de execução: não precisa ser dependência. |
| Erro de validação dentro de uma região `aria-live` sempre presente | Mudar só a descrição de um campo já focado não é anunciado; a região garante o anúncio (com risco aceito de anúncio duplo quando o foco vem do botão). |
| "Buscar" com os mesmos critérios consulta de novo | Sem isso a ação não tinha nenhum retorno, nem visual nem falado. |
| Aviso de dado fictício antes do botão do recurso, que diz "(link ilustrativo)" | Ao explorar a interface, o autor só descobria que o link era fictício depois de sair do catálogo para o example.org. |
| `role="list"` explícito na lista de cards | O Safari remove a semântica de `<ul>` com `list-style: none`; a regra de lint de papel redundante foi desativada só nessa linha. |

## Fora do escopo

Autenticação, cadastro/edição de recursos pela API, cache, filas, Docker e
infraestrutura em nuvem, por não serem pedidos na atividade.
