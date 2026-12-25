"""Kiểm tra tham số và điều phối các báo cáo kho."""

from datetime import date, datetime

from core.kho.repository import KhoRepository


REPORT_ROLES = frozenset({"quản lý", "kế toán"})


def _as_date(value, field_name):
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value).strip())
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} không hợp lệ; định dạng yêu cầu YYYY-MM-DD.")


class KhoService:
    """Service báo cáo tồn kho dùng chung cho các giao diện của dự án."""

    def __init__(self, repository):
        if not isinstance(repository, KhoRepository):
            raise TypeError("repository phải là KhoRepository.")
        self.repository = repository

    def list_current_inventory(self, keyword="", min_stock=None, status=None):
        threshold = None
        if min_stock not in (None, ""):
            try:
                threshold = int(min_stock)
            except (TypeError, ValueError):
                raise ValueError("Ngưỡng tồn phải là số nguyên không âm.")
            if threshold < 0:
                raise ValueError("Ngưỡng tồn phải là số nguyên không âm.")
        normalized_status = str(status or "").strip()
        if normalized_status and normalized_status.casefold() not in {
            "tất cả", "tat ca", "all", "còn hàng", "con hang", "in_stock",
            "hết hàng", "het hang", "out_of_stock", "dưới ngưỡng", "duoi nguong", "below_threshold",
        }:
            raise ValueError("Trạng thái tồn kho không hợp lệ.")
        if normalized_status.casefold() in {"dưới ngưỡng", "duoi nguong", "below_threshold"} and threshold is None:
            raise ValueError("Cần nhập ngưỡng tồn khi lọc trạng thái dưới ngưỡng.")
        return self.repository.list_current_inventory(
            keyword=str(keyword or "").strip(), min_stock=threshold,
            status=None if normalized_status.casefold() in {"tất cả", "tat ca", "all"} else normalized_status,
        )

    @staticmethod
    def _validate_period(start_date, end_date):
        start = _as_date(start_date, "Ngày bắt đầu")
        end = _as_date(end_date, "Ngày kết thúc")
        if start > end:
            raise ValueError("Ngày bắt đầu không được lớn hơn ngày kết thúc.")
        return start, end

    def inventory_movement_report(self, start_date, end_date):
        start, end = self._validate_period(start_date, end_date)
        return self.repository.inventory_movement_report(start, end)

    def stock_card(self, product_code, start_date, end_date):
        code = str(product_code or "").strip()
        if not code:
            raise ValueError("Vui lòng chọn sản phẩm để xem thẻ kho.")
        start, end = self._validate_period(start_date, end_date)
        return self.repository.stock_card(code, start, end)
