"""Service nghiệp vụ hóa đơn bán hàng dùng chung cho Desktop và Backend."""

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from core.hoa_don.repository import HoaDonRepository


MONEY_QUANT = Decimal("0.01")


class HoaDonService:
    def __init__(self, repository):
        if not isinstance(repository, HoaDonRepository):
            raise TypeError("repository phải là HoaDonRepository.")
        self.repository = repository

    @staticmethod
    def _decimal(value, field, allow_zero=True):
        try:
            result = Decimal(str(value))
        except (TypeError, ValueError, InvalidOperation):
            raise ValueError(f"{field} phải là số hợp lệ.")
        if not result.is_finite() or result < 0 or (not allow_zero and result == 0):
            raise ValueError(f"{field} không hợp lệ.")
        return result

    def get_employee_and_active_shift(self, username, is_admin=False):
        return self.repository.get_employee_and_active_shift(username, is_admin)

    def get_employee_role(self, username):
        return self.repository.get_employee_role(username)

    def list_invoices(self, start_date, end_date, keyword=""):
        if str(start_date) > str(end_date):
            raise ValueError("Ngày bắt đầu không được lớn hơn ngày kết thúc.")
        return self.repository.list_invoices(start_date, end_date, keyword)

    def get_invoice_detail(self, invoice_code):
        code = str(invoice_code or "").strip()
        if not code:
            raise ValueError("Mã hóa đơn không hợp lệ.")
        return self.repository.get_invoice_detail(code)