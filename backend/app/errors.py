"""Tratamento centralizado de erros da API (decisão L).

Formatos de resposta:
- 404, 405 e 500: {"detail": "mensagem em português"}
- 422 (validação): {"detail": [{"loc": [...], "msg": "...", "type": "..."}]}
  Mesma estrutura do FastAPI, com a mensagem traduzida para português.

Erros inesperados (500) nunca expõem stack trace ou detalhes internos ao
cliente: o detalhe completo vai apenas para o log do servidor.
"""

import logging
from collections.abc import Callable
from http import HTTPStatus
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger("uvicorn.error")

# Mensagens em português para os erros HTTP gerados pelo próprio framework
# (por exemplo, endereço inexistente). Erros levantados pelas rotas já trazem
# a sua própria mensagem em português e são mantidos como estão.
HTTP_MESSAGES = {
    404: "Endereço não encontrado.",
    405: "Método não permitido para este endereço.",
}

# Tradução das mensagens de validação do Pydantic, por tipo de erro.
# Cada função recebe o "ctx" do erro (limites, valores esperados etc.).
VALIDATION_MESSAGES: dict[str, Callable[[dict[str, Any]], str]] = {
    "missing": lambda ctx: "Parâmetro obrigatório.",
    "int_parsing": lambda ctx: "Deve ser um número inteiro.",
    "greater_than_equal": lambda ctx: f"Deve ser maior ou igual a {ctx['ge']}.",
    "less_than_equal": lambda ctx: f"Deve ser menor ou igual a {ctx['le']}.",
    "enum": lambda ctx: (
        "Valor inválido. Valores aceitos: " + ctx["expected"].replace(" or ", " ou ") + "."
    ),
    # Erros das nossas próprias validações (ValueError), já escritos em português.
    "value_error": lambda ctx: str(ctx["error"]),
}


def translate_validation_error(error: dict[str, Any]) -> dict[str, Any]:
    """Converte um erro do Pydantic para o formato público, em português.

    Tipos de erro sem tradução mantêm a mensagem original, para não perder
    a informação.
    """
    translate = VALIDATION_MESSAGES.get(error["type"])
    message = translate(error.get("ctx", {})) if translate else error["msg"]
    return {"loc": list(error["loc"]), "msg": message, "type": error["type"]}


async def validation_error_handler(_request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, RequestValidationError)
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": [translate_validation_error(e) for e in exc.errors()]},
    )


async def http_error_handler(_request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, StarletteHTTPException)
    detail = exc.detail
    # A mensagem padrão do framework é a frase HTTP em inglês ("Not Found").
    if detail == HTTPStatus(exc.status_code).phrase:
        detail = HTTP_MESSAGES.get(exc.status_code, detail)
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": detail},
        headers=exc.headers,  # preserva, por exemplo, o cabeçalho Allow do 405
    )


async def unexpected_error_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Erro inesperado em %s %s", request.method, request.url.path, exc_info=exc)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Erro interno do servidor. Tente novamente mais tarde."},
    )


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(StarletteHTTPException, http_error_handler)
    app.add_exception_handler(Exception, unexpected_error_handler)
