"""Unit tests for hoa don functionality."""

import unittest
from decimal import Decimal
from unittest.mock import Mock, patch

from tests._test_support import CreateInvoiceDialog
from core.hoa_don.repository import HoaDonRepository, PromotionChangedError
from core.hoa_don.service import HoaDonService


class FakeInvoiceRepository(HoaDonRepository):
    def __init__(self):
        self.created = None
        self.cancelled = None

    def create_invoice(self, payload, is_admin=False):
        self.created = payload
        return "HD000001"

    def cancel_invoice(self, invoice_code, username, role, is_admin=False):
        self.cancelled = invoice_code
        return True


class InvoiceServiceTests(unittest.TestCase):
    def setUp(self):
        self.repository = FakeInvoiceRepository()
        self.service = HoaDonService(self.repository)

    def valid_payload(self):
        return {
            "employee": {"manv": "NV001", "tennv": "Thu ngân A"},
            "active_shift": {"maca": 10},
            "cart": {
                "SP001": {"quantity": 2, "price": "100.25", "vat": "8", "stock": 5},
                "SP002": {"quantity": 1, "price": "50", "vat": "0", "stock": 3},
            },
            "promotion_code": "KM01",
            "discount_rate": "10",
            "cash": "300",
        }

    def test_invoice_total_discount_and_change_are_calculated(self):
        code = self.service.create_invoice(self.valid_payload())
        payload = self.repository.created
        self.assertEqual(code, "HD000001")
        self.assertEqual(payload["subtotal"], Decimal("250.50"))
        self.assertEqual(payload["discount"], Decimal("25.05"))
        self.assertEqual(payload["total"], Decimal("225.45"))
        self.assertEqual(payload["change"], Decimal("74.55"))
        self.assertEqual(payload["cart"]["SP001"]["price"], Decimal("100.25"))

    def test_invoice_rejects_empty_cart(self):
        data = self.valid_payload()
        data["cart"] = {}
        with self.assertRaisesRegex(ValueError, "chưa có sản phẩm"):
            self.service.create_invoice(data)

    def test_invoice_rejects_insufficient_stock(self):
        data = self.valid_payload()
        data["cart"]["SP001"]["stock"] = 1
        with self.assertRaisesRegex(ValueError, "không đủ tồn kho"):
            self.service.create_invoice(data)

    def test_invoice_rejects_insufficient_cash(self):
        data = self.valid_payload()
        data["cash"] = "100"
        with self.assertRaisesRegex(ValueError, r"còn thiếu 125\.45"):
            self.service.create_invoice(data)

    def test_invoice_rejects_discount_without_promotion(self):
        data = self.valid_payload()
        data["promotion_code"] = None
        with self.assertRaisesRegex(ValueError, "Chưa chọn mã khuyến mãi"):
            self.service.create_invoice(data)

    def test_invoice_rejects_discount_above_one_hundred_percent(self):
        data = self.valid_payload()
        data["discount_rate"] = "101"
        with self.assertRaisesRegex(ValueError, "không quá 100%"):
            self.service.create_invoice(data)

    def test_invoice_rejects_non_positive_quantity(self):
        data = self.valid_payload()
        data["cart"]["SP001"]["quantity"] = 0
        with self.assertRaisesRegex(ValueError, "Số lượng SP001"):
            self.service.create_invoice(data)

    def test_invoice_rejects_invalid_price(self):
        data = self.valid_payload()
        data["cart"]["SP001"]["price"] = "-1"
        with self.assertRaisesRegex(ValueError, "Đơn giá"):
            self.service.create_invoice(data)

    def test_invoice_rejects_vat_above_one_hundred(self):
        data = self.valid_payload()
        data["cart"]["SP001"]["vat"] = "101"
        with self.assertRaisesRegex(ValueError, "không được vượt quá"):
            self.service.create_invoice(data)


    def test_payment_boundaries(self):
        for code, rate, cash, discount, total, change in (
            (None, 0, "250.50", "0", "250.50", "0"),
            ("KM01", 10, "225.45", "25.05", "225.45", "0"),
            ("KM01", 10, "225.46", "25.05", "225.45", "0.01"),
            ("KM01", 100, "0", "250.50", "0", "0"),
            ("KM01", 100, "10", "250.50", "0", "10"),
        ):
            with self.subTest(rate=rate, cash=cash):
                data = self.valid_payload()
                data.update(promotion_code=code, discount_rate=rate, cash=cash)
                self.service.create_invoice(data)
                saved = self.repository.created
                self.assertEqual(saved["cash"], Decimal(cash))
                self.assertEqual(saved["discount"], Decimal(discount))
                self.assertEqual(saved["total"], Decimal(total))
                self.assertEqual(saved["change"], Decimal(change))

    def test_discount_rounded_once_on_whole_invoice(self):
        data = self.valid_payload()
        for item in data["cart"].values():
            item.update(quantity=1, price="1.00")
        data.update(discount_rate="0.25", cash="1.99")
        self.service.create_invoice(data)
        saved = self.repository.created
        self.assertEqual(saved["discount"], Decimal("0.01"))
        self.assertEqual(saved["total"], Decimal("1.99"))
        self.assertEqual(saved["change"], Decimal("0.00"))

    def test_invalid_payment_never_reaches_repository(self):
        for field, values in (
            ("cash", (None, "", "225.44", "225.449", "-1", "NaN", "Infinity", "3e2", "3_00")),
            ("discount_rate", (None, "", 0, -1, "10.001", "100.01", "NaN")),
            ("promotion_code", (None, "", "   ")),
        ):
            for value in values:
                with self.subTest(field=field, value=value):
                    data = self.valid_payload()
                    data[field] = value
                    with self.assertRaises(ValueError):
                        self.service.create_invoice(data)
                    self.assertIsNone(self.repository.created)

    def test_invalid_cart_values_are_not_rounded_or_truncated(self):
        for field, value in (("quantity", "1.5"), ("quantity", -1),
                             ("price", "100.251"), ("price", 0)):
            with self.subTest(field=field, value=value):
                data = self.valid_payload()
                data["cart"]["SP001"][field] = value
                with self.assertRaises(ValueError):
                    self.service.create_invoice(data)
                self.assertIsNone(self.repository.created)

    def test_duplicate_trimmed_product_code_is_rejected(self):
        data = self.valid_payload()
        data["cart"][" SP001 "] = data["cart"].pop("SP002")
        with self.assertRaisesRegex(ValueError, "bị trùng"):
            self.service.create_invoice(data)
        self.assertIsNone(self.repository.created)


