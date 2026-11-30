"""Lista tabelas do FitFinder e conta linhas no PostgreSQL."""

from pathlib import Path
import sys

import psycopg2
from psycopg2 import sql
from dotenv import load_dotenv
import os


ROOT_DIR = Path(__file__).resolve().parent
load_dotenv(ROOT_DIR / ".env")
DATABASE_URL = os.getenv("DATABASE_URL")
TABELAS_FITFINDER = (
    "usuarios",
    "academias",
    "treinos",
    "avaliacoes_fisicas",
    "registros_agua",
    "comentarios",
    "feedback_site",
)


def main():
    if not DATABASE_URL:
        print("Erro: DATABASE_URL não está definida no .env.", file=sys.stderr)
        return 1
    try:
        with psycopg2.connect(DATABASE_URL) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT tablename FROM pg_catalog.pg_tables "
                    "WHERE schemaname = current_schema()"
                )
                existentes = {row[0] for row in cursor.fetchall()}
                print("Tabelas FitFinder no PostgreSQL:")
                for tabela in TABELAS_FITFINDER:
                    if tabela not in existentes:
                        print(f"- {tabela}: não existe (0 registros)")
                        continue
                    cursor.execute(sql.SQL("SELECT COUNT(*) FROM {}").format(sql.Identifier(tabela)))
                    total = cursor.fetchone()[0]
                    print(f"- {tabela}: {total} registro(s)")
                outras = sorted(existentes.difference(TABELAS_FITFINDER))
                if outras:
                    print("Outras tabelas: " + ", ".join(outras))
        return 0
    except psycopg2.Error as error:
        print(f"Erro ao conectar/consultar o PostgreSQL: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
