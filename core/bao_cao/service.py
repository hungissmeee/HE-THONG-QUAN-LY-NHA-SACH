"""Service xác thực tham số cho trung tâm báo cáo POS."""

from datetime import date

from core.bao_cao.repository import BaoCaoRepository


class BaoCaoService:
    """Facade chỉ cho phép gọi các báo cáo đã định nghĩa."""

    def __init__(self, repository):
        if not isinstance(repository, BaoCaoRepository):
            raise TypeError("repository phải là BaoCaoRepository.")
        self.repository = repository

    @staticmethod
    def validate_dates(start_date, end_date):
        try:
            start = date.fromisoformat(str(start_date))
            end = date.fromisoformat(str(end_date))
        except (TypeError, ValueError):
            raise ValueError("Khoảng ngày báo cáo không hợp lệ.")
        if start > end:
            raise ValueError("Ngày bắt đầu không được lớn hơn ngày kết thúc.")
        return start.isoformat(), end.isoformat()

    @staticmethod
    def _keyword(value):
        value = str(value or "").strip()
        if len(value) > 100:
            raise ValueError("Từ khóa tìm kiếm không được vượt quá 100 ký tự.")
        return value

    def employees(self):
        return self.repository.employees()

