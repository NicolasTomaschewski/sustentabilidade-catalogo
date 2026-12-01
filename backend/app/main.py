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
from app.seed import seed_if_empty

# Logger do uvicorn: assim as mensagens aparecem no terminal junto às do servidor.
logger = logging.getLogger("uvicorn.error")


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
        description=(
            "API REST para consultar recursos educacionais sobre sustentabilidade "
            "destinados ao público juvenil."
        ),
        version="0.1.0",
        docs_url="/docs",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )
    # Fábrica de sessões usada pela dependência get_db (database.py).
    app.state.session_factory = make_session_factory(engine)
    return app


# Aplicação usada pelo uvicorn. Criar o engine não abre conexão nem cria o
# arquivo do banco; isso só acontece quando o servidor inicia.
app = create_app(make_engine(DATABASE_URL))
