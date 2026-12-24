"""Repository SQL/transaction cho nghiệp vụ đổi trả."""

from decimal import Decimal

from core.sql_support import resolve_connection, restore_and_activate_product

class ReturnRepository:
    """Đọc/ghi phiếu đổi trả và đảo kho trong transaction."""

    def __init__(self, connection_source):
        self.connection_source = connection_source

    def _connection(self):
        return resolve_connection(self.connection_source)

    @staticmethod
    def ensure_manager(cursor, username, is_admin=False):
        """Xác nhận quyền từ SQL role và hồ sơ nhân viên; Admin được miễn hồ sơ."""
        cursor.execute("""
            SELECT CASE
                WHEN USER_NAME() = N'admin' THEN 1
                WHEN IS_ROLEMEMBER(N'rl_QuanLy') = 1
                 AND EXISTS (
                     SELECT 1 FROM dbo.NHAN_VIEN
                     WHERE MANV = USER_NAME()
                       AND MANV = ? AND VAITRO = N'Quản lý'
                 )
                THEN 1 ELSE 0
            END
        """, str(username or "").strip())
        row = cursor.fetchone()
        if row is None or int(row[0] or 0) != 1:
            raise PermissionError(
                "Chỉ tài khoản Quản lý/Admin được xử lý đổi trả."
            )
        return "admin" if str(username or "").strip().casefold() == "admin" else str(username or "").strip()

    def get_employee_role(self, username):
        if str(username or "").strip().casefold() == "admin":
            return ""
        conn = self._connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT VAITRO FROM dbo.NHAN_VIEN WHERE MANV = ?",
                username,
            )
            row = cursor.fetchone()
            return str(row[0] or "").strip() if row else ""
        finally:
            cursor.close()


    def list_returns(self, start_date, end_date, keyword=""):
        conn = self._connection()
        cursor = conn.cursor()
        try:
            sql = """
                SELECT
                    PDT.MAPDT, PDT.NGAY_DOI_TRA, COALESCE(PDT.MAHD, ''),
                    COALESCE(NV.TENNV, PDT.MANV, ''), COALESCE(PDT.LY_DO, ''),
                    COALESCE(CT.TONG_SOLUONG, 0), COALESCE(PDT.TONG_TIEN_HOAN, 0)
                FROM dbo.PHIEU_DOI_TRA PDT
                LEFT JOIN dbo.NHAN_VIEN NV ON NV.MANV = PDT.MANV
                OUTER APPLY (
                    SELECT SUM(COALESCE(CTDT.SOLUONG, 0)) AS TONG_SOLUONG
                    FROM dbo.CHI_TIET_DOI_TRA CTDT
                    WHERE CTDT.MAPDT = PDT.MAPDT
                ) CT
                WHERE PDT.NGAY_DOI_TRA >= CONVERT(date, ?)
                  AND PDT.NGAY_DOI_TRA < DATEADD(day, 1, CONVERT(date, ?))
            """
            params = [start_date, end_date]
            keyword = str(keyword or "").strip()
            if keyword:
                like = f"%{keyword}%"
                sql += """
                    AND (
                        PDT.MAPDT LIKE ? OR PDT.MAHD LIKE ?
                        OR PDT.MANV LIKE ? OR NV.TENNV LIKE ?
                        OR PDT.LY_DO LIKE ?
                    )
                """
                params.extend([like] * 5)
            sql += " ORDER BY PDT.NGAY_DOI_TRA DESC, PDT.MAPDT DESC"
            cursor.execute(sql, *params)
            return [tuple(row) for row in cursor.fetchall()]
        finally:
            cursor.close()

