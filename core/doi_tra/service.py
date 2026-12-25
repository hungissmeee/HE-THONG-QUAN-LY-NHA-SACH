"""Service nghiệp vụ đổi trả dùng chung cho Desktop và Backend."""

from core.doi_tra.repository import ReturnRepository



class ReturnService:
    def __init__(self, repository):
        if not isinstance(repository, ReturnRepository):
            raise TypeError("repository phải là ReturnRepository.")
        self.repository = repository

    def get_employee_role(self, username):
        return self.repository.get_employee_role(username)

    def list_eligible_invoices(self):
        return self.repository.list_eligible_invoices()

    def get_invoice_items(self, invoice_code):
        code = str(invoice_code or "").strip()
        if not code:
            raise ValueError("Mã hóa đơn không hợp lệ.")
        return self.repository.get_invoice_items(code)

    def list_returns(self, start_date, end_date, keyword=""):
        if str(start_date) > str(end_date):
            raise ValueError("Ngày bắt đầu không được lớn hơn ngày kết thúc.")
        return self.repository.list_returns(start_date, end_date, keyword)

    def get_return_detail(self, return_code):
        code = str(return_code or "").strip()
        if not code:
            raise ValueError("Mã phiếu đổi trả không hợp lệ.")
        return self.repository.get_return_detail(code)

    def get_deleted_products_to_restore(self, items):
        """Kiểm tra trước các sản phẩm xóa mềm sẽ được cộng tồn khi hoàn hàng."""
        return self.repository.get_deleted_products_to_restore(items)

    @staticmethod
    def _integer(value, field):
        try:
            number = int(value)
        except (TypeError, ValueError):
            raise ValueError(f"{field} phải là số nguyên.")
        if number <= 0:
            raise ValueError(f"{field} phải lớn hơn 0.")
        return number



    def delete_return(self, return_code, username, is_admin=False):
        code = str(return_code or "").strip()
        if not code:
            raise ValueError("Mã phiếu đổi trả không hợp lệ.")
        return self.repository.delete_return(
            code, username, is_admin=is_admin
        )
