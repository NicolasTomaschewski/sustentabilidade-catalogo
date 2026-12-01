"""Consistência entre os enums da API e os rótulos do frontend (decisão N).

O frontend guarda os rótulos em português de temas e formatos em
frontend/src/taxonomy.json, e deriva dali os seus tipos TypeScript. Este teste
falha se um valor existir de um lado e não do outro.
"""

import json

import pytest

from app.config import BACKEND_DIR
from app.models import Format, Theme

TAXONOMY_FILE = BACKEND_DIR.parent / "frontend" / "src" / "taxonomy.json"


@pytest.fixture(scope="module")
def taxonomy() -> dict[str, dict[str, str]]:
    return json.loads(TAXONOMY_FILE.read_text(encoding="utf-8"))


def test_temas_do_frontend_sao_os_mesmos_da_api(taxonomy: dict[str, dict[str, str]]) -> None:
    assert list(taxonomy["themes"]) == [theme.value for theme in Theme]


def test_formatos_do_frontend_sao_os_mesmos_da_api(taxonomy: dict[str, dict[str, str]]) -> None:
    assert list(taxonomy["formats"]) == [fmt.value for fmt in Format]


def test_todos_os_rotulos_estao_preenchidos(taxonomy: dict[str, dict[str, str]]) -> None:
    labels = [*taxonomy["themes"].values(), *taxonomy["formats"].values()]
    assert all(label.strip() for label in labels)
    assert len(set(labels)) == len(labels), "rótulos repetidos confundiriam a interface"
