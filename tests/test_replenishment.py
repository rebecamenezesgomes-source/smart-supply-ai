
import unittest

from smart_supply.replenishment import calculate_reorder_point


class TestReplenishment(unittest.TestCase):

    def test_reorder_point_calculation(self):
        result = calculate_reorder_point(
            average_daily_demand=35,
            lead_time_days=3,
            safety_factor=0.2
        )

        self.assertEqual(result, 126)

    def test_zero_lead_time(self):
        result = calculate_reorder_point(
            average_daily_demand=35,
            lead_time_days=0,
            safety_factor=0.2
        )

        self.assertEqual(result, 0)

    def test_invalid_demand(self):
        with self.assertRaises(ValueError):
            calculate_reorder_point(
                average_daily_demand=-10,
                lead_time_days=3
            )

    def test_invalid_lead_time(self):
        with self.assertRaises(ValueError):
            calculate_reorder_point(
                average_daily_demand=35,
                lead_time_days=-1
            )


if __name__ == "__main__":
    unittest.main()
