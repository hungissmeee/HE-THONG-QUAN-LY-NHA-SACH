"""Repository SQL cho nghiệp vụ phiếu nhập kho."""

from decimal import Decimal, ROUND_HALF_UP

from core.sql_support import resolve_connection


class PhieuNhapRepository:
    """Truy vấn và giao dịch phiếu nhập, không phụ thuộc PySide6."""

    def __init__(self, connection_source):
        self.connection_source = connection_source

    def _connection(self):
        return resolve_connection(self.connection_source)

    def get_employee(self, username, is_admin=False):
        conn = self._connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT MANV, TENNV, VAITRO
                FROM dbo.NHAN_VIEN WHERE MANV = ?
            """, username)
            row = cursor.fetchone()
            if row is None and not is_admin:
                raise LookupError(
                    "Tài khoản đăng nhập chưa có hồ sơ tương ứng trong NHAN_VIEN."
                )
            return {
                "manv": row[0] if row else None,
                "tennv": (row[1] or row[0]) if row else "Admin",
                "vaitro": (row[2] or "") if row else "Quản lý",
            }
        finally:
            cursor.close()

    def list_suppliers_for_import(self):
        conn = self._connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT MANCC, TENNCC FROM dbo.NHA_CUNG_CAP
                WHERE ISNULL(IS_DELETED, 0) = 0
                ORDER BY TENNCC, MANCC
            """)
            return [(str(r[0]), str(r[1] or "")) for r in cursor.fetchall()]
        finally:
            cursor.close()

    def list_products_for_import(self):
        conn = self._connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT SP.MASP, SP.TENSP, SP.DVT, SP.GIANHAP,
                       SP.SLTON, SP.VAT, SP.BARCODE, S.ISBN
                FROM dbo.SAN_PHAM SP
                LEFT JOIN dbo.SACH S ON S.MASP = SP.MASP
                WHERE ISNULL(SP.IS_DELETED, 0) = 0
                ORDER BY SP.TENSP, SP.MASP
            """)
            keys = ("masp", "tensp", "dvt", "price", "stock", "vat", "barcode", "isbn")
            return [dict(zip(keys, row)) for row in cursor.fetchall()]
        finally:
            cursor.close()

    def list_imports(self, start_date, end_date, keyword=""):
        conn = self._connection()
        cursor = conn.cursor()
        try:
            sql = """
                SELECT PN.MAPN, PN.NGAYNHAP, PN.MANV, NV.TENNV,
                       PN.MANCC, NCC.TENNCC, PN.LOAIPHIEUNHAP,
                       PN.SHDNCC, PN.TONGTRIGIA, ISNULL(PN.TRANGTHAI, 1)
                FROM dbo.PHIEU_NHAP PN
                LEFT JOIN dbo.NHAN_VIEN NV ON NV.MANV = PN.MANV
                LEFT JOIN dbo.NHA_CUNG_CAP NCC ON NCC.MANCC = PN.MANCC
                WHERE PN.NGAYNHAP >= ?
                  AND PN.NGAYNHAP < DATEADD(DAY, 1, CAST(? AS date))
            """
            params = [start_date, end_date]
            keyword = str(keyword or "").strip()
            if keyword:
                like = f"%{keyword}%"
                sql += """
                    AND (PN.MAPN LIKE ? OR PN.SHDNCC LIKE ? OR PN.MANV LIKE ?
                         OR NV.TENNV LIKE ? OR PN.MANCC LIKE ? OR NCC.TENNCC LIKE ?)
                """
                params.extend([like] * 6)
            sql += " ORDER BY PN.NGAYNHAP DESC, PN.MAPN DESC"
            cursor.execute(sql, *params)
            return [tuple(row) for row in cursor.fetchall()]
        finally:
            cursor.close()