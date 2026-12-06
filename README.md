# Catálogo de Recursos Educacionais sobre Sustentabilidade

Atividade prática da seleção para a bolsa PCI-DD de Desenvolvimento Web/API
(Ibict/COTEA — projeto *Plataforma Digital de Informação para a
Sustentabilidade para o público juvenil*).

O projeto é composto por uma **API REST** (FastAPI + SQLite) e uma
**interface web acessível** (React + TypeScript + Vite) que consome a API.

> **Estado atual:** API REST e interface web implementadas e verificadas.
> Acessibilidade: verificações automatizadas concluídas e teste com o leitor
> de tela Orca realizado; o que ficou sem testar está em
> [`docs/acessibilidade.md`](docs/acessibilidade.md).

## Tecnologias

| Camada | Tecnologias |
|---|---|
| Backend | Python, FastAPI, SQLAlchemy 2, SQLite, Pydantic |
| Testes e qualidade (backend) | pytest, Ruff |
| Frontend | React, TypeScript, Vite, React Router |
| Qualidade (frontend) | TypeScript (`strict`), oxlint com regras `jsx-a11y` |

## Estrutura de diretórios

```text
.
├── backend/
│   ├── app/                 # código da API
│   │   ├── main.py          # cria a aplicação FastAPI (create_app) e a inicialização
│   │   ├── routers/
│   │   │   └── resources.py # rotas /api/v1/resources (parâmetros e respostas HTTP)
│   │   ├── schemas.py       # schemas Pydantic: formato público das respostas e regras da busca
│   │   ├── crud.py          # consultas ao banco: filtros, busca, ordenação e paginação
│   │   ├── errors.py        # tratamento centralizado de erros (mensagens em português)
│   │   ├── config.py        # configuração via variáveis de ambiente
│   │   ├── database.py      # engine, sessões e criação das tabelas
│   │   ├── models.py        # modelo Resource, enums de tema/formato e limites
│   │   ├── text.py          # normalização de texto (busca sem acentos)
│   │   ├── seed.py          # carga idempotente dos dados de demonstração
│   │   └── seed_data.json   # 12 recursos fictícios de demonstração
│   ├── tests/               # testes automatizados (pytest)
│   ├── requirements.txt     # dependências de execução
│   ├── requirements-dev.txt # dependências de desenvolvimento (inclui as de execução)
│   └── pyproject.toml       # configuração do Ruff e do pytest
├── frontend/
│   ├── src/
│   │   ├── main.tsx, App.tsx  # roteamento e layout (cabeçalho, conteúdo, rodapé)
│   │   ├── pages/           # CatalogPage, ResourceDetailPage, NotFoundPage
│   │   ├── components/      # formulário, cards, lista, paginação, selos, mensagens
│   │   ├── services/api.ts  # toda a comunicação com a API
│   │   ├── hooks/useApiRequest.ts  # estados de carregamento, erro e sucesso
│   │   ├── taxonomy.json    # temas e formatos: valor da API → rótulo em português
│   │   ├── types.ts, labels.ts, catalogUrl.ts, searchRules.ts
│   │   └── styles/global.css
│   ├── e2e/                 # roteiro de validação em navegador real (npm run test:e2e)
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json    # versões exatas das dependências (usado por npm ci)
│   └── vite.config.ts       # proxy /api → API (desenvolvimento e preview)
├── docs/                    # decisões, acessibilidade e registro de uso de IA
└── .nvmrc                   # versão do Node.js usada no desenvolvimento
```

## Pré-requisitos

| Ferramenta | Versão testada | Observação |
|---|---|---|
| Python | **3.12** (3.12.3) | Outras versões não foram verificadas. |
| Node.js | **22** (22.23.5) | O Vite 8 exige Node 20.19+ ou 22.12+. |
| npm | 10.9 | Acompanha o Node.js. |
| Git | 2.43 | |

O projeto foi desenvolvido e testado em **Linux**. Os comandos para Windows
abaixo seguem a documentação oficial do Python e do npm, mas **não foram
testados** em uma máquina Windows.

