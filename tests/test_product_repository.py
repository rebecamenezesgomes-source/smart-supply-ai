
import tempfile
import unittest
from pathlib import Path
import sqlite3

from smart_supply.database import create_tables
from smart_supply.repositories.product_repository import (
    ProductRepository
)


class TestProductRepository(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"

        create_tables(self.db_path)

        self.product = {
            "sku": "TEST-001",
            "name": "Produto de Teste",
            "category": "Teste",
            "unit_price": 99.90
        }

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_create_product(self):
        ProductRepository.create_product(
            **self.product,
            db_path=self.db_path
        )

        result = ProductRepository.get_product_by_sku(
            "TEST-001",
            self.db_path
        )

        self.assertEqual(result["name"], "Produto de Teste")
        self.assertEqual(result["unit_price"], 99.90)

    def test_get_product_by_sku_not_found(self):
        result = ProductRepository.get_product_by_sku(
            "UNKNOWN",
            self.db_path
        )

        self.assertIsNone(result)

    def test_get_all_products(self):
        ProductRepository.create_product(
            **self.product,
            db_path=self.db_path
        )

        products = ProductRepository.get_all_products(
            self.db_path
        )

        self.assertEqual(len(products), 1)
        self.assertEqual(products[0]["sku"], "TEST-001")

    def test_update_product(self):
        ProductRepository.create_product(
            **self.product,
            db_path=self.db_path
        )

        updated = ProductRepository.update_product(
            sku="TEST-001",
            name="Produto Atualizado",
            category="Nova Categoria",
            unit_price=149.90,
            db_path=self.db_path
        )

        result = ProductRepository.get_product_by_sku(
            "TEST-001",
            self.db_path
        )

        self.assertTrue(updated)
        self.assertEqual(result["name"], "Produto Atualizado")
        self.assertEqual(result["unit_price"], 149.90)

    def test_update_nonexistent_product(self):
        updated = ProductRepository.update_product(
            sku="UNKNOWN",
            name="Produto",
            category="Teste",
            unit_price=50.00,
            db_path=self.db_path
        )

        self.assertFalse(updated)

    def test_duplicate_sku_is_rejected(self):
        ProductRepository.create_product(
            **self.product,
            db_path=self.db_path
        )

        with self.assertRaises(sqlite3.IntegrityError):
            ProductRepository.create_product(
                **self.product,
                db_path=self.db_path
            )


if __name__ == "__main__":
    unittest.main()

