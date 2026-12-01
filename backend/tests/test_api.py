"""Testes dos endpoints da API, sobre os 12 recursos de demonstração.

O fixture `client` (conftest.py) cria a aplicação com um banco em memória;
a carga automática da inicialização insere os dados de demonstração.
"""

from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from tests.conftest import make_memory_engine

RESOURCES = "/api/v1/resources"
SEARCH = f"{RESOURCES}/search"
TOTAL_DEMO = 12


def ids(response_json: dict[str, Any]) -> list[int]:
    return [item["id"] for item in response_json["items"]]


def assert_validation_error(response: Any, param: str, message_part: str) -> None:
    """Confere o formato do 422: parâmetro apontado em `loc` e mensagem em português."""
    assert response.status_code == 422
    errors = response.json()["detail"]
    matching = [e for e in errors if e["loc"][-1] == param]
    assert matching, f"nenhum erro para {param!r}: {errors}"
    assert message_part in matching[0]["msg"]
    assert set(matching[0]) == {"loc", "msg", "type"}


# --- GET /api/v1/resources: listagem -------------------------------------------


def test_listagem_padrao_retorna_primeira_pagina_com_metadados(client: TestClient) -> None:
    response = client.get(RESOURCES)
    assert response.status_code == 200
    body = response.json()
    assert len(body["items"]) == 10
    assert {k: body[k] for k in ("total", "page", "page_size", "total_pages")} == {
        "total": TOTAL_DEMO,
        "page": 1,
        "page_size": 10,
        "total_pages": 2,
    }


def test_item_da_listagem_tem_o_formato_publico(client: TestClient) -> None:
    item = client.get(RESOURCES, params={"page_size": 1}).json()["items"][0]
    assert set(item) == {
        "id", "title", "description", "theme", "format", "age_range", "link", "license",
    }  # fmt: skip
    assert set(item["age_range"]) == {"min", "max"}
    assert "search_text" not in item


def test_listagem_em_ordem_alfabetica_de_titulo(client: TestClient) -> None:
    items = client.get(RESOURCES, params={"page_size": 50}).json()["items"]
    titles = [item["title"] for item in items]
    assert titles[0] == "Caminho da água: do rio à torneira"
    assert titles == sorted(titles, key=str.casefold)


def test_filtro_por_tema(client: TestClient) -> None:
    body = client.get(RESOURCES, params={"theme": "agua"}).json()
    assert body["total"] == 3
    assert {item["theme"] for item in body["items"]} == {"agua"}


def test_filtro_por_formato(client: TestClient) -> None:
    body = client.get(RESOURCES, params={"format": "jogo"}).json()
    assert body["total"] == 3
    assert {item["format"] for item in body["items"]} == {"jogo"}


def test_filtros_combinados_exigem_ambos(client: TestClient) -> None:
    body = client.get(RESOURCES, params={"theme": "agua", "format": "video"}).json()
    assert body["total"] == 1
    assert ids(body) == [1]


def test_filtros_combinados_sem_resultado(client: TestClient) -> None:
    response = client.get(RESOURCES, params={"theme": "mudancas_climaticas", "format": "jogo"})
    assert response.status_code == 200
    assert response.json() | {"items": None} == {
        "items": None,
        "total": 0,
        "page": 1,
        "page_size": 10,
        "total_pages": 0,
    }
    assert response.json()["items"] == []


@pytest.mark.parametrize(
    ("params", "param", "message"),
    [
        ({"theme": "politica"}, "theme", "Valores aceitos: 'agua'"),
        ({"format": "VIDEO"}, "format", "Valores aceitos: 'video'"),
    ],
)
def test_filtro_com_valor_invalido_retorna_422(
    client: TestClient, params: dict[str, str], param: str, message: str
) -> None:
    assert_validation_error(client.get(RESOURCES, params=params), param, message)


# --- Paginação -----------------------------------------------------------------


