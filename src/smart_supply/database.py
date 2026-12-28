
import sqlite3
from pathlib import Path

DB_PATH = Path("data/smart_supply.db")

from contextlib import contextmanager


@contextmanager
def get_connection(db_path=None):
    """
    Gerencia conexões com o banco SQLite.

    Permite utilizar o banco principal ou um banco
    específico para testes.
    """

    path = Path(db_path) if db_path is not None else DB_PATH

    if not path.exists():
        raise FileNotFoundError(
            f"Banco de dados não encontrado: {path}"
        )

    connection = sqlite3.connect(str(path))

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        with connection:
            yield connection

    finally:
        connection.close()

def migrate_database(db_path=None):
    """
    Atualiza a estrutura do banco de dados.

    Por padrão, utiliza o banco principal do projeto.
    Também permite executar migrações em bancos de teste.
    """

    path = Path(db_path) if db_path is not None else DB_PATH

    if not path.exists():
        raise FileNotFoundError(
            f"Banco de dados não encontrado: {path}"
        )

    connection = sqlite3.connect(str(path))

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        with connection:

            cursor = connection.execute(
                "PRAGMA table_info(inventory_movements)"
            )

            existing_columns = {
                row[1] for row in cursor.fetchall()
            }

            new_columns = {
                "unit_price": "REAL",
                "lead_time_days": "INTEGER",
                "order_placed_units": "INTEGER"
            }

            for column, data_type in new_columns.items():

                if column not in existing_columns:
                    sql = (
                        "ALTER TABLE inventory_movements "
                        f"ADD COLUMN {column} {data_type}"
                    )

                    connection.execute(sql)
                    print(f"Coluna adicionada: {column}")

            connection.execute("""
                UPDATE inventory_movements
                SET unit_price = (
                    SELECT products.unit_price
                    FROM products
                    WHERE products.sku =
                        inventory_movements.sku
                )
                WHERE unit_price IS NULL
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_movements_date_sku
                ON inventory_movements(date, sku)
            """)

            connection.execute("PRAGMA user_version = 2")

        print("Migração concluída com sucesso!")

    finally:
        connection.close()


if __name__ == "__main__":
    migrate_database()

