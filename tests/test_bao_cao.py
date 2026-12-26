"""Unit tests for bao cao functionality."""

import unittest
from tests._test_support import *


class FakeReportRepository(BaoCaoRepository):
    def __init__(self):
        self.calls = []

    def employees(self):
        self.calls.append(("employees",))
        return [("NV01", "Thu ngân 1")]

    def daily_sales_report(self, start, end, employee=None, keyword=""):
        self.calls.append(("daily_sales_report", start, end, employee, keyword))
        return []

    def sales_by_period_report(self, start, end, period="day"):
        self.calls.append(("sales_by_period_report", start, end, period))
        return []

    def sales_by_employee_report(self, start, end, keyword=""):
        self.calls.append(("sales_by_employee_report", start, end, keyword))
        return []

    def sales_by_product_report(self, start, end, keyword=""):
        self.calls.append(("sales_by_product_report", start, end, keyword))
        return []

    def promotion_report(self, start, end, keyword=""):
        self.calls.append(("promotion_report", start, end, keyword))
        return []


class ReportServiceTests(unittest.TestCase):
    def setUp(self):
        self.repository = FakeReportRepository()
        self.service = BaoCaoService(self.repository)

    def test_service_exposes_defined_report_methods(self):
        for method in (
            "daily_sales_report",
            "sales_by_period_report",
            "sales_by_employee_report",
            "sales_by_product_report",
            "promotion_report",
        ):
            self.assertTrue(callable(getattr(self.service, method)))
        self.assertFalse(hasattr(self.service, "fetch_all"))
        self.assertFalse(hasattr(self.service, "fetch_one"))

    def test_report_service_validates_date_range(self):
        with self.assertRaisesRegex(ValueError, "không được lớn hơn"):
            self.service.daily_sales_report("2026-12-02", "2026-12-01")

    def test_report_service_rejects_invalid_date(self):
        with self.assertRaisesRegex(ValueError, "không hợp lệ"):
            self.service.promotion_report("today", "2026-12-01")

    def test_daily_sales_passes_employee_and_keyword_filters(self):
        self.service.daily_sales_report(
            "2026-11-01", "2026-11-30", "NV01", "HD001"
        )
        self.assertEqual(
            self.repository.calls[-1],
            ("daily_sales_report", "2026-11-01", "2026-11-30", "NV01", "HD001"),
        )

    def test_period_report_accepts_only_supported_periods(self):
        for period in ("day", "month", "year"):
            self.service.sales_by_period_report("2026-01-01", "2026-01-31", period)
        self.assertEqual(
            self.repository.calls[-3:],
            [
                ("sales_by_period_report", "2026-01-01", "2026-01-31", "day"),
                ("sales_by_period_report", "2026-01-01", "2026-01-31", "month"),
                ("sales_by_period_report", "2026-01-01", "2026-01-31", "year"),
            ],
        )
        with self.assertRaisesRegex(ValueError, "thời gian"):
            self.service.sales_by_period_report(
                "2026-01-01", "2026-01-31", "day; DROP TABLE HOA_DON"
            )

    def test_keyword_length_is_limited(self):
        with self.assertRaisesRegex(ValueError, "100 ký tự"):
            self.service.sales_by_product_report(
                "2026-01-01", "2026-01-31", "x" * 101
            )

    def test_employee_and_promotion_reports_delegate_with_validated_dates(self):
        self.service.sales_by_employee_report("2026-01-01", "2026-01-31", "NV01")
        self.service.promotion_report("2026-01-01", "2026-01-31", "KM01")
        self.assertEqual(
            self.repository.calls[-2:],
            [
                ("sales_by_employee_report", "2026-01-01", "2026-01-31", "NV01"),
                ("promotion_report", "2026-01-01", "2026-01-31", "KM01"),
            ],
        )

    def test_daily_sales_sql_uses_invoice_level_refund_total_and_outer_alias(self):
        class CaptureRepository(BaoCaoRepository):
            def __init__(self):
                self.sql = ""
                self.params = None

            def _fetch_all(self, sql, params=()):
                self.sql = sql
                self.params = params
                return []

        repository = CaptureRepository()
        repository.daily_sales_report(
            "2026-01-01", "2026-01-31", "NV01", "HD"
        )
        self.assertIn("ReturnHeaders AS", repository.sql)
        self.assertIn("I.TENNV LIKE ?", repository.sql)
        self.assertNotIn("NV.TENNV LIKE ?", repository.sql)
        self.assertIn("SUM(COALESCE(TONG_TIEN_HOAN, 0))", repository.sql)
        self.assertNotIn("ReturnLines AS", repository.sql)
        self.assertNotIn("SO_PHIEU_TRA", repository.sql)
        self.assertEqual(
            repository.params,
            ("2026-01-01", "2026-01-31", "NV01",
             "%HD%", "%HD%", "%HD%", "%HD%"),
        )

    def test_daily_sales_projection_matches_pos_report_column_order(self):
        class CaptureRepository(BaoCaoRepository):
            def __init__(self):
                self.sql = ""
                self.params = None

            def _fetch_all(self, sql, params=()):
                self.sql = sql
                self.params = params
                return []

        repository = CaptureRepository()
        repository.daily_sales_report("2026-01-01", "2026-01-31", None, "NV01")
        select = repository.sql.split("FROM InvoiceLines I", 1)[0]
        ordered_tokens = [
            "SELECT I.MAHD, I.NGAYLAP, I.SO_LUONG, I.TIEN_HANG,",
            "ROUND(I.TIEN_HANG * I.TYLEGIAM / 100.0, 2)",
            "AS THUC_THU",
            "COALESCE(RH.TIEN_HOAN, 0)",
            "AS DOANH_THU_SAU_HOAN",
            "I.TENNV,",
            "N'Bán hàng'",
        ]
        positions = [select.index(token) for token in ordered_tokens]
        self.assertEqual(positions, sorted(positions))
        self.assertNotIn("AS TIEN_THUA", select)
        self.assertNotIn("SO_DONG", select)
        self.assertEqual(
            repository.params,
            ("2026-01-01", "2026-01-31",
             "%NV01%", "%NV01%", "%NV01%", "%NV01%"),
        )

    def test_sales_product_projection_matches_product_report_column_order(self):
        class CaptureRepository(BaoCaoRepository):
            def __init__(self):
                self.sql = ""
                self.params = ()

            def _fetch_all(self, sql, params=()):
                self.sql = sql
                self.params = params
                return []

        repository = CaptureRepository()
        repository.sales_by_product_report("2026-01-01", "2026-01-31")
        select = repository.sql.split("FROM dbo.SAN_PHAM SP", 1)[0]
        self.assertIn(
            "SELECT SP.MASP, COALESCE(SP.TENSP, N''), COALESCE(SP.DVT, N''),",
            select,
        )
        self.assertIn(
            "COALESCE(SP.BARCODE, N''), COALESCE(BK.ISBN, N'')",
            select,
        )
        self.assertIn("InvoiceLineBase AS", repository.sql)
        self.assertIn("InvoiceLineRunning AS", repository.sql)
        self.assertIn("InvoiceLineDiscount AS", repository.sql)
        self.assertIn("AllocatedDiscount AS", repository.sql)
        self.assertIn(
            "ROUND(TIEN_HANG_HD * TYLEGIAM / 100.0, 2) AS TIEN_GIAM_HD",
            repository.sql,
        )
        self.assertIn("TIEN_HANG_LUY_KE", repository.sql)
        self.assertIn("TIEN_HANG_TRUOC", repository.sql)
        self.assertIn("CAST(TIEN_GIAM_HD AS DECIMAL(18, 2))", repository.sql)
        self.assertIn("SUM(TIEN_HANG_DONG - TIEN_GIAM_DONG) AS DOANH_THU_THUAN", repository.sql)
        self.assertIn("SUM(SO_LUONG) AS SL_BAN", repository.sql)
        self.assertNotIn(
            "COALESCE(CT.SOLUONG, 0) * COALESCE(CT.DONGIA, 0)\n                        * (1 - COALESCE(KM.TYLEGIAM, 0) / 100.0)",
            repository.sql,
        )
        self.assertEqual(repository.sql.count("?"), 4)
        self.assertEqual(
            repository.params,
            ("2026-01-01", "2026-01-31", "2026-01-01", "2026-01-31"),
        )

    def test_employee_report_does_not_multiply_return_header_amounts(self):
        class CaptureRepository(BaoCaoRepository):
            def __init__(self):
                self.sql = ""
                self.params = None

            def _fetch_all(self, sql, params=()):
                self.sql = sql
                self.params = params
                return []

        repository = CaptureRepository()
        repository.sales_by_employee_report("2026-01-01", "2026-01-31")
        self.assertIn("ReturnHeaders AS", repository.sql)
        self.assertNotIn("ReturnLines AS", repository.sql)
        self.assertIn("SUM(COALESCE(PDT.TONG_TIEN_HOAN, 0))", repository.sql)
        self.assertIn("INNER JOIN dbo.HOA_DON HD ON HD.MAHD = PDT.MAHD", repository.sql)
        self.assertIn("GROUP BY HD.MANV", repository.sql)
        self.assertEqual(
            repository.params,
            ("2026-01-01", "2026-01-31",
             "2026-01-01", "2026-01-31"),
        )


