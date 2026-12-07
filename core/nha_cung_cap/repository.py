"""Repository SQL cho phân hệ nhà cung cấp."""

from core.sql_support import resolve_connection


class NhaCungCapRepository:
    """Truy cập dữ liệu nhà cung cấp; không phụ thuộc giao diện Desktop."""

    def __init__(self, connection_source):
        self.connection_source = connection_source

    def get_employee_role(self, username):
        if (username or "").strip().casefold() == "admin":
            return "Quản lý"
        if not (username or "").strip():
            return ""
        conn = resolve_connection(self.connection_source)
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT VAITRO FROM dbo.NHAN_VIEN WHERE MANV = ?",
                username.strip()
            )
            row = cursor.fetchone()
            return str(row[0] or "") if row else ""
        finally:
            cursor.close()

    def list_suppliers(self, keyword="", show_inactive=False):
        """Lấy danh sách theo từ khóa và tùy chọn hiển thị nhà cung cấp ngừng hoạt động."""
        conn = resolve_connection(self.connection_source)
        cursor = conn.cursor()
        try:
            sql = """
                SELECT MANCC, TENNCC, SDT, DIACHI, MST, ISNULL(IS_DELETED, 0)
                FROM dbo.NHA_CUNG_CAP
                WHERE 1 = 1
            """
            params = []
            if not show_inactive:
                sql += " AND ISNULL(IS_DELETED, 0) = 0"
            keyword = str(keyword or "").strip()
            if keyword:
                like = f"%{keyword}%"
                sql += """
                    AND (
                        MANCC LIKE ? OR TENNCC LIKE ? OR SDT LIKE ?
                        OR DIACHI LIKE ? OR MST LIKE ?
                    )
                """
                params.extend([like] * 5)
            sql += """
                ORDER BY
                    CASE WHEN ISNULL(IS_DELETED, 0) = 0 THEN 0 ELSE 1 END,
                    TENNCC, MANCC
            """
            cursor.execute(sql, *params)
            return [tuple(row) for row in cursor.fetchall()]
        finally:
            cursor.close()

    def get_supplier(self, supplier_code):
        conn = resolve_connection(self.connection_source)
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT MANCC, TENNCC, SDT, DIACHI, MST, ISNULL(IS_DELETED, 0)
                FROM dbo.NHA_CUNG_CAP
                WHERE MANCC = ?
            """, supplier_code)
            row = cursor.fetchone()
            return tuple(row) if row else None
        finally:
            cursor.close()
