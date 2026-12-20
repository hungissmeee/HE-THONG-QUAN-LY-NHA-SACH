"""Repository SQL và transaction cho nghiệp vụ hóa đơn bán hàng."""

from decimal import Decimal

from core.sql_support import (
    assert_employee_identity, resolve_connection, restore_and_activate_product,
)


class HoaDonRepository:
    """Truy vấn, xác thực và ghi nhận hóa đơn; độc lập với PySide6."""

    def __init__(self, connection_source):
        self.connection_source = connection_source

    def _connection(self):
        return resolve_connection(self.connection_source)

    def get_employee_and_active_shift(self, username, is_admin=False):
        """Lấy hồ sơ nhân viên và ca hiện tại; Admin được phép không có hồ sơ/ca."""
        conn = self._connection()
        cursor = conn.cursor()
        try:
            if is_admin:
                cursor.execute("""
                    SELECT MANV, TENNV, VAITRO
                    FROM dbo.NHAN_VIEN WHERE MANV = ?
                """, username)
                row = cursor.fetchone()
                return {
                    "employee": {
                        "manv": row[0] if row else None,
                        "tennv": (row[1] or row[0]) if row else "Admin",
                        "vaitro": row[2] if row else "Quản trị hệ thống",
                    },
                    "active_shift": None,
                }

            cursor.execute("""
                SELECT TOP 1
                    NV.MANV, NV.TENNV, NV.VAITRO,
                    C.MACA, C.SOCA, C.NGAYLAM, C.TGMO, C.TGDONG
                FROM dbo.NHAN_VIEN NV
                INNER JOIN dbo.LAMCA L ON L.MANV = NV.MANV
                INNER JOIN dbo.CA_LAM_VIEC C ON C.MACA = L.MACA
                WHERE NV.MANV = ?
                  AND CAST(C.NGAYLAM AS date) = CAST(SYSDATETIME() AS date)
                  AND CAST(SYSDATETIME() AS time) >= C.TGMO
                  AND CAST(SYSDATETIME() AS time) < C.TGDONG
                  AND C.TMCUOICA IS NULL
                ORDER BY C.SOCA
            """, username)
            row = cursor.fetchone()
            if row is None:
                raise PermissionError(
                    "Bạn chưa đăng ký ca đang diễn ra. Chỉ nhân viên thuộc ca hiện tại mới được lập hóa đơn."
                )
            return {
                "employee": {"manv": row[0], "tennv": row[1], "vaitro": row[2]},
                "active_shift": {
                    "maca": row[3], "soca": row[4], "ngaylam": row[5],
                    "tgmo": row[6], "tgdong": row[7],
                },
            }
        finally:
            cursor.close()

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

    def list_invoices(self, start_date, end_date, keyword=""):
        conn = self._connection()
        cursor = conn.cursor()
        try:
            sql = """
                SELECT
                    HD.MAHD, HD.NGAYLAP, HD.MANV, NV.TENNV,
                    HD.MACA, C.SOCA, HD.TIENKHACHDUA,
                    COALESCE(SUM(CT.DONGIA * CT.SOLUONG), 0)
                        - ROUND(
                            COALESCE(SUM(CT.DONGIA * CT.SOLUONG), 0)
                                * COALESCE(KM.TYLEGIAM, 0) / 100.0,
                            2
                        ) AS TOTAL_AMOUNT,
                    HD.TRANGTHAI
                FROM dbo.HOA_DON HD
                LEFT JOIN dbo.NHAN_VIEN NV ON NV.MANV = HD.MANV
                LEFT JOIN dbo.CA_LAM_VIEC C ON C.MACA = HD.MACA
                LEFT JOIN dbo.CHI_TIET_HOA_DON CT ON CT.MAHD = HD.MAHD
                LEFT JOIN dbo.CHUONG_TRINH_KM KM ON KM.MAKM = HD.MAKM
                WHERE HD.NGAYLAP >= ?
                  AND HD.NGAYLAP < DATEADD(DAY, 1, CAST(? AS date))
            """
            params = [start_date, end_date]
            keyword = str(keyword or "").strip()
            if keyword:
                like = f"%{keyword}%"
                sql += """
                    AND (
                        HD.MAHD LIKE ? OR HD.MANV LIKE ? OR NV.TENNV LIKE ?
                        OR CONVERT(NVARCHAR(20), HD.MACA) LIKE ?
                        OR CONVERT(NVARCHAR(20), C.SOCA) LIKE ?
                        OR KM.MAKM LIKE ? OR KM.TENKM LIKE ?
                        OR EXISTS (
                            SELECT 1
                            FROM dbo.CHI_TIET_HOA_DON CT_SEARCH
                            INNER JOIN dbo.SAN_PHAM SP_SEARCH
                                ON SP_SEARCH.MASP = CT_SEARCH.MASP
                            WHERE CT_SEARCH.MAHD = HD.MAHD
                              AND (CT_SEARCH.MASP LIKE ? OR SP_SEARCH.TENSP LIKE ?)
                        )
                    )
                """
                params.extend([like] * 9)
            sql += """
                GROUP BY HD.MAHD, HD.NGAYLAP, HD.MANV, NV.TENNV,
                         HD.MACA, C.SOCA, HD.TIENKHACHDUA, HD.TRANGTHAI,
                         KM.TYLEGIAM
                ORDER BY HD.NGAYLAP DESC, HD.MAHD DESC
            """
            cursor.execute(sql, *params)
            return [tuple(row) for row in cursor.fetchall()]
        finally:
            cursor.close()

    def get_invoice_detail(self, invoice_code):
        conn = self._connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT
                    HD.MAHD, HD.NGAYLAP, HD.TIENKHACHDUA,
                    HD.TRANGTHAI, HD.MANV, NV.TENNV, NV.VAITRO,
                    HD.MACA, C.SOCA, C.NGAYLAM, C.TGMO, C.TGDONG,
                    HD.MAKM, KM.TENKM, KM.TYLEGIAM
                FROM dbo.HOA_DON HD
                LEFT JOIN dbo.NHAN_VIEN NV ON NV.MANV = HD.MANV
                LEFT JOIN dbo.CA_LAM_VIEC C ON C.MACA = HD.MACA
                LEFT JOIN dbo.CHUONG_TRINH_KM KM ON KM.MAKM = HD.MAKM
                WHERE HD.MAHD = ?
            """, invoice_code)
            row = cursor.fetchone()
            if row is None:
                raise LookupError("Không tìm thấy hóa đơn.")
            header = dict(zip(
                ("mahd", "ngaylap", "cash", "status", "manv", "tennv", "vaitro",
                 "maca", "soca", "ngaylam", "tgmo", "tgdong", "makm", "tenkm",
                 "discount_rate"),
                row,
            ))
            cursor.execute("""
                SELECT CT.MASP, SP.TENSP, SP.DVT,
                       CT.DONGIA, CT.SOLUONG, CT.VAT
                FROM dbo.CHI_TIET_HOA_DON CT
                LEFT JOIN dbo.SAN_PHAM SP ON SP.MASP = CT.MASP
                WHERE CT.MAHD = ?
                ORDER BY CT.MASP
            """, invoice_code)
            items = []
            for item in cursor.fetchall():
                items.append({
                    "masp": item[0],
                    "tensp": item[1] or "(Sản phẩm đã ngừng lưu thông)",
                    "dvt": item[2],
                    "price": item[3],
                    "quantity": item[4],
                    "vat": item[5],
                })
            return {"header": header, "items": items}
        finally:
            cursor.close()
