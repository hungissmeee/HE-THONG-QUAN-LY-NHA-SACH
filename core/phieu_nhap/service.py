"""Service nghiệp vụ phiếu nhập kho dùng chung cho Desktop và Backend."""

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from core.phieu_nhap.repository import PhieuNhapRepository


class PhieuNhapService:
    def __init__(self, repository):
        if not isinstance(repository, PhieuNhapRepository):
            raise TypeError("repository phải là PhieuNhapRepository.")
        self.repository = repository

    def get_employee(self, username, is_admin=False):
        return self.repository.get_employee(username, is_admin)

    def list_suppliers_for_import(self):
        return self.repository.list_suppliers_for_import()

    def list_products_for_import(self):
        return self.repository.list_products_for_import()

    def list_imports(self, start_date, end_date, keyword=""):
        if start_date > end_date:
            raise ValueError("Ngày bắt đầu không được lớn hơn ngày kết thúc.")
        return self.repository.list_imports(start_date, end_date, keyword)
