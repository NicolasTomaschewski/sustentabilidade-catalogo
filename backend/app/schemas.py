"""Schemas Pydantic: o contrato público da API (formato das respostas).

São separados do modelo SQLAlchemy (models.py) para que a API exponha apenas o
que deve expor: por exemplo, `age_min`/`age_max` viram o objeto `age_range`, e
a coluna interna `search_text` não aparece.
"""

import math
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field

from app.models import AGE_MAX_LIMIT, AGE_MIN_LIMIT, Format, Resource, Theme
from app.text import collapse_spaces, extract_search_terms

# --- Regras de paginação e busca (decisões K e I) ---------------------------

DEFAULT_PAGE_SIZE = 10
MAX_PAGE_SIZE = 50
SEARCH_MIN_LENGTH = 2
SEARCH_MAX_LENGTH = 100


def validate_search_query(value: str) -> str:
    """Normaliza e valida o termo de busca.

    1. Remove espaços nas extremidades e reduz espaços repetidos a um só.
    2. Exige de 2 a 100 caracteres após essa normalização.
    3. Exige ao menos uma palavra (letra ou número): "!!" é rejeitado.

    Um ValueError aqui vira uma resposta HTTP 422 com a mensagem abaixo.
    """
    query = collapse_spaces(value)
    if not SEARCH_MIN_LENGTH <= len(query) <= SEARCH_MAX_LENGTH:
        raise ValueError(
            f"O termo de busca deve ter entre {SEARCH_MIN_LENGTH} e {SEARCH_MAX_LENGTH} "
            "caracteres, desconsiderando espaços nas extremidades."
        )
    if not extract_search_terms(query):
        raise ValueError("O termo de busca deve conter ao menos uma letra ou um número.")
    return query


SearchQuery = Annotated[str, AfterValidator(validate_search_query)]


# --- Respostas ---------------------------------------------------------------


class AgeRange(BaseModel):
    """Faixa etária recomendada, em anos, inclusiva nas duas pontas."""

    min: int = Field(ge=AGE_MIN_LIMIT, le=AGE_MAX_LIMIT, examples=[10])
    max: int = Field(ge=AGE_MIN_LIMIT, le=AGE_MAX_LIMIT, examples=[14])


class ResourceOut(BaseModel):
    """Recurso educacional, como retornado pela API."""

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "id": 1,
                    "title": "Caminho da água: do rio à torneira",
                    "description": "Vídeo curto que acompanha o percurso da água...",
                    "theme": "agua",
                    "format": "video",
                    "age_range": {"min": 10, "max": 14},
                    "link": "https://example.org/demo/recursos/caminho-da-agua",
                    "license": "Recurso fictício de demonstração — sem licença de uso",
                }
            ]
        }
    )

    id: int = Field(description="Identificador estável do recurso.")
    title: str = Field(description="Título do recurso.")
    description: str = Field(description="Descrição do recurso.")
    theme: Theme = Field(description="Tema de sustentabilidade.")
    format: Format = Field(description="Formato do recurso.")
    age_range: AgeRange = Field(description="Faixa etária recomendada.")
    link: str = Field(description="Endereço (URL http ou https) do recurso.")
    license: str = Field(description="Licença de uso do recurso.")

    @classmethod
    def from_model(cls, resource: Resource) -> "ResourceOut":
        """Converte o modelo do banco no formato público da API."""
        return cls(
            id=resource.id,
            title=resource.title,
            description=resource.description,
            theme=resource.theme,
            format=resource.format,
            age_range=AgeRange(min=resource.age_min, max=resource.age_max),
            link=resource.link,
            license=resource.license,
        )


class ResourcePage(BaseModel):
    """Uma página de resultados, com os metadados de paginação."""

    items: list[ResourceOut] = Field(description="Recursos desta página.")
    total: int = Field(description="Total de recursos que atendem aos critérios.", examples=[12])
    page: int = Field(description="Número da página atual (a partir de 1).", examples=[1])
    page_size: int = Field(description="Quantidade máxima de itens por página.", examples=[10])
    total_pages: int = Field(
        description="Total de páginas. É 0 quando não há resultados.", examples=[2]
    )

    @classmethod
    def build(
        cls, resources: list[Resource], total: int, page: int, page_size: int
    ) -> "ResourcePage":
        return cls(
            items=[ResourceOut.from_model(resource) for resource in resources],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=math.ceil(total / page_size),
        )


# --- Erros (decisão L) ----------------------------------------------------------


class ErrorResponse(BaseModel):
    """Erro simples, usado em 404, 405 e 500."""

    detail: str = Field(examples=["Recurso não encontrado."])


class ValidationErrorItem(BaseModel):
    """Um problema de validação em um parâmetro."""

    loc: list[str | int] = Field(
        description="Onde está o problema: origem e nome do parâmetro.",
        examples=[["query", "page_size"]],
    )
    msg: str = Field(
        description="Mensagem em português.", examples=["Deve ser menor ou igual a 50."]
    )
    type: str = Field(description="Código do tipo de erro.", examples=["less_than_equal"])


class ValidationErrorResponse(BaseModel):
    """Erro de validação (HTTP 422), com um item por parâmetro inválido."""

    detail: list[ValidationErrorItem]
