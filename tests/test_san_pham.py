"""Unit tests for san pham va danh muc functionality."""

import unittest
from tests._test_support import *


class FakeProductRepository(SanPhamRepository):
    """Repository giả để kiểm tra service mà không mở kết nối database."""

    def __init__(self):
        self.saved = None

    def save_product(self, data, product_code=None):
        self.saved = (data, product_code)
        return product_code or "SP001"


class ProductServiceTests(unittest.TestCase):
    def setUp(self):
        self.repository = FakeProductRepository()
        self.service = SanPhamService(self.repository)

    def valid_book(self):
        return {
            "tensp": "Sách kiểm thử",
            "dvt": "Quyển",
            "giaban": "125000.50",
            "vat": "8",
            "barcode": "8930000000001",
            "product_type": "book",
            "isbn": "9786040000000",
            "namxb": "2025",
            "manxb": "NXB001",
            "authors": ["TG001", "TG001", "TG002"],
            "genres": ["TL001"],
        }

    def test_save_book_normalizes_values(self):
        code = self.service.save_product(self.valid_book())
        self.assertEqual(code, "SP001")
        payload, product_code = self.repository.saved
        self.assertIsNone(product_code)
        self.assertEqual(payload["giaban"], Decimal("125000.50"))
        self.assertEqual(payload["vat"], Decimal("8"))
        self.assertEqual(payload["authors"], ["TG001", "TG002"])
        self.assertEqual(payload["genres"], ["TL001"])

    def test_save_edit_passes_existing_product_code(self):
        code = self.service.save_product(self.valid_book(), product_code="SP023")
        self.assertEqual(code, "SP023")
        self.assertEqual(self.repository.saved[1], "SP023")

    def test_rejects_missing_name(self):
        data = self.valid_book()
        data["tensp"] = "  "
        with self.assertRaisesRegex(ValueError, "tên sản phẩm"):
            self.service.save_product(data)

    def test_rejects_negative_price(self):
        data = self.valid_book()
        data["giaban"] = "-1"
        with self.assertRaisesRegex(ValueError, "Giá bán"):
            self.service.save_product(data)

    def test_rejects_vat_above_100(self):
        data = self.valid_book()
        data["vat"] = "101"
        with self.assertRaisesRegex(ValueError, "VAT"):
            self.service.save_product(data)

    def test_rejects_missing_publisher_for_book(self):
        data = self.valid_book()
        data["manxb"] = None
        with self.assertRaisesRegex(ValueError, "nhà xuất bản"):
            self.service.save_product(data)

    def test_rejects_missing_brand_for_other_product(self):
        data = self.valid_book()
        data["product_type"] = "other"
        data["math"] = ""
        with self.assertRaisesRegex(ValueError, "thương hiệu"):
            self.service.save_product(data)

    def test_other_product_preserves_manufacturing_date(self):
        data = self.valid_book()
        data["product_type"] = "other"
        data["math"] = "TH001"
        data["ngaysx"] = date(2026, 1, 2)
        self.service.save_product(data)
        self.assertEqual(self.repository.saved[0]["ngaysx"], date(2026, 1, 2))



class ProductLookupTests(unittest.TestCase):
    """Kiểm thử tra cứu sản phẩm bằng mã sản phẩm, barcode và ISBN."""

    def setUp(self):
        self.products = {
            "SP001": {
                "tensp": "Yuru Camp - Tập 1",
                "barcode": "8931234567890",
                "isbn": "9786041234567",
            },
            "SP002": {
                "tensp": "Sổ tay",
                "barcode": "8939876543210",
                "isbn": "",
            },
        }

    def test_lookup_by_exact_barcode(self):
        self.assertEqual(
            find_matching_product_codes(self.products, "8931234567890"),
            ["SP001"],
        )

    def test_lookup_book_by_exact_isbn(self):
        self.assertEqual(
            find_matching_product_codes(self.products, "9786041234567"),
            ["SP001"],
        )

    def test_lookup_by_partial_barcode(self):
        self.assertEqual(
            find_matching_product_codes(self.products, "893987"),
            ["SP002"],
        )

    def test_lookup_ignores_case_and_outer_spaces(self):
        self.assertEqual(
            find_matching_product_codes(self.products, "  yuru camp  "),
            ["SP001"],
        )

    def test_empty_lookup_returns_no_products(self):
        self.assertEqual(find_matching_product_codes(self.products, "  "), [])


class CatalogAddDialogTests(unittest.TestCase):
    """Kiểm thử popup thêm danh mục dùng chung."""


class ProductInputValidationTests(unittest.TestCase):
    """Kiểm thử các quy tắc chuyển đổi số và kiểm tra dữ liệu đầu vào."""

    def test_product_decimal_accepts_comma_decimal_separator(self):
        self.assertEqual(
            ProductFormDialog.parse_decimal("12,50", "Giá bán"),
            Decimal("12.50"),
        )

    def test_product_decimal_rejects_negative_value(self):
        with self.assertRaisesRegex(ValueError, "không được âm"):
            ProductFormDialog.parse_decimal("-1", "Giá bán")


if __name__ == "__main__":
    unittest.main()
