"""Service nghiệp vụ hồ sơ nhân viên và tài khoản."""

import re

from core.nhan_vien.repository import NhanVienRepository, ROLE_MAP


class NhanVienService:
    def __init__(self, repository):
        if not isinstance(repository, NhanVienRepository):
            raise TypeError("repository phải là NhanVienRepository.")
        self.repository = repository

    def list_employees(self, keyword=""):
        return self.repository.list_employees(str(keyword or "").strip())

    def get_employee(self, employee_code):
        code = str(employee_code or "").strip()
        if not code:
            raise ValueError("Mã nhân viên không hợp lệ.")
        employee = self.repository.get_employee(code)
        if employee is None:
            raise LookupError("Không tìm thấy nhân viên.")
        return employee

