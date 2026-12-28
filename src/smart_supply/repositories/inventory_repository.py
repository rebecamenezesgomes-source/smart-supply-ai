
from smart_supply.database import get_connection


class InventoryRepository:
    """
    Responsável pelas operações SQL relacionadas
    às movimentações de estoque.
    """


    @staticmethod
    def get_all_movements():
        """Retorna todas as movimentações cadastradas."""

        with get_connection() as connection:
            cursor = connection.execute("""
                SELECT
                    id,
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
                FROM inventory_movements
                ORDER BY date, sku
            """)

            return cursor.fetchall()

    @staticmethod
    def get_movements_by_sku(sku):
        """Busca movimentações de um produto específico."""

        with get_connection() as connection:
            cursor = connection.execute("""
                SELECT *
                FROM inventory_movements
                WHERE sku = ?
                ORDER BY date
            """, (sku,))

            return cursor.fetchall()

    @staticmethod
    def get_stock_summary():
        """Calcula o resumo de estoque por produto."""

        with get_connection() as connection:
            cursor = connection.execute("""
                SELECT
                    sku,
                    COUNT(*) AS total_records,
                    SUM(demand_units) AS total_demand,
                    SUM(units_sold) AS total_sales,
                    SUM(lost_sales_units) AS total_lost_sales,
                    AVG(closing_stock) AS average_stock
                FROM inventory_movements
                GROUP BY sku
                ORDER BY sku
            """)

            return cursor.fetchall()
    
    @staticmethod
    def get_movements_by_run(run_id):
        """Recupera as movimentações de uma simulação específica."""

        with get_connection() as connection:
            cursor = connection.execute("""
                SELECT
                    id,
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
                FROM inventory_movements
                WHERE run_id = ?
                ORDER BY date, sku
            """, (run_id,))

            columns = [
                column[0] for column in cursor.description
            ]

            return [
                dict(zip(columns, row))
                for row in cursor.fetchall()
            ]

