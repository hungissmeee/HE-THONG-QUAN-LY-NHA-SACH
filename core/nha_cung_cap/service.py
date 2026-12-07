"""Service kiểm tra dữ liệu và điều phối nghiệp vụ nhà cung cấp."""

from core.nha_cung_cap.repository import NhaCungCapRepository


class NhaCungCapService:
    """Nghiệp vụ nhà cung cấp dùng chung cho Desktop và Backend."""

    def __init__(self, repository):
        if not isinstance(repository, NhaCungCapRepository):
            raise TypeError("repository phải là NhaCungCapRepository.")
        self.repository = repository

    def get_employee_role(self, username):
        return self.repository.get_employee_role(username)

    def list_suppliers(self, keyword="", show_inactive=False):
        return self.repository.list_suppliers(keyword, show_inactive)

    def get_supplier(self, supplier_code):
        code = str(supplier_code or "").strip()
        if not code:
            raise ValueError("Mã nhà cung cấp không hợp lệ.")
        return self.repository.get_supplier(code)