"""Ponto de entrada da API: cria a aplicação FastAPI.

Execute com: uvicorn app.main:app --reload
"""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy import Engine

from app.config import DATABASE_URL
from app.database import init_db, make_engine, make_session_factory
from app.errors import register_error_handlers
from app.routers import resources
from app.seed import seed_if_empty

# Logger do uvicorn: assim as mensagens aparecem no terminal junto às do servidor.
logger = logging.getLogger("uvicorn.error")

API_DESCRIPTION = """
API REST para consultar um catálogo de recursos educacionais sobre
sustentabilidade destinados ao público juvenil.

**Os recursos de demonstração são fictícios**: os links usam o domínio
`example.org` e não apontam para conteúdos publicados.

### Regras gerais

- **Paginação:** `page` (a partir de 1, padrão 1) e `page_size` (de 1 a 50,
  padrão 10). As respostas de lista trazem `items`, `total`, `page`,
  `page_size` e `total_pages`. Uma página além da última retorna `items`
  vazio com o `total` real.
- **Ordenação:** alfabética pelo título, sem diferenciar acentos e
  maiúsculas.
- **Filtros:** `theme` e `format` são opcionais e podem ser combinados.
- **Parâmetros desconhecidos** na consulta são ignorados.
- **Erros:** 404 e 500 retornam `{"detail": "mensagem"}`; parâmetros
  inválidos retornam 422 com um item por problema em `detail`
  (`loc`, `msg`, `type`). Todas as mensagens estão em português.
"""


def create_app(engine: Engine) -> FastAPI:
    """Cria a aplicação ligada ao banco do `engine` informado.

    A aplicação real usa o banco configurado em DATABASE_URL (ver `app` abaixo);
    os testes chamam create_app com um banco em memória.
    """

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        # Na inicialização: cria as tabelas, se necessário, e carrega os dados
        # de demonstração somente se o banco estiver vazio.
        init_db(engine)
        with app.state.session_factory() as session:
            result = seed_if_empty(session)
        if result is not None:
            logger.info("Banco vazio: %d recursos de demonstração carregados.", result.created)
        yield

    app = FastAPI(
        title="Catálogo de Recursos Educacionais sobre Sustentabilidade",
        # operationId da OpenAPI = nome da função da rota (ex.: "list_resources"),
        # em vez do nome longo gerado por padrão.
        generate_unique_id_function=lambda route: route.name,
        description=API_DESCRIPTION,
        version="1.0.0",
        openapi_tags=[
            {
                "name": "Recursos",
                "description": "Listagem, busca e detalhe dos recursos educacionais.",
            }
        ],
        docs_url="/docs",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )
    # Fábrica de sessões usada pela dependência get_db (database.py).
    app.state.session_factory = make_session_factory(engine)
    register_error_handlers(app)
    app.include_router(resources.router)
    return app


# Aplicação usada pelo uvicorn. Criar o engine não abre conexão nem cria o
# arquivo do banco; isso só acontece quando o servidor inicia.
app = create_app(make_engine(DATABASE_URL))
