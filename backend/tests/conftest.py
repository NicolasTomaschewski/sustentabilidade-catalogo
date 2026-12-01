"""Fixtures compartilhadas pelos testes.

Cada teste recebe um banco SQLite novo, em memória: os testes ficam isolados
entre si e nunca tocam no banco de desenvolvimento (backend/catalogo.db).
"""

import hashlib
from collections.abc import Iterator
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.config import BACKEND_DIR
from app.database import init_db, make_session_factory
from app.main import create_app
from app.models import Format, Theme

DEV_DATABASE = BACKEND_DIR / "catalogo.db"


def _file_fingerprint() -> str | None:
    """Hash do banco de desenvolvimento, ou None se o arquivo não existe."""
    if not DEV_DATABASE.exists():
        return None
    return hashlib.sha256(DEV_DATABASE.read_bytes()).hexdigest()


@pytest.fixture(scope="session", autouse=True)
def _dev_database_untouched() -> Iterator[None]:
    """Guarda: a suíte falha se o banco de desenvolvimento for criado ou alterado."""
    before = _file_fingerprint()
    yield
    assert _file_fingerprint() == before, "os testes alteraram backend/catalogo.db"


def make_memory_engine() -> Engine:
    # StaticPool reaproveita uma única conexão; sem isso, cada conexão nova
    # a "sqlite://" enxergaria um banco em memória diferente e vazio.
    return create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )


@pytest.fixture
def engine() -> Iterator[Engine]:
    """Banco em memória com as tabelas criadas e vazio."""
    test_engine = make_memory_engine()
    init_db(test_engine)
    yield test_engine
    test_engine.dispose()


@pytest.fixture
def session(engine: Engine) -> Iterator[Session]:
    with make_session_factory(engine)() as db_session:
        yield db_session


@pytest.fixture
def app(engine: Engine) -> FastAPI:
    """Aplicação ligada ao banco em memória do teste."""
    return create_app(engine)


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    """Cliente HTTP de teste. O bloco `with` executa o lifespan da aplicação
    (criação das tabelas e carga automática), como na inicialização real."""
    with TestClient(app) as test_client:
        yield test_client


def resource_data(**overrides: Any) -> dict[str, Any]:
    """Dados válidos de um recurso, com campos substituíveis por teste."""
    data: dict[str, Any] = {
        "id": 100,
        "title": "Recurso de teste",
        "description": "Descrição do recurso de teste.",
        "theme": Theme.AGUA,
        "format": Format.VIDEO,
        "age_min": 10,
        "age_max": 14,
        "link": "https://example.org/teste",
        "license": "Recurso fictício de teste",
    }
    data.update(overrides)
    return data
