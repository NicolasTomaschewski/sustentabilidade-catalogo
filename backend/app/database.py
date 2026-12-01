"""Conexão com o banco de dados (SQLAlchemy 2).

Não há engine global: quem cria a aplicação (main.create_app), o script de
carga (seed.main) ou os testes decide qual banco usar e cria o engine. Isso
garante que os testes nunca abram o banco de desenvolvimento por engano.
"""

from collections.abc import Iterator

from fastapi import Request
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


class Base(DeclarativeBase):
    """Classe base de todos os modelos ORM."""


def make_engine(url: str) -> Engine:
    """Cria o engine. Para SQLite, permite uso da conexão por mais de uma thread,
    pois o FastAPI pode atender uma requisição em thread diferente da que abriu
    a conexão."""
    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    return create_engine(url, connect_args=connect_args)


def make_session_factory(engine: Engine) -> sessionmaker[Session]:
    """Fábrica de sessões ligada a um engine."""
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def init_db(engine: Engine) -> None:
    """Cria as tabelas que ainda não existem. Seguro para executar várias vezes."""
    # Importa os modelos para registrá-los em Base.metadata antes do create_all.
    from app import models  # noqa: F401

    Base.metadata.create_all(engine)


def get_db(request: Request) -> Iterator[Session]:
    """Dependência do FastAPI: abre uma sessão por requisição e a fecha no fim.

    A fábrica de sessões é a da própria aplicação (definida em create_app),
    então cada aplicação, inclusive a dos testes, usa o seu banco.
    """
    with request.app.state.session_factory() as session:
        yield session
