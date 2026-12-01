"""Rotas de recursos educacionais: listagem, busca e detalhe.

Cada rota apenas recebe parâmetros já validados pelo FastAPI, chama a camada
de dados (crud.py) e converte o resultado para os schemas de resposta.
"""

from dataclasses import dataclass
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.models import Format, Theme
from app.schemas import (
    DEFAULT_PAGE_SIZE,
    MAX_PAGE_SIZE,
    SEARCH_MAX_LENGTH,
    SEARCH_MIN_LENGTH,
    ErrorResponse,
    ResourceOut,
    ResourcePage,
    SearchQuery,
    ValidationErrorResponse,
)

router = APIRouter(
    prefix="/api/v1/resources",
    tags=["Recursos"],
    responses={
        status.HTTP_422_UNPROCESSABLE_CONTENT: {
            "model": ValidationErrorResponse,
            "description": "Parâmetro inválido.",
        },
        status.HTTP_500_INTERNAL_SERVER_ERROR: {
            "model": ErrorResponse,
            "description": "Erro interno do servidor.",
        },
    },
)

DbSession = Annotated[Session, Depends(get_db)]


# --- Parâmetros compartilhados pela listagem e pela busca --------------------


@dataclass(frozen=True)
class Filters:
    theme: Theme | None
    resource_format: Format | None


def filter_params(
    theme: Annotated[Theme | None, Query(description="Filtra pelo tema.")] = None,
    # O parâmetro público se chama `format`; internamente usamos outro nome
    # para não esconder a função embutida format() do Python.
    resource_format: Annotated[
        Format | None, Query(alias="format", description="Filtra pelo formato.")
    ] = None,
) -> Filters:
    return Filters(theme=theme, resource_format=resource_format)


@dataclass(frozen=True)
class Pagination:
    page: int
    page_size: int


def pagination_params(
    page: Annotated[int, Query(ge=1, description="Número da página, a partir de 1.")] = 1,
    page_size: Annotated[
        int,
        Query(
            ge=1,
            le=MAX_PAGE_SIZE,
            description=f"Itens por página, de 1 a {MAX_PAGE_SIZE}.",
        ),
    ] = DEFAULT_PAGE_SIZE,
) -> Pagination:
    return Pagination(page=page, page_size=page_size)


FiltersDep = Annotated[Filters, Depends(filter_params)]
PaginationDep = Annotated[Pagination, Depends(pagination_params)]


# --- Rotas --------------------------------------------------------------------


@router.get(
    "",
    summary="Listar recursos",
    response_model=ResourcePage,
)
def list_resources(db: DbSession, filters: FiltersDep, pagination: PaginationDep) -> ResourcePage:
    """Lista os recursos em ordem alfabética de título, com paginação.

    - `theme` e `format` são opcionais e podem ser combinados (o recurso precisa
      atender a ambos).
    - Uma página além da última retorna `items` vazio, com o `total` real.
    """
    items, total = crud.list_resources(
        db,
        theme=filters.theme,
        resource_format=filters.resource_format,
        page=pagination.page,
        page_size=pagination.page_size,
    )
    return ResourcePage.build(items, total, pagination.page, pagination.page_size)


@router.get(
    "/search",
    summary="Buscar recursos por palavra-chave",
    response_model=ResourcePage,
)
def search_resources(
    db: DbSession,
    q: Annotated[
        SearchQuery,
        Query(
            description=(
                f"Termo de busca, de {SEARCH_MIN_LENGTH} a {SEARCH_MAX_LENGTH} caracteres "
                "(espaços nas extremidades são desconsiderados), com ao menos uma letra "
                "ou número."
            ),
            examples=["energia solar"],
        ),
    ],
    filters: FiltersDep,
    pagination: PaginationDep,
) -> ResourcePage:
    """Busca recursos pelo título e pela descrição.

    - **Todas** as palavras do termo precisam aparecer no título ou na descrição,
      em qualquer ordem e em qualquer um dos dois campos.
    - Não diferencia maiúsculas, minúsculas nem acentos (`agua` encontra `Água`).
    - Cada palavra é procurada como trecho: `recicla` encontra `reciclagem`.
    - Termo ausente, vazio, só com espaços, curto demais, longo demais ou sem
      letras/números retorna **422**.
    - Aceita os mesmos filtros e a mesma paginação da listagem.
    """
    items, total = crud.search_resources(
        db,
        query=q,
        theme=filters.theme,
        resource_format=filters.resource_format,
        page=pagination.page,
        page_size=pagination.page_size,
    )
    return ResourcePage.build(items, total, pagination.page, pagination.page_size)


@router.get(
    "/{resource_id}",
    summary="Consultar um recurso",
    response_model=ResourceOut,
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ErrorResponse,
            "description": "Recurso não encontrado.",
        }
    },
)
def get_resource(
    db: DbSession,
    resource_id: Annotated[int, Path(ge=1, description="Identificador do recurso.")],
) -> ResourceOut:
    """Retorna os detalhes de um recurso. Responde **404** se o id não existir."""
    resource = crud.get_resource(db, resource_id)
    if resource is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail="Recurso não encontrado.")
    return ResourceOut.from_model(resource)
