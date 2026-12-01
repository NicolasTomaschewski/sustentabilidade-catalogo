"""Carga dos dados de demonstração (definidos em seed_data.json).

Há dois caminhos de carga, ambos idempotentes (nunca duplicam registros):

1. Automático, na inicialização da API (`seed_if_empty`): insere os dados
   somente se a tabela estiver vazia. Reiniciar a API não altera nada.

2. Manual, para desenvolvimento e manutenção (`seed`), executado com:

       python -m app.seed

   Sincroniza o banco com o arquivo: cada recurso é identificado pelo `id`;
   se ainda não existe, é inserido; se já existe, seus campos são atualizados
   com os valores do arquivo. Recursos que existam no banco mas não no
   arquivo são mantidos.
"""

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.config import DATABASE_URL
from app.database import init_db, make_engine, make_session_factory
from app.models import Format, Resource, Theme

SEED_FILE = Path(__file__).with_name("seed_data.json")


@dataclass(frozen=True)
class SeedResult:
    created: int
    updated: int
    unchanged: int


def load_seed_data(path: Path = SEED_FILE) -> list[dict[str, Any]]:
    """Lê o arquivo de carga e converte tema e formato para os enums.

    Um tema ou formato inválido gera ValueError aqui, antes de tocar no banco.
    """
    with path.open(encoding="utf-8") as file:
        records = json.load(file)["resources"]
    return [
        {**record, "theme": Theme(record["theme"]), "format": Format(record["format"])}
        for record in records
    ]


def seed(session: Session, records: list[dict[str, Any]]) -> SeedResult:
    """Insere ou atualiza os recursos pelo id, em uma única transação."""
    created = updated = unchanged = 0

    for data in records:
        existing = session.get(Resource, data["id"])
        if existing is None:
            session.add(Resource(**data))
            created += 1
            continue

        for field, value in data.items():
            setattr(existing, field, value)
        # is_modified indica se algum valor realmente mudou em relação ao banco.
        if session.is_modified(existing):
            updated += 1
        else:
            unchanged += 1

    # Tudo ou nada: se algum registro violar uma restrição, nada é gravado.
    session.commit()
    return SeedResult(created=created, updated=updated, unchanged=unchanged)


def count_resources(session: Session) -> int:
    return session.scalar(select(func.count()).select_from(Resource)) or 0


def seed_if_empty(session: Session) -> SeedResult | None:
    """Carrega os dados de demonstração somente se não houver nenhum recurso.

    Retorna o resultado da carga, ou None se o banco já tinha dados.
    """
    if count_resources(session) > 0:
        return None
    return seed(session, load_seed_data())


def main() -> None:
    engine = make_engine(DATABASE_URL)
    init_db(engine)
    with make_session_factory(engine)() as session:
        result = seed(session, load_seed_data())
        total = count_resources(session)
    engine.dispose()
    print(
        f"Carga concluída: {result.created} inseridos, {result.updated} atualizados, "
        f"{result.unchanged} sem alteração. Total no banco: {total}."
    )


if __name__ == "__main__":
    main()
