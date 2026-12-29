
from smart_supply.database import get_connection


class ProductRepository:
    """
    Responsável pelas operações SQL relacionadas
    ao cadastro de produtos.
    """

    @staticmethod
    def create_product(sku, name, category, unit_price, db_path=None):
        """Insere um novo produto no banco de dados."""

        with get_connection(db_path) as connection:
            connection.execute("""
                INSERT INTO products (
                    sku,
                    name,
                    category,
                    unit_price
                )
                VALUES (?, ?, ?, ?)
            """, (sku, name, category, unit_price))

    @staticmethod
    def get_product_by_sku(sku, db_path=None):
        """Busca um produto pelo SKU."""

        with get_connection(db_path) as connection:
            cursor = connection.execute("""
                SELECT sku, name, category, unit_price
                FROM products
                WHERE sku = ?
            """, (sku,))

            row = cursor.fetchone()

            if row is None:
                return None

            return dict(zip(
                [column[0] for column in cursor.description],
                row
            ))

    @staticmethod
    def get_all_products(db_path=None):
        """Retorna todos os produtos cadastrados."""

        with get_connection(db_path) as connection:
            cursor = connection.execute("""
                SELECT sku, name, category, unit_price
                FROM products
                ORDER BY name
            """)

            columns = [column[0] for column in cursor.description]

            return [
                dict(zip(columns, row))
                for row in cursor.fetchall()
            ]

    @staticmethod
    def update_product(
        sku,
        name,
        category,
        unit_price,
        db_path=None
    ):
        """Atualiza os dados de um produto existente."""

        with get_connection(db_path) as connection:
            cursor = connection.execute("""
                UPDATE products
                SET
                    name = ?,
                    category = ?,
                    unit_price = ?
                WHERE sku = ?
            """, (name, category, unit_price, sku))

            return cursor.rowcount > 0

