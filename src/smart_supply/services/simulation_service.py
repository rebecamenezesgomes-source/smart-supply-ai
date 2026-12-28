
from smart_supply.database import get_connection


def save_simulation(records, start_date, days, seed, db_path=None):
    """
    Persiste uma simulação completa no banco SQLite.

    Registra:
    1. Produtos.
    2. Execução da simulação.
    3. Movimentações de estoque.

    Toda a operação utiliza uma única transação.
    """

    if not records:
        raise ValueError("Não existem registros para salvar.")

    if days <= 0:
        raise ValueError("A quantidade de dias deve ser positiva.")

    required_fields = {
        "date",
        "sku",
        "product",
        "category",
        "unit_price",
        "promotion",
        "demand_units",
        "units_sold",
        "lost_sales_units",
        "opening_stock",
        "inbound_units",
        "closing_stock",
        "lead_time_days",
        "order_placed_units",
        "stockout"
    }

    for index, record in enumerate(records):
        missing_fields = required_fields - record.keys()

        if missing_fields:
            raise ValueError(
                f"Registro {index} possui campos ausentes: "
                f"{sorted(missing_fields)}"
            )

    products = {}

    for record in records:
        sku = record["sku"]

        product_data = (
            sku,
            record["product"],
            record["category"],
            record["unit_price"]
        )

        if sku in products and products[sku] != product_data:
            raise ValueError(
                f"Dados inconsistentes para o produto {sku}."
            )

        products[sku] = product_data

    movements = [
        (
            record["sku"],
            record["date"],
            record["demand_units"],
            record["units_sold"],
            record["lost_sales_units"],
            record["opening_stock"],
            record["inbound_units"],
            record["closing_stock"],
            record["unit_price"],
            int(record["promotion"]),
            int(record["stockout"]),
            record["lead_time_days"],
            record["order_placed_units"]
        )
        for record in records
    ]

    with get_connection(db_path) as connection:

        # 1. Cadastrar ou atualizar os produtos.
        connection.executemany("""
            INSERT INTO products (
                sku,
                name,
                category,
                unit_price
            )
            VALUES (?, ?, ?, ?)

            ON CONFLICT(sku) DO UPDATE SET
                name = excluded.name,
                category = excluded.category,
                unit_price = excluded.unit_price
        """, list(products.values()))

        # 2. Registrar a execução.
        cursor = connection.execute("""
            INSERT INTO simulation_runs (
                start_date,
                days,
                seed
            )
            VALUES (?, ?, ?)
        """, (str(start_date), days, seed))

        run_id = cursor.lastrowid

        # 3. Registrar as movimentações.
        connection.executemany("""
            INSERT INTO inventory_movements (
                run_id,
                sku,
                date,
                demand_units,
                units_sold,
                lost_sales_units,
                opening_stock,
                inbound_units,
                closing_stock,
                unit_price,
                promotion,
                stockout,
                lead_time_days,
                order_placed_units
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, [
            (run_id,) + movement
            for movement in movements
        ])

    print(f"Simulação {run_id} salva com sucesso!")
    print(f"Produtos cadastrados: {len(products)}")
    print(f"Movimentações inseridas: {len(movements)}")

    return run_id

