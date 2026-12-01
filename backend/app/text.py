"""Funções de normalização de texto usadas na persistência e na busca."""

import re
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


def extract_search_terms(value: str) -> list[str]:
    """Divide o texto de busca em palavras normalizadas, sem repetição.

    Considera palavra qualquer sequência de letras, dígitos ou "_"; pontuação
    e espaços separam palavras. Exemplo: "Energia, SOLAR!" -> ["energia", "solar"].
    """
    words = re.findall(r"\w+", normalize_for_search(value))
    return list(dict.fromkeys(words))  # remove repetidas mantendo a ordem


def escape_like(value: str) -> str:
    """Escapa os curingas do LIKE ("%" e "_") e o próprio caractere de escape,
    para que sejam procurados literalmente. Usar com ESCAPE '\\'."""
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
