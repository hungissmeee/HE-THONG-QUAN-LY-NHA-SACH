"""Kiểm thử lập phiếu đổi trả US-DT-03, dùng kết nối SQL giả lập."""

import unittest
from decimal import Decimal
from unittest.mock import Mock, patch

from tests._test_support import _APP
from core.doi_tra import ReturnRepository, ReturnService
from core.doi_tra.calculation import calculate_invoice_refund
from ui.doi_tra import CreateReturnDialog


def line(quantity=1, condition=1, action=0):
    return dict(product_code="SP1", quantity=quantity, condition=condition, action=action)


class ReturnTests(unittest.TestCase):
    def setUp(self):
        self.conn = Mock(spec=["cursor", "commit", "rollback"])
        self.cursor = self.conn.cursor.return_value
        self.cursor.rowcount = 1
        self.service = ReturnService(ReturnRepository(self.conn))

    def prepare(self, deleted=False, processed=0, refunded=0):
        self.cursor.fetchone.side_effect = [
            (1,), ("2026-12-25", 1, 10), (1,), (int(deleted),), (0,),
        ]
        self.cursor.fetchall.return_value = [("SP1", 3, 100, processed, refunded)]

    def submit(self, *items, reason="Trả sách", invoice="HD1", codes=None):
        return self.service.create_return(
            dict(invoice_code=invoice, reason=reason, items=items),
            "NV1", confirmed_restore_codes=codes,
        )

    def statements(self):
        return [" ".join(call.args[0].split()) for call in self.cursor.execute.call_args_list]

    def test_validation_precedes_database(self):
        for items, fields in [
            ([], {}), ([line()], {"reason": " "}), ([line()], {"invoice": ""}),
            ([line(), line()], {}), ([line(0)], {}), ([line(-1)], {}),
            ([line(1.5)], {}), ([line(True)], {}), ([line(action=1)], {}),
        ]:
            with self.subTest(items=items, fields=fields), self.assertRaises(ValueError):
                self.submit(*items, **fields)
        self.conn.cursor.assert_not_called()

    def test_missing_invoice(self):
        self.cursor.fetchone.side_effect = [(1,), None]
        with self.assertRaises(ValueError):
            self.submit(line())
        self.conn.rollback.assert_called_once()

    def test_previous_refund_and_exchange(self):
        items = [dict(product_code="SP1", purchased=4, processed=2,
                      refunded=1, original_price="10.05")]
        result = calculate_invoice_refund(items, [line()], 10)
        self.assertEqual(result["before_total"], Decimal("27.13"))
        self.assertEqual(result["after_total"], Decimal("18.09"))
        self.assertEqual(result["total_refund"], Decimal("9.04"))
        with self.assertRaises(ValueError):
            calculate_invoice_refund(items, [line(3)], 10)

    def test_intact_refund_increases_stock_and_saves_once(self):
        self.prepare(processed=1, refunded=1)
        result = self.submit(line(2))
        self.assertEqual(result["total_refund"], Decimal("180.00"))
        self.assertTrue(any("SLTON, 0) + ?" in sql for sql in self.statements()))
        self.assertEqual(sum(sql.startswith("INSERT INTO") for sql in self.statements()), 2)
        self.conn.commit.assert_called_once()
        self.conn.rollback.assert_not_called()

    def test_damaged_refund_does_not_restock(self):
        self.prepare()
        result = self.submit(line(condition=0))
        self.assertEqual(result["total_refund"], 90)
        self.assertFalse(any(sql.startswith("UPDATE") for sql in self.statements()))

    def test_exchange_decrements_same_product_without_refund(self):
        self.prepare()
        result = self.submit(line(2, 0, 1))
        self.assertEqual(result["total_refund"], 0)
        update, = [c for c in self.cursor.execute.call_args_list if "UPDATE dbo.SAN_PHAM" in c.args[0]]
        self.assertIn("SLTON = SLTON - ?", update.args[0])
        self.assertEqual(update.args[1:], (2, "SP1", 2))

    def test_insufficient_stock_rolls_back(self):
        self.prepare()
        self.cursor.rowcount = 0
        with self.assertRaisesRegex(ValueError, "không đủ tồn kho"):
            self.submit(line(1, 0, 1))
        self.conn.rollback.assert_called_once()
        self.conn.commit.assert_not_called()

    def test_restore_requires_confirmation(self):
        self.prepare(deleted=True)
        with self.assertRaisesRegex(ValueError, "xác nhận"):
            self.submit(line())
        self.assertFalse(any(sql.startswith("UPDATE") for sql in self.statements()))
        self.prepare(deleted=True)
        result = self.submit(line(), codes=["SP1"])
        self.assertEqual(result["restored_products"], ["SP1"])
        self.conn.commit.assert_called_once()

    def test_failure_in_detail_reverts_whole_transaction(self):
        self.prepare()

        def execute(sql, *args):
            if "INSERT INTO dbo.CHI_TIET_DOI_TRA" in sql:
                raise RuntimeError("Lỗi ghi chi tiết")

        self.cursor.execute.side_effect = execute
        with self.assertRaisesRegex(RuntimeError, "ghi chi tiết"):
            self.submit(line())
        self.conn.rollback.assert_called_once()
        self.conn.commit.assert_not_called()
        self.cursor.close.assert_called_once()

    def test_dialog_checks_condition_and_refund(self):
        db = Mock(username="NV1")
        invoice = dict(invoice_date="2026-12-25", discount_rate=10, items=[
            dict(product_code="SP1", product_name="Sách", unit="Cuốn", purchased=2,
                 processed=0, refunded=0, remaining=2, original_price=100),
        ])
        with patch.object(ReturnRepository, "ensure_manager", return_value="NV1"), \
             patch.object(ReturnService, "list_eligible_invoices", return_value=[("HD1", "2026-12-25")]), \
             patch.object(ReturnService, "get_invoice_items", return_value=invoice):
            dialog = CreateReturnDialog(db)
            self.addCleanup(dialog.close)
            _APP.processEvents()
            row = dialog.row_controls["SP1"]
            self.assertFalse(dialog.save_button.isEnabled())
            row["quantity"].setValue(1)
            self.assertIn("90,00", dialog.total_label.text())
            row["action"].setCurrentIndex(1)
            self.assertFalse(dialog.save_button.isEnabled())
            row["condition"].setCurrentIndex(1)
            self.assertTrue(dialog.save_button.isEnabled())
            self.assertEqual(dialog.total_label.text(), "Tổng tiền hoàn: 0,00 đ")
