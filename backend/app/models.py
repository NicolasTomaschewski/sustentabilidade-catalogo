"""Modelo de dados do catálogo: a entidade Resource (recurso educacional).

As regras de integridade essenciais ficam no próprio banco (NOT NULL, UNIQUE e
CHECK), de modo que nenhum caminho de escrita (API, script de carga ou SQL
manual) consiga gravar um registro inválido. A validação detalhada da entrada
da API (formato de URL, tamanhos, mensagens de erro) ficará nos schemas Pydantic.
"""

from enum import StrEnum

from sqlalchemy import CheckConstraint, Enum, Integer, String, Text, event
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base
from app.text import normalize_for_search


class Theme(StrEnum):
    """Temas de sustentabilidade aceitos. O valor (ASCII, estável) é o que a API
    usa e o banco grava; os rótulos em português ficam na interface."""

    AGUA = "agua"
    ENERGIA = "energia"
    RESIDUOS = "residuos"
    BIODIVERSIDADE = "biodiversidade"
    MUDANCAS_CLIMATICAS = "mudancas_climaticas"
    CONSUMO_CONSCIENTE = "consumo_consciente"


class Format(StrEnum):
    """Formatos de recurso aceitos."""

    VIDEO = "video"
    JOGO = "jogo"
    TEXTO = "texto"
    PODCAST = "podcast"
    INFOGRAFICO = "infografico"


def _enum_column(enum_cls: type[StrEnum], constraint_name: str) -> Enum:
    """Tipo Enum gravado como texto (VARCHAR) com CHECK no banco.

    - native_enum=False: SQLite não tem tipo ENUM; grava como VARCHAR.
    - create_constraint=True: gera CHECK (coluna IN (...)) na tabela.
    - values_callable: grava o *valor* ("agua"), não o nome do membro ("AGUA").
    """
    return Enum(
        enum_cls,
        name=constraint_name,  # nome do CHECK gerado
        native_enum=False,
        create_constraint=True,
        validate_strings=True,
        length=30,
        values_callable=lambda members: [member.value for member in members],
    )


# Limites de tamanho dos campos de texto (em caracteres). São garantidos por
# CHECK no banco, porque o SQLite NÃO aplica o tamanho declarado em VARCHAR(n).
# Os schemas da API reutilizam estas constantes.
TITLE_MAX_LENGTH = 200
DESCRIPTION_MAX_LENGTH = 2000
LINK_MAX_LENGTH = 2048
LICENSE_MAX_LENGTH = 200

# Limites de idade da faixa etária recomendada. O máximo de 99 é uma decisão de
# modelagem para impedir valores absurdos, não uma exigência do enunciado.
AGE_MIN_LIMIT = 0
AGE_MAX_LIMIT = 99


class Resource(Base):
    """Recurso educacional sobre sustentabilidade."""

    __tablename__ = "resources"

    # Identificador estável: inteiro definido explicitamente nos dados de carga,
    # para que o mesmo recurso tenha sempre o mesmo id (e a mesma URL na interface).
    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    title: Mapped[str] = mapped_column(String(TITLE_MAX_LENGTH), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    # Indexados porque são os campos usados nos filtros da listagem.
    theme: Mapped[Theme] = mapped_column(
        _enum_column(Theme, "ck_resources_theme_valid"), index=True
    )
    format: Mapped[Format] = mapped_column(
        _enum_column(Format, "ck_resources_format_valid"), index=True
    )

    # Faixa etária recomendada, em anos, inclusiva nas duas pontas (ex.: 10 a 14).
    # Duas colunas inteiras em vez de um texto como "10-14": é inequívoco,
    # validável no banco e permite filtrar por idade no futuro.
    age_min: Mapped[int] = mapped_column(Integer, nullable=False)
    age_max: Mapped[int] = mapped_column(Integer, nullable=False)

    # UNIQUE: o mesmo endereço não deve ser cadastrado duas vezes no catálogo.
    link: Mapped[str] = mapped_column(String(LINK_MAX_LENGTH), nullable=False, unique=True)
    license: Mapped[str] = mapped_column(String(LICENSE_MAX_LENGTH), nullable=False)

    # Coluna derivada (não exposta pela API): título + descrição normalizados
    # (minúsculas, sem acentos). Preenchida automaticamente pelos eventos abaixo
    # e usada pela busca por palavra-chave.
    search_text: Mapped[str] = mapped_column(Text, nullable=False, default="")

    __table_args__ = (
        # Campos de texto: não podem ficar em branco nem passar do tamanho máximo.
        CheckConstraint(
            f"length(trim(title)) > 0 AND length(title) <= {TITLE_MAX_LENGTH}",
            name="ck_resources_title_length",
        ),
        CheckConstraint(
            f"length(trim(description)) > 0 AND length(description) <= {DESCRIPTION_MAX_LENGTH}",
            name="ck_resources_description_length",
        ),
        CheckConstraint(
            f"length(trim(license)) > 0 AND length(license) <= {LICENSE_MAX_LENGTH}",
            name="ck_resources_license_length",
        ),
        CheckConstraint(
            "(link LIKE 'http://%' OR link LIKE 'https://%') "
            f"AND length(link) <= {LINK_MAX_LENGTH}",
            name="ck_resources_link_format",
        ),
        CheckConstraint(
            f"age_min >= {AGE_MIN_LIMIT} AND age_max <= {AGE_MAX_LIMIT} AND age_min <= age_max",
            name="ck_resources_age_range",
        ),
    )

    def __repr__(self) -> str:
        return f"Resource(id={self.id!r}, title={self.title!r})"


def build_search_text(title: str, description: str) -> str:
    """Texto pesquisável a partir do título e da descrição."""
    return normalize_for_search(f"{title} {description}")


@event.listens_for(Resource, "before_insert")
@event.listens_for(Resource, "before_update")
def _fill_search_text(_mapper, _connection, target: Resource) -> None:
    """Recalcula search_text sempre que um recurso é inserido ou alterado,
    evitando que a coluna derivada fique desatualizada."""
    target.search_text = build_search_text(target.title, target.description)