class InvoiceCostSnapshotTests(unittest.TestCase):
    def test_invoice_persists_cost_captured_under_product_lock(self):
        class FakeCursor:
            def __init__(self):
                self.calls = []
                self.last_sql = ""
                self.rowcount = 1

            def execute(self, sql, *params):
                self.last_sql = sql
                self.calls.append((sql, params))
                return self

            def fetchone(self):
                if "ORIGINAL_LOGIN()" in self.last_sql:
                    return ("NV001",)
                if "SELECT TOP (1) C.MACA" in self.last_sql:
                    return (10,)
                if "SELECT GIABAN, VAT, GIANHAP" in self.last_sql:
                    return (Decimal("100.25"), Decimal("8.00"), Decimal("50.75"))
                if "MAX(TRY_CONVERT(BIGINT, SUBSTRING(MAHD" in self.last_sql:
                    return (0,)
                return None

            def close(self):
                pass

        class FakeConnection:
            def __init__(self):
                self.fake_cursor = FakeCursor()
                self.committed = False
                self.rolled_back = False

            def cursor(self):
                return self.fake_cursor

            def commit(self):
                self.committed = True

            def rollback(self):
                self.rolled_back = True

        connection = FakeConnection()
        repository = HoaDonRepository(connection)
        code = repository.create_invoice({
            "employee": {"manv": "NV001"},
            "active_shift": {"maca": 10},
            "cart": {
                "SP001": {
                    "quantity": 2,
                    "price": Decimal("100.25"),
                    "vat": Decimal("8.00"),
                }
            },
            "promotion_code": None,
            "discount_rate": Decimal("0"),
            "cash": Decimal("200.50"),
        })

        self.assertEqual(code, "HD000001")
        self.assertTrue(connection.committed)
        self.assertFalse(connection.rolled_back)
        sql_calls = connection.fake_cursor.calls
        cost_read = next(call for call in sql_calls if "SELECT GIABAN, VAT, GIANHAP" in call[0])
        self.assertIn("UPDLOCK, HOLDLOCK", cost_read[0])
        detail_insert = next(call for call in sql_calls if "INSERT INTO dbo.CHI_TIET_HOA_DON" in call[0])
        self.assertIn("GIAVON", detail_insert[0])
        self.assertEqual(detail_insert[1][-1], Decimal("50.75"))