Quem usa [nvm](https://github.com/nvm-sh/nvm) pode executar `nvm install` e
`nvm use` na raiz do repositório para usar a versão do Node indicada em
`.nvmrc`. Sem nvm, instale o Node.js 22 LTS a partir de <https://nodejs.org>.

Todos os comandos abaixo partem da **raiz do repositório**.

## Backend (API)

### Linux / macOS

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

### Windows (PowerShell)

```powershell
cd backend
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Se o PowerShell bloquear a ativação do ambiente virtual, libere scripts
apenas na sessão atual com
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned`.

Se `python3.12` (Linux) ou `py -3.12` (Windows) não existir, use o comando
do seu Python 3.12 (por exemplo, `python3` ou `python`), conferindo a versão
com `--version`.

### Endereços

- API: <http://127.0.0.1:8000>
- Documentação interativa (Swagger UI): <http://127.0.0.1:8000/docs>

> Algumas distribuições Linux bloqueiam `pip install` fora de um ambiente
> virtual (PEP 668). Por isso o uso do `.venv` é necessário.

### Configuração

Nenhum arquivo `.env` é necessário. A única variável de ambiente é opcional:

| Variável | Padrão | Descrição |
|---|---|---|
| `DATABASE_URL` | `sqlite:///<caminho de backend>/catalogo.db` | URL de conexão do SQLAlchemy |

### Banco de dados e dados de demonstração

O banco é um arquivo SQLite (`backend/catalogo.db`), **não versionado**.

- **Carga automática:** ao iniciar, a API cria as tabelas que faltarem e,
  **somente se o banco estiver vazio**, carrega os recursos de
  `app/seed_data.json`. Reiniciar a API não duplica nem altera registros.
- **Carga manual (opcional):** `python -m app.seed` (dentro de `backend/`,
  com o `.venv` ativado) sincroniza o banco com o arquivo: cada recurso é
  identificado pelo `id`; os ausentes são inseridos e os existentes são
  atualizados com os valores do arquivo. Executá-lo várias vezes nunca
  duplica dados. Útil depois de editar `seed_data.json`.
- **Recomeçar do zero:** pare a API, apague `backend/catalogo.db` e inicie
  a API novamente. Isso também é necessário se o esquema da tabela mudar,
  pois o projeto não usa ferramenta de migração (ver Limitações).

> **Os 12 recursos de demonstração são fictícios.** Os links usam o domínio
> `example.org`, reservado para exemplos (RFC 2606), e não apontam para
> conteúdos publicados. Por isso nenhum deles tem licença de uso atribuída:
> o campo `license` informa explicitamente que se trata de recurso fictício.

### Modelo de dados

Tabela `resources`:

| Campo | Tipo | Regras |
|---|---|---|
| `id` | inteiro | chave primária; definido nos dados de carga (estável) |
| `title` | texto | obrigatório; não pode ser só espaços; até 200 caracteres |
| `description` | texto | obrigatório; não pode ser só espaços; até 2000 caracteres |
| `theme` | texto (enum) | um dos valores de tema abaixo; indexado |
| `format` | texto (enum) | um dos valores de formato abaixo; indexado |
| `age_min`, `age_max` | inteiros | faixa etária recomendada, em anos, inclusiva; `0 ≤ age_min ≤ age_max ≤ 99` |
| `link` | texto | obrigatório; começa com `http://` ou `https://`; único; até 2048 caracteres |
| `license` | texto | obrigatório; não pode ser só espaços; até 200 caracteres |
| `search_text` | texto | uso interno: título + descrição em minúsculas e sem acentos, preenchido automaticamente; usado pela busca |

Os limites de tamanho e de idade são **decisões de modelagem** para impedir
valores absurdos, e não exigências do enunciado. O máximo de 99 anos, por
exemplo, apenas evita idades sem sentido.

Na API, a faixa etária será exposta como um objeto
`"age_range": {"min": 10, "max": 14}`.

| Tema (`theme`) | Rótulo | | Formato (`format`) | Rótulo |
|---|---|---|---|---|
| `agua` | Água | | `video` | Vídeo |
| `energia` | Energia | | `jogo` | Jogo |
| `residuos` | Resíduos | | `texto` | Texto |
| `biodiversidade` | Biodiversidade | | `podcast` | Podcast |
| `mudancas_climaticas` | Mudanças climáticas | | `infografico` | Infográfico |
| `consumo_consciente` | Consumo consciente | | | |

### Onde cada validação acontece

| Camada | O que valida | Onde |
|---|---|---|
| **Banco (SQLite)** | Campos obrigatórios (`NOT NULL`), texto não vazio, tamanho máximo, link `http(s)://`, link único, faixa etária válida, tema e formato entre os valores aceitos. Vale para qualquer escrita: API, carga ou SQL manual. | `CHECK`, `UNIQUE` e `NOT NULL` em `app/models.py` |
| **ORM (SQLAlchemy)** | Rejeita tema ou formato inválido antes de enviar ao banco. | tipo `Enum` em `app/models.py` |
| **Carga de dados** | Converte tema e formato do JSON para os enums; valor inválido interrompe a carga antes de gravar. A carga é uma transação única: se um registro violar uma regra, nada é gravado. | `app/seed.py` |
| **API (FastAPI + Pydantic)** | Tipos e limites dos parâmetros (`page`, `page_size`, `theme`, `format`, `resource_id`) e regras do termo de busca. Valor inválido → HTTP 422 com mensagem em português. | `app/routers/resources.py` e `app/schemas.py` |

Observação: o SQLite **não** aplica o tamanho declarado em `VARCHAR(n)`. Por
isso os limites de tamanho são garantidos por restrições `CHECK` explícitas.

## API REST

Base: `http://127.0.0.1:8000/api/v1`. Documentação interativa (Swagger UI)
em <http://127.0.0.1:8000/docs> e especificação OpenAPI em
<http://127.0.0.1:8000/openapi.json>.

| Método e rota | Descrição | Respostas |
|---|---|---|
| `GET /resources` | Lista recursos, com filtros e paginação | 200, 422 |
| `GET /resources/search?q=termo` | Busca por palavra-chave no título e na descrição, com filtros e paginação | 200, 422 |
| `GET /resources/{resource_id}` | Detalhes de um recurso | 200, 404, 422 |

### Parâmetros

| Parâmetro | Rotas | Regras |
|---|---|---|
| `theme` | listagem, busca | Opcional. Um dos valores de tema da tabela acima. |
| `format` | listagem, busca | Opcional. Um dos valores de formato da tabela acima. |
| `page` | listagem, busca | Inteiro ≥ 1. Padrão: 1. |
| `page_size` | listagem, busca | Inteiro de 1 a 50. Padrão: 10. |
| `q` | busca | Obrigatório. De 2 a 100 caracteres após remover espaços das extremidades; precisa conter ao menos uma letra ou número. |
| `resource_id` | detalhe | Inteiro ≥ 1. |

### Comportamento

- **Filtros combinados:** `theme` e `format` juntos retornam apenas recursos
  que atendem aos dois.
- **Paginação:** as respostas de lista trazem `items`, `total` (total de
  resultados), `page`, `page_size` e `total_pages`. Uma página além da última
  retorna **200** com `items: []` e o `total` real; sem resultados,
  `total_pages` é 0.
- **Ordenação:** alfabética pelo título, sem diferenciar acentos e
  maiúsculas; o `id` desempata. A ordem fixa garante que a paginação não
  repita nem pule itens.
- **Busca:**
  - o termo é dividido em palavras (letras e números; pontuação separa
    palavras) e **todas** precisam aparecer no título ou na descrição, em
    qualquer ordem e em qualquer um dos dois campos: `energia solar` e
    `solar energia` têm o mesmo resultado;
  - não diferencia maiúsculas, minúsculas nem acentos: `agua` encontra
    "Água";
  - cada palavra é procurada como trecho: `recicla` encontra "reciclagem";
  - `%` e `_` são tratados como caracteres comuns, não como curingas;
  - termo ausente, vazio, só com espaços, com menos de 2 ou mais de 100
    caracteres, ou sem letras/números → **422**.
- **Números muito grandes:** uma página muito além da última retorna 200 com
  `items` vazio, como qualquer página além do fim; um id maior do que o
  banco consegue armazenar retorna 404, como qualquer id inexistente.
- **Comportamentos padrão do FastAPI**, mantidos e documentados:
  - parâmetros desconhecidos (por exemplo, `?tema=agua`) são **ignorados**;
  - se um parâmetro for repetido (`?theme=agua&theme=energia`), vale o
    **último** valor;
  - uma barra no final do endereço (`/api/v1/resources/`) gera um
    redirecionamento (HTTP 307) para o endereço sem a barra;
  - somente o método GET é aceito; os demais, inclusive HEAD, retornam 405.

### Erros

| Código | Quando | Corpo |
|---|---|---|
| 404 | Recurso inexistente | `{"detail": "Recurso não encontrado."}` |
| 404 | Endereço (rota) inexistente | `{"detail": "Endereço não encontrado."}` |
| 405 | Método diferente de GET | `{"detail": "Método não permitido para este endereço."}` |
| 422 | Parâmetro inválido (um item por problema) | `{"detail": [{"loc": [...], "msg": "...", "type": "..."}]}` |
| 500 | Erro inesperado | `{"detail": "Erro interno do servidor. Tente novamente mais tarde."}` |

As mensagens estão em português. Erros inesperados não expõem detalhes
internos: o rastreamento completo vai apenas para o log do servidor.

### Exemplos

Respostas reais, capturadas com `curl` contra a API em execução com os
dados de demonstração.

**Listagem paginada (primeira página, 2 itens por página)** — HTTP 200

```bash
curl "http://127.0.0.1:8000/api/v1/resources?page_size=2"
```

```json
{
  "items": [
    {
      "id": 1,
      "title": "Caminho da água: do rio à torneira",
      "description": "Vídeo curto que acompanha o percurso da água desde a captação no rio até a chegada às casas, passando pelo tratamento e pela distribuição.",
      "theme": "agua",
      "format": "video",
      "age_range": {
        "min": 10,
        "max": 14
      },
      "link": "https://example.org/demo/recursos/caminho-da-agua",
      "license": "Recurso fictício de demonstração — sem licença de uso"
    },
    {
      "id": 11,
      "title": "Consumo consciente: antes de comprar, pense",
      "description": "Texto com perguntas para refletir antes de uma compra e exemplos de como reutilizar, consertar e compartilhar objetos.",
      "theme": "consumo_consciente",
      "format": "texto",
      "age_range": {
        "min": 13,
        "max": 18
      },
      "link": "https://example.org/demo/recursos/consumo-consciente",
      "license": "Recurso fictício de demonstração — sem licença de uso"
    }
  ],
  "total": 12,
  "page": 1,
  "page_size": 2,
  "total_pages": 6
}
```

**Filtros combinados: tema e formato** — HTTP 200

```bash
curl "http://127.0.0.1:8000/api/v1/resources?theme=agua&format=video"
```

```json
{
  "items": [
    {
      "id": 1,
      "title": "Caminho da água: do rio à torneira",
      "description": "Vídeo curto que acompanha o percurso da água desde a captação no rio até a chegada às casas, passando pelo tratamento e pela distribuição.",
      "theme": "agua",
      "format": "video",
      "age_range": {
        "min": 10,
        "max": 14
      },
      "link": "https://example.org/demo/recursos/caminho-da-agua",
      "license": "Recurso fictício de demonstração — sem licença de uso"
    }
  ],
  "total": 1,
  "page": 1,
  "page_size": 10,
  "total_pages": 1
}
```

**Filtros sem resultado** — HTTP 200

```bash
curl "http://127.0.0.1:8000/api/v1/resources?theme=mudancas_climaticas&format=jogo"
```

```json
{
  "items": [],
  "total": 0,
  "page": 1,
  "page_size": 10,
  "total_pages": 0
}
```

**Página além da última (`items` vazio, `total` real)** — HTTP 200

```bash
curl "http://127.0.0.1:8000/api/v1/resources?page=3"
```

```json
{
  "items": [],
  "total": 12,
  "page": 3,
  "page_size": 10,
  "total_pages": 2
}
```

**Busca com duas palavras em ordem diferente da do título** — HTTP 200

```bash
curl "http://127.0.0.1:8000/api/v1/resources/search?q=solar%20energia"
```

```json
{
  "items": [
    {
      "id": 4,
      "title": "Energia solar explicada para iniciantes",
      "description": "Vídeo que explica como os painéis fotovoltaicos transformam a luz do Sol em eletricidade e onde essa tecnologia já é usada no Brasil.",
      "theme": "energia",
      "format": "video",
      "age_range": {
        "min": 12,
        "max": 17
      },
      "link": "https://example.org/demo/recursos/energia-solar-iniciantes",
      "license": "Recurso fictício de demonstração — sem licença de uso"
    }
  ],
  "total": 1,
  "page": 1,
  "page_size": 10,
  "total_pages": 1
}
```

**Detalhe de um recurso** — HTTP 200

```bash
curl "http://127.0.0.1:8000/api/v1/resources/4"
```

```json
{
  "id": 4,
  "title": "Energia solar explicada para iniciantes",
  "description": "Vídeo que explica como os painéis fotovoltaicos transformam a luz do Sol em eletricidade e onde essa tecnologia já é usada no Brasil.",
  "theme": "energia",
  "format": "video",
  "age_range": {
    "min": 12,
    "max": 17
  },
  "link": "https://example.org/demo/recursos/energia-solar-iniciantes",
  "license": "Recurso fictício de demonstração — sem licença de uso"
}
```

**Recurso inexistente** — HTTP 404

```bash
curl "http://127.0.0.1:8000/api/v1/resources/999"
```

```json
{
  "detail": "Recurso não encontrado."
}
```

**Termo de busca curto demais (`" a "` vira `"a"` após remover os espaços)** — HTTP 422

```bash
curl "http://127.0.0.1:8000/api/v1/resources/search?q=%20a%20"
```

```json
{
  "detail": [
    {
      "loc": [
        "query",
        "q"
      ],
      "msg": "O termo de busca deve ter entre 2 e 100 caracteres, desconsiderando espaços nas extremidades.",
      "type": "value_error"
    }
  ]
}
```

**Vários parâmetros inválidos (um item por problema)** — HTTP 422

```bash
curl "http://127.0.0.1:8000/api/v1/resources?page_size=51&theme=politica"
```

```json
{
  "detail": [
    {
      "loc": [
        "query",
        "theme"
      ],
      "msg": "Valor inválido. Valores aceitos: 'agua', 'energia', 'residuos', 'biodiversidade', 'mudancas_climaticas' ou 'consumo_consciente'.",
      "type": "enum"
    },
    {
      "loc": [
        "query",
        "page_size"
      ],
      "msg": "Deve ser menor ou igual a 50.",
      "type": "less_than_equal"
    }
  ]
}
```

## Frontend (interface web)

Com a API em execução, em outro terminal (os comandos são iguais em Linux,
macOS e Windows):

```bash
cd frontend
npm ci
npm run dev
```

- Interface: <http://localhost:5173>

`npm ci` instala exatamente as versões registradas em `package-lock.json`,
garantindo uma instalação reproduzível.

O Vite repassa as requisições para `/api` à API em `http://127.0.0.1:8000`,
então não é necessário configurar CORS. Para testar o build de produção:
`npm run build` e `npm run preview` (interface em <http://localhost:4173>,
com o mesmo proxy).

### Funcionalidades

- **Listagem** em cards, 6 por página, em ordem alfabética.
- **Busca por palavra-chave** e **filtros por tema e formato**, combináveis,
  aplicados ao enviar o formulário (botão "Buscar" ou Enter).
- **Paginação** com "Página anterior" / "Próxima página".
- **Detalhe** de cada recurso, com tema, formato, faixa etária, licença e
  link; "Voltar ao catálogo" restaura a busca e os filtros.
- **Estados** de carregamento, erro (com "Tentar novamente"), nenhum
  resultado, página inexistente e recurso inexistente.

Os critérios ficam na URL (`/?busca=agua&tema=energia&formato=video&pagina=2`),
então os botões Voltar/Avançar do navegador, recarregar a página e
compartilhar o link mantêm a busca. O detalhe fica em `/recursos/{id}`.

### Decisões de interface e acessibilidade

- HTML semântico: `header`, `main`, `footer`, `nav` (paginação), região de
  busca (`<search>`), lista (`<ul>`) de cards (`<article>`) e hierarquia de
  títulos `h1` → `h2` → `h3`.
- Link "Pular para o conteúdo principal" como primeiro item do teclado.
- Todos os campos com rótulo visível associado (`<label for>`); o placeholder
  não é usado como rótulo.
- Erro de validação da busca exibido junto ao campo, associado por
  `aria-describedby`, com `aria-invalid` e foco levado ao campo.
- Resultado da busca e dos filtros anunciado por uma região `role="status"`
  ("3 recursos encontrados. Página 1 de 1."), sem mover o foco.
- Foco movido só quando necessário: para o título "Resultados" ao trocar de
  página e para o título da página ao abrir um detalhe ou voltar ao catálogo.
- Selos de tema e formato sempre com texto (a cor nunca é a única
  informação); para leitores de tela, prefixados com "Tema:" e "Formato:".
- Contraste de todos os pares de cores verificado por cálculo (texto ≥ 4,5:1;
  foco e bordas de campos ≥ 3:1); foco visível com contorno de 3px.
- Tamanhos em `rem` e layout fluido: sem rolagem horizontal em 320px de
  largura nem com zoom de 200%.
- `prefers-reduced-motion` respeitado.

O que foi verificado, como e o que ainda está pendente está em
[`docs/acessibilidade.md`](docs/acessibilidade.md). O projeto **não declara
conformidade WCAG**: houve teste com o leitor de tela Orca, mas não com outros
leitores, dispositivos móveis ou pessoas com deficiência.

## Testes e verificações

Backend (dentro de `backend/`, com o `.venv` ativado):

```bash
pytest                  # testes automatizados
ruff check .            # lint
ruff format --check .   # formatação
```

Um dos testes (`tests/test_frontend_taxonomy.py`) confere que os temas e
formatos de `frontend/src/taxonomy.json` são exatamente os aceitos pela API.

Os testes usam um banco SQLite **em memória**, criado do zero para cada
teste. Eles nunca abrem o banco de desenvolvimento, e a própria suíte
verifica que `backend/catalogo.db` não foi criado nem alterado.

Frontend (dentro de `frontend/`):

```bash
npm run lint        # oxlint (inclui regras de acessibilidade jsx-a11y)
npm run typecheck   # verificação de tipos do TypeScript
npm run build       # build de produção
```

Validação em navegador real (dentro de `frontend/`), com a API e o
`npm run dev` em execução em outros terminais:

```bash
npm run test:e2e
```

O roteiro abre um Chrome headless (sem dependências adicionais) e executa as
operações da interface — busca, filtros, paginação, detalhe, estados de erro
e vazio, foco, teclado e larguras de tela — informando cada verificação como
PASSOU ou FALHOU. As falhas da API são simuladas pelo próprio navegador.
Requer Google Chrome ou Chromium; se o executável não for `google-chrome`,
indique-o em `CHROME_PATH` (por exemplo, `CHROME_PATH=chromium npm run test:e2e`).

## Limitações conhecidas

- **Sem migrações de esquema.** As tabelas são criadas com `create_all`,
  que não altera tabelas existentes. Para uma única tabela e um banco de
  demonstração recriável, isso mantém o projeto simples. Com o esquema
  evoluindo, o caminho seria adotar o Alembic.
- **Carga automática pensada para um único processo.** Se vários processos
  da API iniciarem ao mesmo tempo sobre um banco vazio, mais de um pode
  tentar a carga; os ids fixos impedem duplicação, mas a inicialização do
  segundo falharia. O projeto roda com um único processo.
- **Busca por trecho com `LIKE`.** Adequada a um catálogo pequeno; não há
  ranking de relevância nem tolerância a erros de digitação. Para volumes
  maiores, o caminho seria a busca textual do banco (FTS5 no SQLite ou
  `tsvector` no PostgreSQL).
- **Swagger UI depende de internet.** A página `/docs` carrega seus arquivos
  JavaScript e CSS de uma CDN; a API e o `/openapi.json` funcionam offline.
- **Testes do frontend em navegador real, sem testes de componentes.** O
  roteiro `npm run test:e2e` valida a interface de ponta a ponta; não há
  testes unitários de componentes (por exemplo, com Vitest).
- **Tipagem flexível do SQLite.** O SQLite aceita, por SQL manual, texto em
  colunas inteiras. Pela aplicação isso não ocorre, pois o ORM e a API
  tipam os valores.

## Uso de IA

O desenvolvimento contou com apoio do assistente Claude (Claude Code). O
registro detalhado está em [`docs/uso-de-ia.md`](docs/uso-de-ia.md).
