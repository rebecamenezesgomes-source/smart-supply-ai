
import sqlite3
from pathlib import Path

DB_PATH = Path("data/smart_supply.db")


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def create_tables():
    with get_connection() as connection:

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

                FOREIGN KEY (run_id)
                    REFERENCES simulation_runs(id),

                FOREIGN KEY (sku)
                    REFERENCES products(sku),

                UNIQUE (run_id, sku, date)
            )
        """)

    print("Banco de dados inicializado com sucesso!")
if __name__ == "__main__":
    create_tables()

def save_simulation(records, start_date, days, seed):
    if not records:
        raise ValueError("Não existem registros para salvar.")

    with get_connection() as connection:
        # 1. Cadastrar ou atualizar os produtos
        products = {}

        for record in records:
            products[record["sku"]] = (
                record["sku"],
                record["product"],
                record["category"],
                record["unit_price"]
            )

        connection.executemany("""
            INSERT INTO products (sku, name, category, unit_price)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(sku) DO UPDATE SET
                name = excluded.name,
                category = excluded.category,
                unit_price = excluded.unit_price
        """, list(products.values()))

        # 2. Registrar a execução da simulação
        cursor = connection.execute("""
            INSERT INTO simulation_runs (start_date, days, seed)
            VALUES (?, ?, ?)
        """, (str(start_date), days, seed))

        run_id = cursor.lastrowid

        # 3. Preparar e inserir as movimentações
        movements = [
            (
                run_id,
                record["sku"],
                record["date"],
                record["demand_units"],
                record["units_sold"],
                record["lost_sales_units"],
                record["opening_stock"],
                record["inbound_units"],
                record["closing_stock"],
                int(record["promotion"]),
                int(record["stockout"])
            )
            for record in records
        ]

        connection.executemany("""
            INSERT INTO inventory_movements (
                run_id, sku, date, demand_units,
                units_sold, lost_sales_units,
                opening_stock, inbound_units,
                closing_stock, promotion, stockout
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, movements)

    print(f"Simulação {run_id} salva com sucesso!")
    print(f"Movimentações inseridas: {len(records)}")

    return run_id
