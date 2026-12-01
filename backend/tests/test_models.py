"""Testes de persistência e integridade do modelo Resource.

As restrições são testadas também com SQL direto, para provar que estão no
banco (CHECK/UNIQUE/NOT NULL) e não apenas no código Python.
"""

from collections.abc import Callable

import pytest
from sqlalchemy import Engine, inspect, select, text
from sqlalchemy.exc import IntegrityError, StatementError
from sqlalchemy.orm import Session

from app.models import (
    AGE_MAX_LIMIT,
    AGE_MIN_LIMIT,
    DESCRIPTION_MAX_LENGTH,
    LICENSE_MAX_LENGTH,
    LINK_MAX_LENGTH,
    TITLE_MAX_LENGTH,
    Format,
    Resource,
    Theme,
)
from tests.conftest import resource_data


def test_persiste_e_recupera_todos_os_campos(session: Session) -> None:
    session.add(Resource(**resource_data()))
    session.commit()
    session.expunge_all()  # força a leitura a partir do banco, não do cache da sessão

    saved = session.get(Resource, 100)
    assert saved is not None
    assert saved.title == "Recurso de teste"
    assert saved.description == "Descrição do recurso de teste."
    assert saved.theme is Theme.AGUA
    assert saved.format is Format.VIDEO
    assert (saved.age_min, saved.age_max) == (10, 14)
    assert saved.link == "https://example.org/teste"
    assert saved.license == "Recurso fictício de teste"


def test_enums_sao_gravados_pelo_valor(session: Session, engine: Engine) -> None:
    session.add(Resource(**resource_data(theme=Theme.MUDANCAS_CLIMATICAS)))
    session.commit()
    with engine.connect() as conn:
        row = conn.execute(text("SELECT theme, format FROM resources")).one()
    assert tuple(row) == ("mudancas_climaticas", "video")


def test_search_text_e_preenchido_na_insercao(session: Session) -> None:
    session.add(Resource(**resource_data(title="Água e Energia", description="Ação  Local")))
    session.commit()
    saved = session.get(Resource, 100)
    assert saved is not None
    assert saved.search_text == "agua e energia acao local"


def test_search_text_e_atualizado_na_alteracao(session: Session) -> None:
    session.add(Resource(**resource_data()))
    session.commit()
    resource = session.get(Resource, 100)
    assert resource is not None

    resource.title = "Biodiversidade Urbana"
    session.commit()
    assert resource.search_text.startswith("biodiversidade urbana ")


def test_tabela_tem_indices_nos_campos_de_filtro(engine: Engine) -> None:
    indexed = {
        column
        for index in inspect(engine).get_indexes("resources")
        for column in index["column_names"]
    }
    assert {"theme", "format"} <= indexed


# --- Restrições verificadas pelo banco, via SQL direto ---------------------

INSERT_SQL = text(
    "INSERT INTO resources "
    "(id, title, description, theme, format, age_min, age_max, link, license, search_text) "
    "VALUES (:id, :title, :description, :theme, :format, :age_min, :age_max, :link, :license, '')"
)


def raw_values(**overrides: object) -> dict[str, object]:
    values = {**resource_data(), "theme": "agua", "format": "video"}
    values.update(overrides)
    return values


@pytest.mark.parametrize(
    "overrides",
    [
        pytest.param({"title": "   "}, id="titulo-em-branco"),
        pytest.param({"description": ""}, id="descricao-vazia"),
        pytest.param({"license": " "}, id="licenca-em-branco"),
        pytest.param({"theme": "politica"}, id="tema-inexistente"),
        pytest.param({"format": "AGUA"}, id="formato-inexistente"),
        pytest.param({"link": "ftp://example.org/x"}, id="link-sem-http"),
        pytest.param({"link": "example.org/x"}, id="link-sem-esquema"),
        pytest.param({"age_min": 15, "age_max": 10}, id="idade-min-maior-que-max"),
        pytest.param({"age_min": -1}, id="idade-negativa"),
        pytest.param({"age_max": 100}, id="idade-acima-do-limite"),
        pytest.param({"title": None}, id="titulo-nulo"),
        pytest.param({"age_min": None}, id="idade-nula"),
    ],
)
def test_banco_rejeita_registro_invalido(engine: Engine, overrides: dict[str, object]) -> None:
    with engine.connect() as conn, pytest.raises(IntegrityError):
        conn.execute(INSERT_SQL, raw_values(**overrides))


