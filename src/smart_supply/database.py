
import sqlite3
from pathlib import Path
from contextlib import contextmanager


# Caminho absoluto baseado na raiz do projeto.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "data" / "smart_supply.db"


def resolve_db_path(db_path=None):
    """Retorna o caminho do banco principal ou de um banco de teste."""
    if db_path is None:
        return DB_PATH

    return Path(db_path)


@contextmanager
def get_connection(db_path=None):
    """
    Gerencia conexões SQLite.

    Confirma transações em caso de sucesso e faz rollback
    quando ocorre uma exceção.
    """

    path = resolve_db_path(db_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Banco de dados não encontrado: {path}. "
            "Execute create_tables() primeiro."
        )

    connection = sqlite3.connect(str(path))

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        with connection:
            yield connection

    finally:
        connection.close()


def create_tables(db_path=None):
    """
    Cria as tabelas principais do Smart Supply AI.

    Pode ser executada mais de uma vez sem duplicar tabelas.
    """

    path = resolve_db_path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(str(path))

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        with connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    sku TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    unit_price REAL NOT NULL
                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS simulation_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    start_date TEXT NOT NULL,
                    days INTEGER NOT NULL,
                    seed INTEGER,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS inventory_movements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id INTEGER NOT NULL,
                    sku TEXT NOT NULL,
                    date TEXT NOT NULL,
                    demand_units INTEGER NOT NULL,
                    units_sold INTEGER NOT NULL,
                    lost_sales_units INTEGER NOT NULL,
                    opening_stock INTEGER NOT NULL,
                    inbound_units INTEGER NOT NULL,
                    closing_stock INTEGER NOT NULL,
                    promotion INTEGER NOT NULL,
                    stockout INTEGER NOT NULL,
                    unit_price REAL,
                    lead_time_days INTEGER,
                    order_placed_units INTEGER,

                    FOREIGN KEY (run_id)
                        REFERENCES simulation_runs(id),

                    FOREIGN KEY (sku)
                        REFERENCES products(sku),

                    UNIQUE (run_id, sku, date)
                )
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_movements_date_sku
                ON inventory_movements(date, sku)
            """)

        print("Banco de dados inicializado com sucesso!")

    finally:
        connection.close()


def migrate_database(db_path=None):
    """
    Atualiza a estrutura de um banco existente.

    Adiciona colunas ausentes sem apagar os dados históricos.
    """

    path = resolve_db_path(db_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Banco de dados não encontrado: {path}"
        )

    connection = sqlite3.connect(str(path))

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        with connection:

            tables = {
                row[0]
                for row in connection.execute("""
                    SELECT name
                    FROM sqlite_master
                    WHERE type = 'table'
                """).fetchall()
            }

            required_tables = {
                "products",
                "simulation_runs",
                "inventory_movements"
            }

            missing_tables = required_tables - tables

            if missing_tables:
                raise RuntimeError(
                    "Tabelas ausentes. Execute create_tables() "
                    f"antes da migração: {sorted(missing_tables)}"
                )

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
                    connection.execute(
                        f"ALTER TABLE inventory_movements "
                        f"ADD COLUMN {column} {data_type}"
                    )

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
                AND EXISTS (
                    SELECT 1
                    FROM products
                    WHERE products.sku =
                        inventory_movements.sku
                )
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
    create_tables()
    migrate_database()