class InvoiceSafetyTests(unittest.TestCase):
    """Kiểm thử các quy tắc chống hoàn kho trùng và xác thực ca khi lưu."""

    class ShiftCursor:
        def __init__(self, result):
            self.result = result
            self.sql = None
            self.params = None

        def execute(self, sql, *params):
            self.sql = sql
            self.params = params
            return self

        def fetchone(self):
            return self.result

    def test_invoice_list_returns_rounded_total_and_original_status(self):
        connection = Mock()
        cursor = connection.cursor.return_value
        # SQL trả tiền hàng, trạng thái, mã và tỷ lệ KM. UI nhận 9 cột.
        prefix = ("HD01", "2026-11-01", "NV01", "A", 10, 1, Decimal("3.00"))
        cursor.fetchall.return_value = [
            prefix + (Decimal("2.00"), 1, "KM01", Decimal("0.25")),
            prefix + (Decimal("2.00"), 0, None, None),
            prefix + (Decimal("2.00"), 1, "KM02", 100),
            prefix + (Decimal("2.00"), 1, "KM03", None),
        ]
        repository = HoaDonRepository(connection)
        with patch.object(repository, "_connection", return_value=connection):
            rows = repository.list_invoices("2026-11-01", "2026-11-29")
        self.assertEqual(rows, [
            prefix + (Decimal("1.99"), 1),
            prefix + (Decimal("2.00"), 0),
            prefix + (Decimal("0.00"), 1),
            prefix + (None, 1),
        ])
        sql, *params = cursor.execute.call_args.args
        self.assertIn("HD.TRANGTHAI, HD.MAKM, KM.TYLEGIAM", " ".join(sql.split()))
        self.assertEqual(params, ["2026-11-01", "2026-11-29"])
        cursor.close.assert_called_once_with()

    def test_invoice_with_return_voucher_cannot_be_cancelled(self):
        with self.assertRaisesRegex(RuntimeError, "đổi trả"):
            HoaDonRepository.assert_no_return_vouchers(True)
        HoaDonRepository.assert_no_return_vouchers(False)

    def test_cart_price_and_vat_are_revalidated_before_invoice_save(self):
        class SequentialCursor:
            def __init__(self, rows):
                self.rows = iter(rows)
                self.sql = []

            def execute(self, sql, *params):
                self.sql.append((sql, params))
                return self

            def fetchone(self):
                return next(self.rows)

        cursor = SequentialCursor([
            ("100.00", "8.00", "50.00"),
            ("15.00",),
        ])
        cart = {
            "SP001": {"price": Decimal("100.00"), "vat": Decimal("8.00")}
        }

        CreateInvoiceDialog._assert_cart_prices_unchanged(
            cursor, cart, "KM01", Decimal("15.00")
        )
        self.assertEqual(len(cursor.sql), 2)
        self.assertIn("ISNULL(IS_DELETED, 0) = 0", cursor.sql[0][0])
        self.assertIn("SYSDATETIME()", cursor.sql[1][0])

    def test_cart_price_change_rejects_invoice_save(self):
        class SequentialCursor:
            def execute(self, sql, *params):
                return self

            def fetchone(self):
                return ("125.00", "8.00")

        cart = {
            "SP001": {"price": Decimal("100.00"), "vat": Decimal("8.00")}
        }
        with self.assertRaises(RuntimeError):
            CreateInvoiceDialog._assert_cart_prices_unchanged(
                SequentialCursor(), cart, None, Decimal("0")
            )

    def test_expired_promotion_rejects_invoice_save(self):
        class SequentialCursor:
            def __init__(self):
                self.calls = 0

            def execute(self, sql, *params):
                self.calls += 1
                return self

            def fetchone(self):
                return None

        with self.assertRaises(PromotionChangedError):
            CreateInvoiceDialog._assert_cart_prices_unchanged(
                SequentialCursor(), {}, "KM01", Decimal("10.00")
            )

    def test_active_shift_validation_queries_current_database_state(self):
        cursor = self.ShiftCursor((12,))
        employee = {"manv": "NV01"}
        shift = {"maca": 12}

        CreateInvoiceDialog._assert_active_shift(cursor, employee, shift)

        self.assertEqual(cursor.params, ("NV01", 12))
        self.assertIn("SYSDATETIME()", cursor.sql)
        self.assertIn("C.TMCUOICA IS NULL", cursor.sql)
        self.assertIn("dbo.LAMCA", cursor.sql)

    def test_active_shift_validation_rejects_expired_or_unregistered_shift(self):
        cursor = self.ShiftCursor(None)
        with self.assertRaises(RuntimeError):
            CreateInvoiceDialog._assert_active_shift(
                cursor, {"manv": "NV01"}, {"maca": 12}
            )

    def test_active_shift_validation_rejects_missing_cached_shift(self):
        cursor = self.ShiftCursor((12,))
        with self.assertRaises(RuntimeError):
            CreateInvoiceDialog._assert_active_shift(
                cursor, {"manv": "NV01"}, None
            )
        self.assertIsNone(cursor.sql)


