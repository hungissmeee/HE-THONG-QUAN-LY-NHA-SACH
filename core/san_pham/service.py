"""Service nghiệp vụ sản phẩm dùng chung cho Desktop và Backend."""

from decimal import Decimal, InvalidOperation

from core.san_pham.repository import SanPhamRepository


class SanPhamService:
    """Kiểm tra dữ liệu đầu vào và điều phối thao tác sản phẩm."""

    def __init__(self, repository):
        if not isinstance(repository, SanPhamRepository):
            raise TypeError("repository phải là SanPhamRepository.")
        self.repository = repository

    def list_products(self, keyword=""):
        return self.repository.list_products(keyword)

    def get_permissions(self):
        return self.repository.get_permissions()


    @staticmethod
    def _decimal(value, field_name):
        try:
            number = Decimal(str(value))
        except (InvalidOperation, TypeError, ValueError):
            raise ValueError(f"{field_name} phải là số hợp lệ.")
        if not number.is_finite() or number < 0:
            raise ValueError(f"{field_name} phải là số không âm hợp lệ.")
        return number

