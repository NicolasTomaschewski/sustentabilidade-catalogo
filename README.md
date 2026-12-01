# Catálogo de Recursos Educacionais sobre Sustentabilidade

Atividade prática da seleção para a bolsa PCI-DD de Desenvolvimento Web/API
(Ibict/COTEA — projeto *Plataforma Digital de Informação para a
Sustentabilidade para o público juvenil*).

O projeto é composto por uma **API REST** (FastAPI + SQLite) e uma
**interface web acessível** (React + TypeScript + Vite) que consome a API.

> **Estado atual:** ambiente, modelo de dados e carga de demonstração
> prontos. Os endpoints da API e a interface do catálogo ainda serão
> implementados.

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
│   ├── src/                 # código da interface (React + TypeScript)
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json    # versões exatas das dependências (usado por npm ci)
│   └── vite.config.ts       # inclui o proxy /api → API em desenvolvimento
├── docs/                    # decisões do projeto e registro de uso de IA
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
| **API (Pydantic)** | Parâmetros de consulta e formato das respostas, com mensagens de erro ao cliente. | *a implementar na etapa da API* |

Observação: o SQLite **não** aplica o tamanho declarado em `VARCHAR(n)`. Por
isso os limites de tamanho são garantidos por restrições `CHECK` explícitas.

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

Em desenvolvimento, o Vite repassa as requisições para `/api` à API em
`http://127.0.0.1:8000`, então não é necessário configurar CORS.

## Testes e verificações

Backend (dentro de `backend/`, com o `.venv` ativado):

```bash
pytest                  # testes automatizados
ruff check .            # lint
ruff format --check .   # formatação
```

Os testes usam um banco SQLite **em memória**, criado do zero para cada
teste. Eles nunca abrem o banco de desenvolvimento, e a própria suíte
verifica que `backend/catalogo.db` não foi criado nem alterado.

Frontend (dentro de `frontend/`):

```bash
npm run lint        # oxlint (inclui regras de acessibilidade jsx-a11y)
npm run typecheck   # verificação de tipos do TypeScript
npm run build       # build de produção
```

## Limitações conhecidas

- **Sem migrações de esquema.** As tabelas são criadas com `create_all`,
  que não altera tabelas existentes. Para uma única tabela e um banco de
  demonstração recriável, isso mantém o projeto simples. Com o esquema
  evoluindo, o caminho seria adotar o Alembic.
- **Carga automática pensada para um único processo.** Se vários processos
  da API iniciarem ao mesmo tempo sobre um banco vazio, mais de um pode
  tentar a carga; os ids fixos impedem duplicação, mas a inicialização do
  segundo falharia. O projeto roda com um único processo.
- **Tipagem flexível do SQLite.** O SQLite aceita, por SQL manual, texto em
  colunas inteiras. Pela aplicação isso não ocorre, pois o ORM e a API
  tipam os valores.

## Uso de IA

O desenvolvimento contou com apoio do assistente Claude (Claude Code). O
registro detalhado está em [`docs/uso-de-ia.md`](docs/uso-de-ia.md).
