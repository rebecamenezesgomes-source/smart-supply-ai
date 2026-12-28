
import tempfile
import unittest
from pathlib import Path

from smart_supply.database import (
    create_tables,
    get_connection,
    migrate_database
)


class TestDatabase(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_create_tables(self):
        create_tables(self.db_path)

        with get_connection(self.db_path) as connection:
            tables = {
                row[0]
                for row in connection.execute("""
                    SELECT name
                    FROM sqlite_master
                    WHERE type = 'table'
                """).fetchall()
            }

        self.assertTrue({
            "products",
            "simulation_runs",
            "inventory_movements"
        }.issubset(tables))

    def test_create_tables_is_idempotent(self):
        create_tables(self.db_path)
        create_tables(self.db_path)

        with get_connection(self.db_path) as connection:
            result = connection.execute(
                "SELECT COUNT(*) FROM sqlite_master "
                "WHERE type = 'table' "
                "AND name = 'products'"
            ).fetchone()

        self.assertEqual(result[0], 1)

    def test_migration_is_idempotent(self):
        create_tables(self.db_path)

        migrate_database(self.db_path)
        migrate_database(self.db_path)

        with get_connection(self.db_path) as connection:
            columns = {
                row[1]
                for row in connection.execute(
                    "PRAGMA table_info(inventory_movements)"
                ).fetchall()
            }

        self.assertTrue({
            "unit_price",
            "lead_time_days",
            "order_placed_units"
        }.issubset(columns))

    def test_missing_database_raises_error(self):
        with self.assertRaises(FileNotFoundError):
            with get_connection(self.db_path):
                pass


if __name__ == "__main__":
    unittest.main()