def test_segunda_pagina_traz_o_restante_sem_repetir(client: TestClient) -> None:
    first = ids(client.get(RESOURCES, params={"page": 1}).json())
    second = client.get(RESOURCES, params={"page": 2}).json()
    assert len(second["items"]) == 2
    assert set(first).isdisjoint(ids(second))
    assert len(set(first) | set(ids(second))) == TOTAL_DEMO


def test_pagina_alem_do_fim_retorna_lista_vazia_com_total_real(client: TestClient) -> None:
    response = client.get(RESOURCES, params={"page": 3})
    assert response.status_code == 200
    body = response.json()
    assert body["items"] == []
    assert (body["total"], body["page"], body["total_pages"]) == (TOTAL_DEMO, 3, 2)


def test_paginacao_combinada_com_filtro(client: TestClient) -> None:
    body = client.get(RESOURCES, params={"theme": "agua", "page_size": 2, "page": 2}).json()
    assert (body["total"], body["total_pages"], len(body["items"])) == (3, 2, 1)


@pytest.mark.parametrize("page_size", [1, 50])
def test_page_size_nos_limites_e_aceito(client: TestClient, page_size: int) -> None:
    body = client.get(RESOURCES, params={"page_size": page_size}).json()
    assert len(body["items"]) == min(page_size, TOTAL_DEMO)


@pytest.mark.parametrize(
    ("params", "param", "message"),
    [
        ({"page": 0}, "page", "maior ou igual a 1"),
        ({"page": -1}, "page", "maior ou igual a 1"),
        ({"page": "abc"}, "page", "número inteiro"),
        ({"page": "1.5"}, "page", "número inteiro"),
        ({"page_size": 0}, "page_size", "maior ou igual a 1"),
        ({"page_size": 51}, "page_size", "menor ou igual a 50"),
        ({"page_size": "dez"}, "page_size", "número inteiro"),
    ],
)
def test_paginacao_invalida_retorna_422(
    client: TestClient, params: dict[str, Any], param: str, message: str
) -> None:
    assert_validation_error(client.get(RESOURCES, params=params), param, message)


def test_varios_parametros_invalidos_sao_todos_informados(client: TestClient) -> None:
    response = client.get(RESOURCES, params={"page": 0, "page_size": 99, "theme": "x"})
    assert response.status_code == 422
    assert {e["loc"][-1] for e in response.json()["detail"]} == {"page", "page_size", "theme"}


def test_parametros_desconhecidos_sao_ignorados(client: TestClient) -> None:
    normal = client.get(RESOURCES).json()
    with_unknown = client.get(RESOURCES, params={"tema": "agua", "foo": "bar"}).json()
    assert with_unknown == normal


# --- GET /api/v1/resources/{id}: detalhe ---------------------------------------


def test_detalhe_de_recurso_existente(client: TestClient) -> None:
    response = client.get(f"{RESOURCES}/1")
    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "title": "Caminho da água: do rio à torneira",
        "description": (
            "Vídeo curto que acompanha o percurso da água desde a captação no rio até "
            "a chegada às casas, passando pelo tratamento e pela distribuição."
        ),
        "theme": "agua",
        "format": "video",
        "age_range": {"min": 10, "max": 14},
        "link": "https://example.org/demo/recursos/caminho-da-agua",
        "license": "Recurso fictício de demonstração — sem licença de uso",
    }


def test_detalhe_de_recurso_inexistente_retorna_404(client: TestClient) -> None:
    response = client.get(f"{RESOURCES}/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Recurso não encontrado."}


@pytest.mark.parametrize(
    ("resource_id", "message"),
    [("0", "maior ou igual a 1"), ("-5", "maior ou igual a 1"), ("abc", "número inteiro")],
)
def test_detalhe_com_id_invalido_retorna_422(
    client: TestClient, resource_id: str, message: str
) -> None:
    assert_validation_error(client.get(f"{RESOURCES}/{resource_id}"), "resource_id", message)


# --- GET /api/v1/resources/search: busca -----------------------------------------


