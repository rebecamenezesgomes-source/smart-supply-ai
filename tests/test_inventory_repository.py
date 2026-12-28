
import unittest

from smart_supply.repositories.inventory_repository import (
    InventoryRepository
)


class TestInventoryRepository(unittest.TestCase):

    def test_get_all_movements(self):
        movements = InventoryRepository.get_all_movements()

        self.assertIsInstance(movements, list)
        self.assertGreater(len(movements), 0)

    def test_get_movements_by_sku(self):
        movements = InventoryRepository.get_movements_by_sku(
            "TEN-001"
        )

        self.assertGreater(len(movements), 0)

        for movement in movements:
            self.assertEqual(movement[2], "TEN-001")

    def test_get_stock_summary(self):
        summary = InventoryRepository.get_stock_summary()

        self.assertGreater(len(summary), 0)


if __name__ == "__main__":
    unittest.main()
