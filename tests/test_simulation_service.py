
import tempfile
import unittest
from pathlib import Path

from smart_supply.database import create_tables, get_connection
from smart_supply.data_generator import generate_data
from smart_supply.services.simulation_service import save_simulation


class TestSimulationService(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.db"

        create_tables(self.db_path)

        self.records = generate_data()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_save_simulation(self):
        run_id = save_simulation(
            records=self.records,
            start_date="2026-01-01",
            days=90,
            seed=42,
            db_path=self.db_path
        )

        with get_connection(self.db_path) as connection:

            run = connection.execute("""
                SELECT start_date, days, seed
                FROM simulation_runs
                WHERE id = ?
            """, (run_id,)).fetchone()

            movements = connection.execute("""
                SELECT COUNT(*)
                FROM inventory_movements
                WHERE run_id = ?
            """, (run_id,)).fetchone()[0]

        self.assertIsNotNone(run)
        self.assertEqual(run, ("2026-01-01", 90, 42))
        self.assertEqual(movements, 270)

    def test_new_fields_are_persisted(self):
        run_id = save_simulation(
            self.records,
            "2026-01-01",
            90,
            42,
            self.db_path
        )

        with get_connection(self.db_path) as connection:
            movement = connection.execute("""
                SELECT
                    unit_price,
                    lead_time_days,
                    order_placed_units
                FROM inventory_movements
                WHERE run_id = ?
                LIMIT 1
            """, (run_id,)).fetchone()

        self.assertIsNotNone(movement[0])
        self.assertIsNotNone(movement[1])
        self.assertIsNotNone(movement[2])

    def test_empty_records_are_rejected(self):
        with self.assertRaises(ValueError):
            save_simulation(
                [],
                "2026-01-01",
                90,
                42,
                self.db_path
            )

    def test_failed_insert_rolls_back_transaction(self):
        records = self.records + [self.records[0]]

        with self.assertRaises(Exception):
            save_simulation(
                records,
                "2026-01-01",
                90,
                42,
                self.db_path
            )

        with get_connection(self.db_path) as connection:
            runs = connection.execute(
                "SELECT COUNT(*) FROM simulation_runs"
            ).fetchone()[0]

            movements = connection.execute(
                "SELECT COUNT(*) FROM inventory_movements"
            ).fetchone()[0]

            products = connection.execute(
                "SELECT COUNT(*) FROM products"
            ).fetchone()[0]

        self.assertEqual(runs, 0)
        self.assertEqual(movements, 0)
        self.assertEqual(products, 0)


if __name__ == "__main__":
    unittest.main()

