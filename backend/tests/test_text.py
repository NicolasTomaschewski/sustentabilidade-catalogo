"""Testes das funções de normalização de texto."""

import pytest

from app.text import collapse_spaces, normalize_for_search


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
