"""Unit tests for doi tra functionality."""

import unittest
from tests._test_support import *


class FakeReturnRepository(ReturnRepository):
    def __init__(self):
        self.created = None
        self.deleted = None

    def create_return(self, payload, username, is_admin=False):
        self.created = (payload, username)
        return {
            "return_code": "PDT000001",
            "invoice_code": payload["invoice_code"],
            "total_refund": Decimal("180.00"),
        }

    def delete_return(self, return_code, username, is_admin=False):
        self.deleted = return_code
        return True


class ReturnServiceTests(unittest.TestCase):
    def setUp(self):
        self.repository = FakeReturnRepository()
        self.service = ReturnService(self.repository)

    def valid_payload(self):
        return {
            "invoice_code": " HD000001 ",
            "reason": "Sản phẩm bị lỗi",
            "items": [
                {"product_code": "SP001", "quantity": 2, "condition": 1, "action": 0},
                {"product_code": "SP002", "quantity": 1, "condition": 0, "action": 1},
            ],
        }


    def test_return_delete_normalizes_code(self):
        self.assertTrue(self.service.delete_return(" PDT000001 ", "NV001"))
        self.assertEqual(self.repository.deleted, "PDT000001")





class InventoryRestorationTests(unittest.TestCase):
    """Kiểm thử hoàn tồn kho đồng thời kích hoạt lại sản phẩm đã xóa mềm."""

    def test_restore_and_activate_product_adds_stock_and_clears_soft_delete(self):
        from core.sql_support import restore_and_activate_product

        class RecordingCursor:
            rowcount = 1

            def execute(self, sql, *params):
                self.sql = sql
                self.params = params
                return self

        cursor = RecordingCursor()
        restored = restore_and_activate_product(cursor, "SP001", 3)

        self.assertTrue(restored)
        self.assertIn("SET IS_DELETED = 0", cursor.sql)
        self.assertIn("SLTON = ISNULL(SLTON, 0) + ?", cursor.sql)
        self.assertIn("WHERE MASP = ?", cursor.sql)
        self.assertEqual(cursor.params, (3, "SP001"))

    def test_restore_and_activate_product_reports_missing_product(self):
        from core.sql_support import restore_and_activate_product

        class MissingProductCursor:
            rowcount = 0

            def execute(self, sql, *params):
                self.sql = sql
                self.params = params
                return self

        cursor = MissingProductCursor()
        self.assertFalse(restore_and_activate_product(cursor, "SP404", 1))


class ReturnVoucherDeletionTests(unittest.TestCase):
    """Kiểm thử tính toán biến động tồn kho khi xóa phiếu đổi trả."""

    def test_delete_refunded_intact_goods_reverses_stock_decrease(self):
        actions = ReturnRepository.build_inventory_reversal_actions([
            ("SP001", 2, 1, 0),
        ])
        self.assertEqual(actions, [("SP001", 2, "SUBTRACT")])

    def test_delete_refunded_damaged_goods_does_not_change_stock(self):
        actions = ReturnRepository.build_inventory_reversal_actions([
            ("SP002", 3, 0, 0),
        ])
        self.assertEqual(actions, [])

    def test_delete_exchanged_damaged_goods_restores_replacement_stock(self):
        actions = ReturnRepository.build_inventory_reversal_actions([
            ("SP003", 1, 0, 1),
        ])
        self.assertEqual(actions, [("SP003", 1, "ADD")])

    def test_only_intact_refund_lines_require_stock_in_and_restore_check(self):
        items = [
            {"product_code": "SP003", "condition": 1, "action": 0},
            {"product_code": "SP002", "condition": 0, "action": 0},
            {"product_code": "SP004", "condition": 0, "action": 1},
            {"product_code": "SP001", "condition": 1, "action": 0},
            {"product_code": "SP003", "condition": 1, "action": 0},
        ]
        self.assertEqual(
            ReturnRepository.get_stock_in_product_codes(items),
            ["SP001", "SP003"],
        )

    def test_delete_multiple_return_lines_builds_all_reversals(self):
        actions = ReturnRepository.build_inventory_reversal_actions([
            ("SP001", 2, 1, 0),
            ("SP002", 1, 0, 0),
            ("SP003", 4, 0, 1),
        ])
        self.assertEqual(actions, [
            ("SP001", 2, "SUBTRACT"),
            ("SP003", 4, "ADD"),
        ])

    def test_delete_refuses_invalid_quantity_or_return_state(self):
        invalid_details = [
            ("SP001", 0, 1, 0),
            ("SP001", -1, 0, 1),
            ("SP001", 1, None, 0),
            ("SP001", 1, 1, None),
            ("SP001", 1, 1, 1),
        ]
        for detail in invalid_details:
            with self.subTest(detail=detail):
                with self.assertRaises(ValueError):
                    ReturnRepository.build_inventory_reversal_actions([detail])


if __name__ == "__main__":
    unittest.main()
