"""Testes das funções de normalização de texto."""

import pytest

from app.text import collapse_spaces, escape_like, extract_search_terms, normalize_for_search


def test_collapse_spaces_remove_espacos_extras() -> None:
    assert collapse_spaces("  Energia   solar \n em casa ") == "Energia solar em casa"


@pytest.mark.parametrize(
    ("entrada", "esperado"),
    [
        ("Água", "agua"),
        ("MUDANÇAS CLIMÁTICAS", "mudancas climaticas"),
        ("  Resíduos   sólidos ", "residuos solidos"),
        ("ação, coração e pão", "acao, coracao e pao"),
    ],
)
def test_normalize_for_search_remove_acentos_e_maiusculas(entrada: str, esperado: str) -> None:
    assert normalize_for_search(entrada) == esperado


@pytest.mark.parametrize(
    ("entrada", "esperado"),
    [
        ("Energia solar", ["energia", "solar"]),
        ("  SOLAR,  energia! ", ["solar", "energia"]),
        ("água Água AGUA", ["agua"]),
        ("!! ?? ...", []),
    ],
)
def test_extract_search_terms(entrada: str, esperado: list[str]) -> None:
    assert extract_search_terms(entrada) == esperado


def test_escape_like_escapa_curingas_e_a_barra() -> None:
    assert escape_like("100%_a\\b") == "100\\%\\_a\\\\b"
