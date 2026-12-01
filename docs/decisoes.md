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

## Fora do escopo

Autenticação, cadastro/edição de recursos pela API, cache, filas, Docker e
infraestrutura em nuvem, por não serem pedidos na atividade.
