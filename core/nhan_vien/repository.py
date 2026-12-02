"""Repository hồ sơ nhân viên và tài khoản SQL Server.

Các thao tác quản trị Login/User chỉ dành cho phiên Desktop đăng nhập bằng
tài khoản admin. Không expose trực tiếp các thao tác này thành API Web.
"""

from core.sql_support import resolve_connection


ROLE_MAP = {
    "Quản lý": "rl_QuanLy",
    "Thu ngân": "rl_ThuNgan",
    "Nhân viên kho": "rl_NhanVienKho",
    "Kế toán": "rl_KeToan",
}
ROLE_DISPLAY_MAP = {sql_role: display for display, sql_role in ROLE_MAP.items()}


class NhanVienRepository:
    """SQL access cho NHAN_VIEN và SQL Server Login/Database User."""

    def __init__(self, connection_source):
        self.connection_source = connection_source

    def _connection(self):
        return resolve_connection(self.connection_source)

    def _require_admin(self):
        username = str(getattr(self.connection_source, "username", "") or "")
        if username.strip().casefold() != "admin":
            raise PermissionError("Chỉ tài khoản admin được thực hiện chức năng này!")
        return self._connection()



    def list_employees(self, keyword=""):
        conn = self._connection()
        cursor = conn.cursor()
        try:
            keyword = str(keyword or "").strip()
            pattern = f"%{keyword}%"
            cursor.execute("""
                SELECT MANV, TENNV, VAITRO, SDT
                FROM dbo.NHAN_VIEN
                WHERE MANV LIKE ? OR TENNV LIKE ?
                ORDER BY MANV
            """, pattern, pattern)
            return [tuple(row) for row in cursor.fetchall()]
        finally:
            cursor.close()

    def get_employee(self, employee_code):
        conn = self._connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT MANV, TENNV, VAITRO, SDT
                FROM dbo.NHAN_VIEN
                WHERE MANV = ?
            """, employee_code)
            row = cursor.fetchone()
            return tuple(row) if row else None
        finally:
            cursor.close()

