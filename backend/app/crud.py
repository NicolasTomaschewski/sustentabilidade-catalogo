"""Acesso aos dados: as consultas do catálogo.

As rotas não montam SQL; elas chamam estas funções, que recebem valores já
validados e devolvem modelos do banco. Isso mantém as regras de consulta
(filtros, busca, ordenação e paginação) num só lugar e fáceis de testar.
"""

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models import Format, Resource, Theme
from app.text import escape_like, extract_search_terms

# Maior inteiro que o SQLite armazena (64 bits com sinal). Valores acima disso
# não podem ser enviados ao banco (causariam OverflowError).
SQLITE_MAX_INTEGER = 2**63 - 1


def _filtered(theme: Theme | None, resource_format: Format | None) -> Select[tuple[Resource]]:
    """Consulta base com os filtros informados (combinados com E)."""
    statement = select(Resource)
    if theme is not None:
        statement = statement.where(Resource.theme == theme)
    if resource_format is not None:
        statement = statement.where(Resource.format == resource_format)
    return statement


def _paginate(
    session: Session, statement: Select[tuple[Resource]], page: int, page_size: int
) -> tuple[list[Resource], int]:
    """Executa a consulta paginada e devolve (itens da página, total)."""
    total = session.scalar(select(func.count()).select_from(statement.subquery())) or 0
    offset = (page - 1) * page_size
    if offset >= total:
        # Página além da última: não há o que buscar. Evita também enviar ao
        # banco um deslocamento maior do que ele suporta (página enorme).
        return [], total
    items = session.scalars(
        # Ordem determinística, essencial para a paginação não repetir nem pular
        # itens: alfabética pelo título, sem diferenciar acentos e maiúsculas
        # (search_text começa pelo título normalizado), com o id como desempate.
        statement.order_by(Resource.search_text, Resource.id).offset(offset).limit(page_size)
    ).all()
    return list(items), total


def list_resources(
    session: Session,
    *,
    theme: Theme | None,
    resource_format: Format | None,
    page: int,
    page_size: int,
) -> tuple[list[Resource], int]:
    """Lista recursos, com filtros opcionais por tema e formato."""
    return _paginate(session, _filtered(theme, resource_format), page, page_size)


def search_resources(
    session: Session,
    *,
    query: str,
    theme: Theme | None,
    resource_format: Format | None,
    page: int,
    page_size: int,
) -> tuple[list[Resource], int]:
    """Busca recursos em que TODAS as palavras do termo aparecem no título ou na
    descrição, em qualquer ordem, sem diferenciar acentos e maiúsculas.

    Cada palavra vira uma condição `search_text LIKE '%palavra%'`; as condições
    são combinadas com E. A busca é por trecho: "recicla" encontra "reciclagem".
    """
    statement = _filtered(theme, resource_format)
    for term in extract_search_terms(query):
        statement = statement.where(
            Resource.search_text.like(f"%{escape_like(term)}%", escape="\\")
        )
    return _paginate(session, statement, page, page_size)


def get_resource(session: Session, resource_id: int) -> Resource | None:
    """Devolve o recurso com o id informado, ou None se não existir."""
    if resource_id > SQLITE_MAX_INTEGER:
        return None  # nenhum registro pode ter um id fora do alcance do banco
    return session.get(Resource, resource_id)
