"""Configuração da aplicação lida de variáveis de ambiente.

Todas as variáveis têm valor padrão, então a API roda sem nenhum arquivo .env.
"""

import os
from pathlib import Path

# Diretório backend/ (pai do pacote app/).
BACKEND_DIR = Path(__file__).resolve().parent.parent

# URL de conexão do SQLAlchemy. Padrão: arquivo SQLite em backend/catalogo.db.
DATABASE_URL: str = os.environ.get("DATABASE_URL", f"sqlite:///{BACKEND_DIR / 'catalogo.db'}")