class InvoiceTransactionTests(unittest.TestCase):
    def setUp(self):
        self.connection = Mock()
        self.cursor = self.connection.cursor.return_value
        self.repository = HoaDonRepository(self.connection)
        self.repository._connection = Mock(return_value=self.connection)
        identity = patch("core.hoa_don.repository.assert_employee_identity", return_value=False)
        identity.start()
        self.addCleanup(identity.stop)
        self.payload = {
            "employee": {"manv": "NV01"}, "active_shift": {"maca": 10},
            "cart": {"SP01": {"quantity": 1, "price": Decimal("100"), "vat": Decimal("8")}},
            "promotion_code": "KM01", "discount_rate": Decimal("10"),
            "subtotal": Decimal("100"), "discount": Decimal("10"),
            "total": Decimal("90"), "cash": Decimal("100"), "change": Decimal("10"),
        }

    def assert_rejected_before_write(self, promotion, error):
        self.cursor.reset_mock()
        self.connection.rollback.reset_mock()
        self.cursor.fetchone.side_effect = [(10,), (100, 8, 50), promotion]
        with self.assertRaises(error):
            self.repository.create_invoice(self.payload)
        self.connection.rollback.assert_called_once_with()
        self.connection.commit.assert_not_called()
        self.cursor.close.assert_called_once_with()
        for call in self.cursor.execute.call_args_list:
            self.assertTrue(call.args[0].strip().startswith("SELECT"))

    def test_promotion_expired_or_rate_changed(self):
        for promotion in (None, (15,)):
            with self.subTest(promotion=promotion):
                self.assert_rejected_before_write(promotion, PromotionChangedError)

    def test_inconsistent_amounts_roll_back(self):
        for field in ("subtotal", "discount", "total", "change", "cash"):
            with self.subTest(field=field), patch.dict(self.payload, {field: Decimal("89.99")}):
                self.assert_rejected_before_write((10,), ValueError)


