
import sys
import unittest
import tempfile

from pathlib import Path
from datetime import date

# Permite importar nosso pacote localizado em src/
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from smart_supply.data_generator import (
    generate_data,
    export_csv
)


class TestDataGenerator(unittest.TestCase):

    def test_quantity_of_records(self):
        records = generate_data(days=30)

        # 30 dias x 3 produtos
        self.assertEqual(len(records), 90)

    def test_reproducibility(self):
        first = generate_data(days=30, seed=42)
        second = generate_data(days=30, seed=42)

        self.assertEqual(first, second)

    def test_stock_never_negative(self):
        records = generate_data(days=90)

        for record in records:
            self.assertGreaterEqual(
                record["closing_stock"], 0
            )

    def test_sales_do_not_exceed_demand(self):
        records = generate_data(days=90)

        for record in records:
            self.assertLessEqual(
                record["units_sold"],
                record["demand_units"]
            )

    def test_inventory_balance(self):
        records = generate_data(days=90)

        for record in records:
            expected_stock = (
                record["opening_stock"]
                + record["inbound_units"]
                - record["units_sold"]
            )

            self.assertEqual(
                record["closing_stock"],
                expected_stock
            )

    def test_lost_sales_calculation(self):
        records = generate_data(days=90)

        for record in records:
            expected_lost = (
                record["demand_units"]
                - record["units_sold"]
            )

            self.assertEqual(
                record["lost_sales_units"],
                expected_lost
            )

    def test_csv_export(self):

        records = generate_data(days=10)

        with tempfile.TemporaryDirectory() as temp_dir:

            output = Path(temp_dir) / "test.csv"

            export_csv(records, output)

            self.assertTrue(output.exists())

            self.assertGreater(
                output.stat().st_size, 0
            )


if __name__ == "__main__":
    unittest.main()
