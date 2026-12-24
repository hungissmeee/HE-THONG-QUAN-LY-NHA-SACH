"""Service nghiệp vụ đổi trả dùng chung cho Desktop và Backend."""

from core.doi_tra.repository import ReturnRepository


class ReturnService:
    def __init__(self, repository):
        if not isinstance(repository, ReturnRepository):
            raise TypeError("repository phải là ReturnRepository.")
        self.repository = repository

    def get_employee_role(self, username):
        return self.repository.get_employee_role(username)


    def list_returns(self, start_date, end_date, keyword=""):
        if str(start_date) > str(end_date):
            raise ValueError("Ngày bắt đầu không được lớn hơn ngày kết thúc.")
        return self.repository.list_returns(start_date, end_date, keyword)


    @staticmethod
    def _integer(value, field):
        try:
            number = int(value)
        except (TypeError, ValueError):
            raise ValueError(f"{field} phải là số nguyên.")
        if number <= 0:
            raise ValueError(f"{field} phải lớn hơn 0.")
        return number