@pytest.mark.parametrize("q", ["agua", "ÁGUA", "Água", "  agua  "])
def test_busca_ignora_acentos_maiusculas_e_espacos(client: TestClient, q: str) -> None:
    body = client.get(SEARCH, params={"q": q}).json()
    # 1, 2 e 3 têm "água" no título; 10 cita "a água" na descrição.
    assert sorted(ids(body)) == [1, 2, 3, 10]


def test_busca_considera_titulo_e_descricao(client: TestClient) -> None:
    only_in_description = client.get(SEARCH, params={"q": "fotovoltaicos"}).json()
    assert ids(only_in_description) == [4]
    only_in_title = client.get(SEARCH, params={"q": "detetives"}).json()
    assert ids(only_in_title) == [2]


@pytest.mark.parametrize("q", ["energia solar", "solar energia", "SOLAR, energia!"])
def test_busca_exige_todas_as_palavras_em_qualquer_ordem(client: TestClient, q: str) -> None:
    assert ids(client.get(SEARCH, params={"q": q}).json()) == [4]


def test_busca_aceita_palavras_em_campos_diferentes(client: TestClient) -> None:
    # "quiz" só está no título e "renováveis" só na descrição do recurso 5.
    assert ids(client.get(SEARCH, params={"q": "quiz renovaveis"}).json()) == [5]


def test_busca_por_trecho_de_palavra(client: TestClient) -> None:
    assert ids(client.get(SEARCH, params={"q": "recicla"}).json()) == [7]


def test_busca_sem_resultados_retorna_200_vazio(client: TestClient) -> None:
    response = client.get(SEARCH, params={"q": "astronomia"})
    assert response.status_code == 200
    assert response.json()["items"] == []
    assert response.json()["total"] == 0


def test_busca_trata_curingas_do_like_literalmente(client: TestClient) -> None:
    # Sem escape, "agu_" casaria com "agua" ("_" = qualquer caractere).
    assert client.get(SEARCH, params={"q": "agu_"}).json()["total"] == 0


def test_busca_combinada_com_filtros(client: TestClient) -> None:
    body = client.get(SEARCH, params={"q": "agua", "format": "jogo"}).json()
    assert ids(body) == [2]
    body = client.get(SEARCH, params={"q": "agua", "theme": "mudancas_climaticas"}).json()
    assert ids(body) == [10]


def test_busca_paginada(client: TestClient) -> None:
    body = client.get(SEARCH, params={"q": "agua", "page_size": 3, "page": 2}).json()
    assert (body["total"], body["total_pages"], len(body["items"])) == (4, 2, 1)


def test_busca_sem_parametro_q_retorna_422(client: TestClient) -> None:
    assert_validation_error(client.get(SEARCH), "q", "obrigatório")


@pytest.mark.parametrize(
    ("q", "message"),
    [
        ("", "entre 2 e 100 caracteres"),
        ("   ", "entre 2 e 100 caracteres"),
        ("a", "entre 2 e 100 caracteres"),
        ("  a  ", "entre 2 e 100 caracteres"),
        ("a" * 101, "entre 2 e 100 caracteres"),
        ("!!", "ao menos uma letra ou um número"),
        ("%%", "ao menos uma letra ou um número"),
    ],
)
def test_busca_com_termo_invalido_retorna_422(client: TestClient, q: str, message: str) -> None:
    assert_validation_error(client.get(SEARCH, params={"q": q}), "q", message)


@pytest.mark.parametrize("q", ["ab", "a" * 100, "  " + "a" * 100 + "  "])
def test_busca_aceita_termo_nos_limites(client: TestClient, q: str) -> None:
    assert client.get(SEARCH, params={"q": q}).status_code == 200


def test_rota_de_busca_nao_e_confundida_com_id(client: TestClient) -> None:
    # Se /{resource_id} viesse antes de /search, "search" seria lido como id (422).
    response = client.get(SEARCH, params={"q": "agua"})
    assert response.status_code == 200
    assert "items" in response.json()


