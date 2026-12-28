
import sqlite3
from pathlib import Path

DB_PATH = Path("data/smart_supply.db")


def migrate_database():

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Banco de dados não encontrado: {DB_PATH}"
        )

    connection = sqlite3.connect(DB_PATH)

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

            # Recupera o preço histórico disponível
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

            # Cria índice para acelerar consultas por data e produto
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
