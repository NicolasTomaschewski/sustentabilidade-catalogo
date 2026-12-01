"""Testes da criação e da inicialização da aplicação."""

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from app.database import get_db, init_db, make_session_factory
from app.main import create_app
from app.models import Resource
from app.seed import count_resources, load_seed_data
from tests.conftest import make_memory_engine, resource_data


def test_openapi_disponivel(client: TestClient) -> None:
    response = client.get("/openapi.json")
    assert response.status_code == 200
    assert response.json()["info"]["title"].startswith("Catálogo de Recursos")


def test_inicializacao_carrega_dados_quando_banco_esta_vazio(engine: Engine) -> None:
    with TestClient(create_app(engine)):
        pass
    with make_session_factory(engine)() as session:
        assert count_resources(session) == len(load_seed_data())


def test_reinicializacao_nao_duplica_dados(engine: Engine) -> None:
    app = create_app(engine)
    for _ in range(3):  # três inicializações seguidas sobre o mesmo banco
        with TestClient(app):
            pass
    with make_session_factory(engine)() as session:
        assert count_resources(session) == len(load_seed_data())


def test_inicializacao_nao_carrega_dados_se_banco_ja_tem_recursos(
    engine: Engine, session: Session
) -> None:
    session.add(Resource(**resource_data()))
    session.commit()

    with TestClient(create_app(engine)):
        pass

    assert count_resources(session) == 1


def test_inicializacao_cria_tabelas_em_banco_novo() -> None:
    engine = make_memory_engine()  # sem init_db: banco totalmente vazio
    with TestClient(create_app(engine)):
        pass
    with make_session_factory(engine)() as session:
        assert count_resources(session) == len(load_seed_data())
    engine.dispose()


def test_get_db_usa_o_banco_da_propria_aplicacao(engine: Engine) -> None:
    # Rota criada só neste teste para observar a sessão entregue por get_db.
    app: FastAPI = create_app(engine)

    @app.get("/_contagem")
    def contagem(db: Session = Depends(get_db)) -> dict[str, int]:
        return {"total": count_resources(db)}

    other_engine = make_memory_engine()
    init_db(other_engine)
    other_app = create_app(other_engine)

    @other_app.get("/_contagem")
    def contagem_outra(db: Session = Depends(get_db)) -> dict[str, int]:
        return {"total": count_resources(db)}

    with make_session_factory(other_engine)() as session:  # outro banco: 1 recurso só
        session.add(Resource(**resource_data()))
        session.commit()

    with TestClient(app) as client, TestClient(other_app) as other_client:
        assert client.get("/_contagem").json() == {"total": len(load_seed_data())}
        assert other_client.get("/_contagem").json() == {"total": 1}
    other_engine.dispose()