# --- Erros gerais ------------------------------------------------------------------


def test_endereco_inexistente_retorna_404_em_portugues(client: TestClient) -> None:
    response = client.get("/api/v1/nada")
    assert response.status_code == 404
    assert response.json() == {"detail": "Endereço não encontrado."}


def test_metodo_nao_permitido_retorna_405_em_portugues(client: TestClient) -> None:
    response = client.post(RESOURCES)
    assert response.status_code == 405
    assert response.json() == {"detail": "Método não permitido para este endereço."}
    assert response.headers["allow"] == "GET"


def test_erro_inesperado_retorna_500_sem_detalhes_internos() -> None:
    engine = make_memory_engine()
    app = create_app(engine)

    @app.get("/_falha")
    def falha() -> None:
        raise RuntimeError("segredo interno: senha=123")

    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.get("/_falha")
    engine.dispose()

    assert response.status_code == 500
    assert response.json() == {"detail": "Erro interno do servidor. Tente novamente mais tarde."}
    assert "segredo" not in response.text
    assert "Traceback" not in response.text


# --- Documentação OpenAPI -----------------------------------------------------------


def test_openapi_documenta_rotas_parametros_e_respostas(client: TestClient) -> None:
    spec = client.get("/openapi.json").json()
    paths = spec["paths"]
    assert set(paths) == {RESOURCES, SEARCH, f"{RESOURCES}/{{resource_id}}"}

    assert [op["get"]["operationId"] for op in paths.values()] == [
        "list_resources", "search_resources", "get_resource",
    ]  # fmt: skip

    list_op = paths[RESOURCES]["get"]
    assert list_op["tags"] == ["Recursos"]
    assert {p["name"] for p in list_op["parameters"]} == {"theme", "format", "page", "page_size"}
    assert all(p.get("description") for p in list_op["parameters"])
    assert {"200", "422", "500"} <= set(list_op["responses"])

    search_params = {p["name"]: p for p in paths[SEARCH]["get"]["parameters"]}
    assert search_params["q"]["required"] is True

    detail_responses = paths[f"{RESOURCES}/{{resource_id}}"]["get"]["responses"]
    assert detail_responses["404"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/ErrorResponse"
    }
    assert detail_responses["422"]["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/ValidationErrorResponse"
    }

    theme_schema = spec["components"]["schemas"]["Theme"]
    assert theme_schema["enum"] == [
        "agua", "energia", "residuos", "biodiversidade", "mudancas_climaticas",
        "consumo_consciente",
    ]  # fmt: skip


# --- Valores numéricos fora do alcance do banco (regressão) ------------------------
# O SQLite guarda inteiros de até 64 bits. Antes da correção, esses valores
# chegavam ao banco e causavam OverflowError (HTTP 500).

HUGE = "99999999999999999999"  # maior que o maior inteiro de 64 bits
INT64_MAX = str(2**63 - 1)


@pytest.mark.parametrize(
    ("url", "params"),
    [
        (RESOURCES, {"page": HUGE}),
        (RESOURCES, {"page": INT64_MAX, "page_size": 50}),  # o deslocamento estoura
        (SEARCH, {"q": "agua", "page": HUGE}),
    ],
)
def test_pagina_enorme_retorna_lista_vazia_e_nao_500(
    client: TestClient, url: str, params: dict[str, str]
) -> None:
    response = client.get(url, params=params)
    assert response.status_code == 200
    body = response.json()
    assert body["items"] == []
    assert body["page"] == int(params["page"])
    assert body["total"] > 0


@pytest.mark.parametrize("resource_id", [HUGE, INT64_MAX])
def test_id_enorme_retorna_404_e_nao_500(client: TestClient, resource_id: str) -> None:
    response = client.get(f"{RESOURCES}/{resource_id}")
    assert response.status_code == 404
    assert response.json() == {"detail": "Recurso não encontrado."}
