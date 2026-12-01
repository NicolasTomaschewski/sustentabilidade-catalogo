"""Testes da carga de dados de demonstração."""

import json
from pathlib import Path

import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Format, Resource, Theme
from app.seed import SEED_FILE, load_seed_data, seed


def count_resources(session: Session) -> int:
    return session.scalar(select(func.count()).select_from(Resource)) or 0


@pytest.fixture
def records() -> list[dict]:
    return load_seed_data()


# --- Conteúdo do arquivo de carga ------------------------------------------


def test_arquivo_tem_pelo_menos_10_recursos(records: list[dict]) -> None:
    assert len(records) >= 10


def test_ids_e_links_sao_unicos(records: list[dict]) -> None:
    ids = [r["id"] for r in records]
    links = [r["link"] for r in records]
    assert len(ids) == len(set(ids))
    assert len(links) == len(set(links))


def test_todos_os_registros_tem_os_campos_obrigatorios(records: list[dict]) -> None:
    expected = {
        "id", "title", "description", "theme", "format",
        "age_min", "age_max", "link", "license",
    }  # fmt: skip
    for record in records:
        assert set(record) == expected, record["id"]


def test_dados_cobrem_todos_os_temas_e_formatos(records: list[dict]) -> None:
    assert {r["theme"] for r in records} == set(Theme)
    assert {r["format"] for r in records} == set(Format)


def test_dados_permitem_testar_filtros_combinados(records: list[dict]) -> None:
    # Algum tema precisa ter mais de um recurso, com formatos diferentes;
    # do contrário, combinar tema + formato não mostraria diferença em relação
    # a filtrar só pelo tema.
    formats_by_theme: dict[Theme, set[Format]] = {}
    for r in records:
        formats_by_theme.setdefault(r["theme"], set()).add(r["format"])
    assert any(len(formats) >= 2 for formats in formats_by_theme.values())


def test_dados_ficticios_estao_identificados() -> None:
    raw = json.loads(SEED_FILE.read_text(encoding="utf-8"))
    assert "FICTÍCIOS" in raw["_aviso"]
    for record in raw["resources"]:
        # Links apenas no domínio reservado para exemplos (RFC 2606).
        assert record["link"].startswith("https://example.org/"), record["id"]
        # Nenhuma licença real atribuída a conteúdo inexistente.
        assert "fictício" in record["license"].lower(), record["id"]


def test_tema_invalido_no_arquivo_gera_erro(tmp_path: Path) -> None:
    bad = tmp_path / "seed.json"
    bad.write_text(json.dumps({"resources": [{"theme": "politica", "format": "video"}]}))
    with pytest.raises(ValueError):
        load_seed_data(bad)


# --- Comportamento da carga no banco ----------------------------------------


def test_carga_insere_todos_os_registros(session: Session, records: list[dict]) -> None:
    result = seed(session, records)
    assert result.created == len(records)
    assert (result.updated, result.unchanged) == (0, 0)
    assert count_resources(session) == len(records)


def test_carga_repetida_nao_duplica(session: Session, records: list[dict]) -> None:
    seed(session, records)
    second = seed(session, records)
    third = seed(session, records)
    assert count_resources(session) == len(records)
    assert second.created == third.created == 0
    assert second.unchanged == len(records)


def test_carga_atualiza_registro_alterado_no_arquivo(session: Session, records: list[dict]) -> None:
    seed(session, records)
    changed = [dict(r) for r in records]
    changed[0]["title"] = "Título revisado"

    result = seed(session, changed)

    assert (result.created, result.updated) == (0, 1)
    resource = session.get(Resource, changed[0]["id"])
    assert resource is not None
    assert resource.title == "Título revisado"
    assert resource.search_text.startswith("titulo revisado ")
    assert count_resources(session) == len(records)


def test_carga_preserva_registros_que_nao_estao_no_arquivo(
    session: Session, records: list[dict]
) -> None:
    seed(session, records)
    seed(session, records[:3])
    assert count_resources(session) == len(records)


def test_carga_com_registro_invalido_nao_grava_nada(session: Session, records: list[dict]) -> None:
    broken = [dict(r) for r in records]
    broken[-1]["age_min"] = 50  # maior que age_max: viola o CHECK
    with pytest.raises(IntegrityError):
        seed(session, broken)
    session.rollback()
    assert count_resources(session) == 0
