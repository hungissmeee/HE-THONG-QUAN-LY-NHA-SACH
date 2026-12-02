"""Repository truy cập dữ liệu sản phẩm và các liên kết sách/sản phẩm khác."""

from core.sql_support import resolve_connection


class ProductHasStockError(RuntimeError):
    """Sản phẩm không thể xóa mềm vì vẫn còn số lượng tồn."""

    def __init__(self, product_code, stock_quantity):
        self.product_code = product_code
        self.stock_quantity = int(stock_quantity)
        super().__init__(
            f"Sản phẩm {product_code} vẫn còn {self.stock_quantity} sản phẩm trong kho. "
            "Vui lòng xử lý hết tồn kho trước khi xóa."
        )


class SanPhamRepository:
    """Chứa SQL và transaction cho phân hệ sản phẩm; không phụ thuộc PySide6."""

    def __init__(self, connection_source):
        self.connection_source = connection_source

    def _connection(self):
        return resolve_connection(self.connection_source)

    @staticmethod
    def _product_dict(row):
        keys = (
            "masp", "tensp", "loai", "dvt", "gianhap",
            "giaban", "slton", "vat", "barcode",
        )
        return dict(zip(keys, row))

    def list_products(self, keyword=""):
        """Tìm sản phẩm theo mã, tên, barcode, ISBN và thông tin liên quan."""
        conn = self._connection()
        cursor = conn.cursor()
        query = """
            SELECT
                SP.MASP, SP.TENSP,
                CASE
                    WHEN S.MASP IS NOT NULL THEN N'Sách'
                    WHEN SPK.MASP IS NOT NULL THEN N'Sản phẩm khác'
                    ELSE N'Chưa phân loại'
                END AS LOAI,
                SP.DVT, SP.GIANHAP, SP.GIABAN, SP.SLTON, SP.VAT, SP.BARCODE
            FROM dbo.SAN_PHAM SP
            LEFT JOIN dbo.SACH S ON S.MASP = SP.MASP
            LEFT JOIN dbo.SAN_PHAM_KHAC SPK ON SPK.MASP = SP.MASP
            WHERE ISNULL(SP.IS_DELETED, 0) = 0
        """
        try:
            keyword = str(keyword or "").strip()
            if keyword:
                pattern = f"%{keyword}%"
                query += """
                    AND (
                        SP.MASP LIKE ? OR SP.TENSP LIKE ?
                        OR SP.BARCODE LIKE ? OR SP.DVT LIKE ?
                        OR (
                            CASE
                                WHEN S.MASP IS NOT NULL THEN N'Sách'
                                WHEN SPK.MASP IS NOT NULL THEN N'Sản phẩm khác'
                                ELSE N'Chưa phân loại'
                            END
                        ) LIKE ?
                        OR EXISTS (
                            SELECT 1
                            FROM dbo.SACH S2
                            LEFT JOIN dbo.NHA_XUAT_BAN NXB ON NXB.MANXB = S2.MANXB
                            WHERE S2.MASP = SP.MASP
                              AND (S2.ISBN LIKE ? OR NXB.MANXB LIKE ? OR NXB.TENNXB LIKE ?)
                        )
                        OR EXISTS (
                            SELECT 1
                            FROM dbo.THUOC_TG TTG
                            JOIN dbo.TAC_GIA TG ON TG.MATG = TTG.MATG
                            WHERE TTG.MASP = SP.MASP
                              AND (TG.MATG LIKE ? OR TG.TENTG LIKE ?)
                        )
                        OR EXISTS (
                            SELECT 1
                            FROM dbo.THUOC_TL TTL
                            JOIN dbo.THE_LOAI TL ON TL.MATL = TTL.MATL
                            WHERE TTL.MASP = SP.MASP
                              AND (TL.MATL LIKE ? OR TL.TENTL LIKE ?)
                        )
                        OR EXISTS (
                            SELECT 1
                            FROM dbo.SAN_PHAM_KHAC SPK2
                            LEFT JOIN dbo.THUONG_HIEU TH ON TH.MATH = SPK2.MATH
                            WHERE SPK2.MASP = SP.MASP
                              AND (TH.MATH LIKE ? OR TH.TENTH LIKE ? OR TH.XUATXU LIKE ?)
                        )
                    )
                """
                cursor.execute(query + " ORDER BY SP.MASP", *([pattern] * 15))
            else:
                cursor.execute(query + " ORDER BY SP.MASP")
            return [self._product_dict(row) for row in cursor.fetchall()]
        finally:
            cursor.close()


    def get_permissions(self):
        """Đọc quyền SQL của phiên Desktop cho các thao tác sản phẩm."""
        conn = self._connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                SELECT
                    CASE WHEN
                        HAS_PERMS_BY_NAME('dbo.SAN_PHAM', 'OBJECT', 'INSERT') = 1
                        AND HAS_PERMS_BY_NAME('dbo.SACH', 'OBJECT', 'INSERT') = 1
                        AND HAS_PERMS_BY_NAME('dbo.SAN_PHAM_KHAC', 'OBJECT', 'INSERT') = 1
                        AND HAS_PERMS_BY_NAME('dbo.THUOC_TG', 'OBJECT', 'INSERT') = 1
                        AND HAS_PERMS_BY_NAME('dbo.THUOC_TL', 'OBJECT', 'INSERT') = 1
                    THEN 1 ELSE 0 END,
                    CASE WHEN
                        HAS_PERMS_BY_NAME('dbo.SAN_PHAM', 'OBJECT', 'UPDATE', 'TENSP', 'COLUMN') = 1
                        AND HAS_PERMS_BY_NAME('dbo.SAN_PHAM', 'OBJECT', 'UPDATE', 'DVT', 'COLUMN') = 1
                        AND HAS_PERMS_BY_NAME('dbo.SAN_PHAM', 'OBJECT', 'UPDATE', 'VAT', 'COLUMN') = 1
                        AND HAS_PERMS_BY_NAME('dbo.SAN_PHAM', 'OBJECT', 'UPDATE', 'BARCODE', 'COLUMN') = 1
                        AND HAS_PERMS_BY_NAME('dbo.SACH', 'OBJECT', 'UPDATE', 'ISBN', 'COLUMN') = 1
                        AND HAS_PERMS_BY_NAME('dbo.SACH', 'OBJECT', 'UPDATE', 'NAMXB', 'COLUMN') = 1
                        AND HAS_PERMS_BY_NAME('dbo.SACH', 'OBJECT', 'UPDATE', 'MANXB', 'COLUMN') = 1
                        AND HAS_PERMS_BY_NAME('dbo.SAN_PHAM_KHAC', 'OBJECT', 'UPDATE', 'NGAYSX', 'COLUMN') = 1
                        AND HAS_PERMS_BY_NAME('dbo.SAN_PHAM_KHAC', 'OBJECT', 'UPDATE', 'MATH', 'COLUMN') = 1
                        AND HAS_PERMS_BY_NAME('dbo.THUOC_TG', 'OBJECT', 'DELETE') = 1
                        AND HAS_PERMS_BY_NAME('dbo.THUOC_TG', 'OBJECT', 'INSERT') = 1
                        AND HAS_PERMS_BY_NAME('dbo.THUOC_TL', 'OBJECT', 'DELETE') = 1
                        AND HAS_PERMS_BY_NAME('dbo.THUOC_TL', 'OBJECT', 'INSERT') = 1
                    THEN 1 ELSE 0 END,
                    CASE WHEN
                        HAS_PERMS_BY_NAME('dbo.SAN_PHAM', 'OBJECT', 'UPDATE', 'IS_DELETED', 'COLUMN') = 1
                    THEN 1 ELSE 0 END,
                    CASE WHEN
                        HAS_PERMS_BY_NAME('dbo.SAN_PHAM', 'OBJECT', 'UPDATE', 'GIABAN', 'COLUMN') = 1
                    THEN 1 ELSE 0 END
            """)
            row = cursor.fetchone()
            return {
                "can_add": bool(row[0]),
                "can_edit": bool(row[1]),
                "can_delete": bool(row[2]),
                "can_edit_sale_price": bool(row[3]),
            }
        finally:
            cursor.close()