class InvoicePaymentInputValidationTests(unittest.TestCase):
    """Kiểm thử các quy tắc chuyển đổi số và kiểm tra dữ liệu đầu vào."""

    def test_invoice_cash_accepts_thousand_separators(self):
        for text, expected in (
            ("1,250,000.50", "1250000.50"), ("1.250.000,50", "1250000.50"),
            ("1 250 000,50", "1250000.50"), ("100.000", "100000"),
            ("100,000", "100000"), ("100,50", "100.50"),
            (" 100.5 ", "100.50"), ("0", "0.00"),
        ):
            with self.subTest(text=text):
                self.assertEqual(CreateInvoiceDialog._parse_cash(text), Decimal(expected))

    def test_invoice_cash_rejects_empty_invalid_and_negative_values(self):
        for invalid in ("", " ", "abc", "-100", "NaN", "Infinity", "1e5", "1_000",
                        "12 34", "12,34,567", "1.000.50", "0.001", "100.000,123"):
            with self.subTest(value=invalid):
                with self.assertRaises(ValueError):
                    CreateInvoiceDialog._parse_cash(invalid)


class InvoiceFormTests(unittest.TestCase):
    """Chạy các phương thức của biểu mẫu với widget mô phỏng."""

    def setUp(self):
        self.form = form = Mock()
        form.saved_invoice_code = None
        form.cart = {"SP01": {"quantity": 1, "price": Decimal("100"), "vat": 8}}
        form.promotions = {"KM01": Decimal("10")}
        form.promotion_combo.currentData.return_value = "KM01"
        form.cash_input.text.return_value = "100"
        form._parse_cash = CreateInvoiceDialog._parse_cash
        form._calculate_totals = lambda: CreateInvoiceDialog._calculate_totals(form)
        self.dialog_module = CreateInvoiceDialog.__module__

    def test_balance_and_save_button_follow_cash_and_promotion(self):
        form = self.form
        with patch(self.dialog_module + ".money", side_effect=lambda value: f"{value:.2f}"):
            for code, cash, enabled, label, balance in (
                ("KM01", "89,99", False, "Còn thiếu:", "0.01"),
                ("KM01", "90", True, "Tiền thừa:", "0.00"),
                ("KM01", "95", True, "Tiền thừa:", "5.00"),
                (None, "95", False, "Còn thiếu:", "5.00"),
            ):
                with self.subTest(code=code, cash=cash):
                    form.promotion_combo.currentData.return_value = code
                    form.cash_input.text.return_value = cash
                    CreateInvoiceDialog.update_totals(form)
                    form.save_button.setEnabled.assert_called_with(enabled)
                    form.balance_title.setText.assert_called_with(label)
                    form.change_label.setText.assert_called_with(balance)

    def test_invalid_input_or_empty_cart_disables_save(self):
        form = self.form
        for cash in ("", "NaN", "1e3"):
            with self.subTest(cash=cash):
                form.cash_input.text.return_value = cash
                CreateInvoiceDialog.update_totals(form)
                form.save_button.setEnabled.assert_called_with(False)
        form.cash_input.text.return_value = "100"
        form.cart.clear()
        CreateInvoiceDialog.update_totals(form)
        form.save_button.setEnabled.assert_called_with(False)

    def test_changed_promotion_requires_new_payment(self):
        form = self.form
        form.service.create_invoice.side_effect = PromotionChangedError()
        with patch(self.dialog_module + ".QMessageBox") as messages:
            CreateInvoiceDialog.save_invoice(form)
        form.cash_input.clear.assert_called_once_with()
        form._load_promotions.assert_called_once_with()
        messages.warning.assert_called_once()
        form.accept.assert_not_called()
        self.assertIsNone(form.saved_invoice_code)
        self.assertIn("SP01", form.cart)

    def test_successful_save_cannot_be_repeated(self):
        form = self.form
        form.service.create_invoice.return_value = "HD01"
        with patch(self.dialog_module + ".QMessageBox") as messages:
            CreateInvoiceDialog.save_invoice(form)
            CreateInvoiceDialog.save_invoice(form)
        form.service.create_invoice.assert_called_once()
        self.assertEqual(form.saved_invoice_code, "HD01")
        messages.information.assert_called_once()
        form.accept.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
