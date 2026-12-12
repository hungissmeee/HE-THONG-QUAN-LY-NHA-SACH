"""Unit tests for phieu nhap functionality."""

import unittest
from tests._test_support import *


class FakeImportRepository(PhieuNhapRepository):
    def __init__(self):
        self.created = None
        self.cancelled = None
        self.updated_header = None
        self.updated_details = None
    def create_import(self, payload):
        self.created = payload
        return "PN000001"

    def update_import_header(self, import_code, supplier_code, supplier_invoice, username, role, is_admin=False):
        self.updated_header = (import_code, supplier_code, supplier_invoice)
        return True

    def update_import_details(self, import_code, items, total, username, role, is_admin=False):
        self.updated_details = (import_code, items, total)
        return True

    def cancel_import(self, import_code, username, role, is_admin=False):
        self.cancelled = import_code
        return True


class ImportServiceTests(unittest.TestCase):
    def setUp(self):
        self.repository = FakeImportRepository()
        self.service = PhieuNhapService(self.repository)

    def valid_payload(self):
        return {
            "supplier_code": "NCC001",
            "supplier_invoice": "HD-01",
            "employee_code": "NV001",
            "import_type": "Nhập mua",
            "items": [
                {"product_code": "SP001", "quantity": 2, "price": "100.25", "vat": "8"},
                {"product_code": "SP002", "quantity": 1, "price": "50", "vat": "0"},
            ],
        }


if __name__ == "__main__":
    unittest.main()