def test_banco_aceita_registro_valido_via_sql(engine: Engine) -> None:
    with engine.begin() as conn:
        conn.execute(INSERT_SQL, raw_values())
        assert conn.execute(text("SELECT count(*) FROM resources")).scalar_one() == 1


# --- Limites de tamanho (o SQLite ignora o n de VARCHAR(n); quem limita é o CHECK)


def text_of_length(length: int, char: str = "a") -> str:
    return char * length


def link_of_length(length: int) -> str:
    prefix = "https://example.org/"
    return prefix + "a" * (length - len(prefix))


LENGTH_LIMITS = [
    pytest.param("title", TITLE_MAX_LENGTH, text_of_length, id="titulo"),
    pytest.param("description", DESCRIPTION_MAX_LENGTH, text_of_length, id="descricao"),
    pytest.param("license", LICENSE_MAX_LENGTH, text_of_length, id="licenca"),
    pytest.param("link", LINK_MAX_LENGTH, link_of_length, id="link"),
]


@pytest.mark.parametrize(("field", "max_length", "make_value"), LENGTH_LIMITS)
def test_banco_aceita_texto_no_tamanho_maximo(
    engine: Engine, field: str, max_length: int, make_value: Callable[[int], str]
) -> None:
    value = make_value(max_length)
    assert len(value) == max_length
    with engine.begin() as conn:
        conn.execute(INSERT_SQL, raw_values(**{field: value}))


@pytest.mark.parametrize(("field", "max_length", "make_value"), LENGTH_LIMITS)
def test_banco_rejeita_texto_acima_do_tamanho_maximo(
    engine: Engine, field: str, max_length: int, make_value: Callable[[int], str]
) -> None:
    value = make_value(max_length + 1)
    with engine.connect() as conn, pytest.raises(IntegrityError):
        conn.execute(INSERT_SQL, raw_values(**{field: value}))


def test_limite_conta_caracteres_e_nao_bytes(engine: Engine) -> None:
    # "á" ocupa 2 bytes em UTF-8, mas conta como 1 caractere.
    with engine.begin() as conn:
        conn.execute(INSERT_SQL, raw_values(title=text_of_length(TITLE_MAX_LENGTH, "á")))
    with engine.connect() as conn, pytest.raises(IntegrityError):
        conn.execute(
            INSERT_SQL,
            raw_values(id=101, link="https://example.org/outro",
                       title=text_of_length(TITLE_MAX_LENGTH + 1, "á")),
        )  # fmt: skip


@pytest.mark.parametrize(
    ("age_min", "age_max"),
    [(AGE_MIN_LIMIT, AGE_MIN_LIMIT), (AGE_MAX_LIMIT, AGE_MAX_LIMIT), (12, 12)],
)
def test_banco_aceita_idades_nos_limites(engine: Engine, age_min: int, age_max: int) -> None:
    with engine.begin() as conn:
        conn.execute(INSERT_SQL, raw_values(age_min=age_min, age_max=age_max))


def test_link_duplicado_e_rejeitado(session: Session) -> None:
    session.add(Resource(**resource_data(id=1, link="https://example.org/igual")))
    session.commit()
    session.add(Resource(**resource_data(id=2, link="https://example.org/igual")))
    with pytest.raises(IntegrityError):
        session.commit()


def test_id_duplicado_e_rejeitado(engine: Engine) -> None:
    with engine.connect() as conn:
        conn.execute(INSERT_SQL, raw_values(id=7, link="https://example.org/a"))
        with pytest.raises(IntegrityError):
            conn.execute(INSERT_SQL, raw_values(id=7, link="https://example.org/b"))


def test_orm_rejeita_tema_invalido_antes_de_gravar(session: Session) -> None:
    session.add(Resource(**resource_data(theme="politica")))
    with pytest.raises(StatementError):
        session.commit()
    session.rollback()
    assert session.scalars(select(Resource)).all() == []