class ReportCenterTests(unittest.TestCase):
    """Kiểm tra trung tâm báo cáo thống nhất cho 5 báo cáo bán hàng."""

    def test_employee_return_totals_are_attributed_to_original_invoice_seller(self):
        import inspect
        from core.bao_cao.repository import BaoCaoRepository

        source = inspect.getsource(BaoCaoRepository.sales_by_employee_report)
        self.assertIn("SELECT HD.MANV", source)
        self.assertIn("FROM dbo.PHIEU_DOI_TRA PDT", source)
        self.assertIn("INNER JOIN dbo.HOA_DON HD ON HD.MAHD = PDT.MAHD", source)
        self.assertIn("GROUP BY HD.MANV", source)
        self.assertNotIn(
            "SELECT MANV, SUM(COALESCE(TONG_TIEN_HOAN, 0))",
            source,
        )

    def test_daily_sales_totals_skip_cancelled_invoices_without_hiding_rows(self):
        import inspect
        from types import SimpleNamespace
        from ui.bao_cao.trung_tam_bao_cao import ReportCenterPage

        valid_row = ("HD000001", None, 2, 200, 0, 200, 0, 200, "NV01", "Ca 1", "Hợp lệ", "Bán hàng")
        cancelled_row = ("HD000002", None, 3, 300, 0, 0, 0, 0, "NV01", "Ca 1", "Đã hủy", "Bán hàng")
        page = SimpleNamespace(
            current_report="daily_sales",
            rows=[valid_row, cancelled_row],
        )

        rows_for_totals = ReportCenterPage._rows_for_totals(page)
        self.assertEqual(rows_for_totals, [valid_row])
        self.assertEqual(len(page.rows), 2)

        workbook_source = inspect.getsource(ReportCenterPage._write_workbook)
        self.assertIn("SUMIF", workbook_source)
        self.assertIn("Hợp lệ", workbook_source)
        self.assertIn("self._rows_for_totals()", workbook_source)

    def test_report_center_uses_one_report_page_and_xlsx_export(self):
        import inspect
        from ui.bao_cao.trung_tam_bao_cao import ReportCenterPage, REPORTS

        self.assertTrue(callable(ReportCenterPage.refresh_data))
        self.assertTrue(callable(ReportCenterPage.export_xlsx))
        self.assertIn("daily_sales", REPORTS)
        self.assertIn("sales_time", REPORTS)
        self.assertIn("sales_employee", REPORTS)
        self.assertIn("sales_product", REPORTS)
        self.assertIn("promotion", REPORTS)
        source = inspect.getsource(ReportCenterPage.export_xlsx)
        self.assertIn(".xlsx", source)
        self.assertNotIn(".csv", source)

    def test_every_report_menu_item_has_a_report_definition(self):
        from ui.bao_cao.trung_tam_bao_cao import ReportCenterPage, REPORTS

        menu_keys = {
            key
            for _group_name, items in ReportCenterPage.GROUPS
            for key, _title in items
        }
        self.assertTrue(menu_keys)
        self.assertEqual(menu_keys - set(REPORTS), set())

    def test_report_column_orders_prioritize_operational_fields(self):
        from ui.bao_cao.trung_tam_bao_cao import REPORTS

        self.assertEqual(
            REPORTS["daily_sales"]["headers"][:6],
            [
                "Mã chứng từ", "Thời gian", "SL sản phẩm",
                "Doanh thu", "Giảm giá", "Thực thu",
            ],
        )
        self.assertNotIn("Tiền thừa", REPORTS["daily_sales"]["headers"])
        self.assertNotIn("Số dòng", REPORTS["daily_sales"]["headers"])
        self.assertEqual(len(REPORTS["daily_sales"]["headers"]), 12)
        self.assertEqual(
            REPORTS["sales_product"]["headers"][:6],
            [
                "Mã hàng", "Tên hàng", "ĐVT", "Số lượng bán",
                "Doanh số bán", "Doanh thu thuần",
            ],
        )
        self.assertEqual(
            REPORTS["sales_time"]["headers"],
            [
                "Thời gian", "SL đơn bán", "Tổng tiền hàng",
                "Giảm giá HĐ", "Doanh số", "Tiền hoàn",
                "Doanh số sau hoàn theo kỳ",
            ],
        )


class ReportSearchFunctionTests(unittest.TestCase):
    """Bộ lọc từ khóa hỗ trợ tra cứu dữ liệu báo cáo."""

    def test_daily_sales_report_keeps_keyword_filter(self):
        import inspect
        from ui.bao_cao.trung_tam_bao_cao import ReportCenterPage, REPORTS

        source = inspect.getsource(ReportCenterPage)
        self.assertIn("self.search_input = QLineEdit()", source)
        self.assertIn("daily_sales_report(start, end, None, keyword)", source)
        self.assertTrue(REPORTS["daily_sales"]["search"])


if __name__ == "__main__":
    unittest.main()