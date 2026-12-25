"""Unit tests cho service báo cáo kho."""

import unittest
from datetime import date
from core.kho.repository import KhoRepository
from core.kho.service import KhoService


class FakeKhoRepository(KhoRepository):
    def __init__(self):
        self.inventory_args = None
        self.period_args = None
        self.card_args = None

    def list_current_inventory(self, keyword="", min_stock=None, status=None):
        self.inventory_args = (keyword, min_stock, status)
        return [{"product_code": "SP001", "stock_quantity": 4}]

    def inventory_movement_report(self, start_date, end_date):
        self.period_args = (start_date, end_date)
        return []

    def stock_card(self, product_code, start_date, end_date):
        self.card_args = (product_code, start_date, end_date)
        return []


class KhoServiceTests(unittest.TestCase):
    def setUp(self):
        self.repository = FakeKhoRepository()
        self.service = KhoService(self.repository)

    def test_inventory_filter_normalizes_keyword_threshold_and_status(self):
        self.service.list_current_inventory("  Python ", "5", "Dưới ngưỡng")
        self.assertEqual(self.repository.inventory_args, ("Python", 5, "Dưới ngưỡng"))

    def test_inventory_rejects_negative_threshold(self):
        with self.assertRaisesRegex(ValueError, "không âm"):
            self.service.list_current_inventory(min_stock=-1)

    def test_inventory_rejects_non_integer_threshold(self):
        with self.assertRaisesRegex(ValueError, "số nguyên"):
            self.service.list_current_inventory(min_stock="abc")

    def test_below_threshold_requires_threshold(self):
        with self.assertRaisesRegex(ValueError, "Cần nhập ngưỡng"):
            self.service.list_current_inventory(status="Dưới ngưỡng")

    def test_period_accepts_iso_dates(self):
        self.service.inventory_movement_report("2026-01-01", "2026-01-31")
        self.assertEqual(self.repository.period_args, (date(2026, 1, 1), date(2026, 1, 31)))

    def test_period_rejects_start_after_end(self):
        with self.assertRaisesRegex(ValueError, "không được lớn hơn"):
            self.service.inventory_movement_report("2026-02-01", "2026-01-01")

    def test_stock_card_requires_product_code(self):
        with self.assertRaisesRegex(ValueError, "chọn sản phẩm"):
            self.service.stock_card(" ", "2026-01-01", "2026-01-31")

    def test_stock_card_normalizes_product_code(self):
        self.service.stock_card(" SP001 ", "2026-01-01", "2026-01-31")
        self.assertEqual(self.repository.card_args, ("SP001", date(2026, 1, 1), date(2026, 1, 31)))


if __name__ == "__main__":
    unittest.main()
