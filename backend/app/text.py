"""Funções de normalização de texto usadas na persistência e na busca."""

import unicodedata


def collapse_spaces(value: str) -> str:
    """Remove espaços nas pontas e reduz sequências de espaços a um só."""
    return " ".join(value.split())


def normalize_for_search(value: str) -> str:
    """Converte o texto para a forma usada na busca.

    Minúsculas, sem acentos e com espaços normalizados, para que "Água"
    e "agua" sejam equivalentes. Exemplo: "  Energia  Solar " -> "energia solar".
    """
    # NFKD separa a letra do acento ("á" -> "a" + acento combinante);
    # em seguida descartamos os caracteres combinantes (os acentos).
    decomposed = unicodedata.normalize("NFKD", value)
    without_accents = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return collapse_spaces(without_accents.casefold())
