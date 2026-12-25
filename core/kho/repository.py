"""Truy vấn báo cáo kho từ các chứng từ hợp lệ của hệ thống."""

from collections import defaultdict
from datetime import date, datetime, time
from decimal import Decimal

from core.sql_support import resolve_connection


class KhoRepository:
    """Đọc số dư kho và lịch sử biến động từ SQL Server.

    Quy ước dữ liệu hiện có:
    - Nhập: PHIEU_NHAP có TRANGTHAI = 1.
    - Xuất: HOA_DON có TRANGTHAI = 1.
    - Hàng đổi trả nhập lại kho: hàng còn nguyên vẹn và xử lý hoàn tiền
      (TINHTRANGHANG = 1, HINH_THUC_XU_LY = 0), theo logic hiện có trong
      ReturnRepository.get_stock_in_product_codes.
    - Ngày phát sinh đổi trả: NGAY_DOI_TRA. Nếu nghiệp vụ thống nhất dùng
      ngày hóa đơn gốc, thay RETURN_DATE_SQL tại đây bằng HD.NGAYLAP và
      bổ sung JOIN HOA_DON trong hai truy vấn có dùng biểu thức này.
    """

    RETURN_DATE_SQL = "PDT.NGAY_DOI_TRA"

    def __init__(self, connection_source):
        self.connection_source = connection_source

    def _connection(self):
        return resolve_connection(self.connection_source)

    @staticmethod
    def _date_value(value):
        if isinstance(value, datetime):
            return value.date()
        return value

    def list_current_inventory(self, keyword="", min_stock=None, status=None):
        """Danh sách tồn hiện tại; min_stock lọc SLTON <= ngưỡng đã nhập."""
        conn = self._connection()
        cursor = conn.cursor()
        try:
            sql = """
                SELECT SP.MASP, COALESCE(SP.TENSP, N''), COALESCE(SP.DVT, N''),
                       COALESCE(SP.SLTON, 0), COALESCE(SP.GIANHAP, 0),
                       COALESCE(SP.BARCODE, ''), COALESCE(SP.IS_DELETED, 0)
                FROM dbo.SAN_PHAM SP
                WHERE 1 = 1
            """
            params = []
            keyword = str(keyword or "").strip()
            if keyword:
                like = f"%{keyword}%"
                sql += " AND (SP.MASP LIKE ? OR SP.TENSP LIKE ? OR SP.BARCODE LIKE ?)"
                params.extend([like, like, like])
            if min_stock is not None:
                sql += " AND COALESCE(SP.SLTON, 0) <= ?"
                params.append(int(min_stock))
            normalized_status = str(status or "").strip().casefold()
            if normalized_status in {"còn hàng", "con hang", "in_stock"}:
                sql += " AND COALESCE(SP.SLTON, 0) > 0"
            elif normalized_status in {"hết hàng", "het hang", "out_of_stock"}:
                sql += " AND COALESCE(SP.SLTON, 0) = 0"
            elif normalized_status in {"dưới ngưỡng", "duoi nguong", "below_threshold"}:
                if min_stock is None:
                    raise ValueError("Cần nhập ngưỡng tồn khi lọc trạng thái dưới ngưỡng.")
                sql += " AND COALESCE(SP.SLTON, 0) <= ?"
                params.append(int(min_stock))
            sql += " ORDER BY SP.TENSP, SP.MASP"
            cursor.execute(sql, *params)
            result = []
            for row in cursor.fetchall():
                quantity = int(row[3] or 0)
                cost = Decimal(str(row[4] or 0))
                result.append({
                    "product_code": str(row[0]),
                    "product_name": str(row[1] or ""),
                    "unit": str(row[2] or ""),
                    "stock_quantity": quantity,
                    "current_purchase_price": cost,
                    "stock_value_estimate": cost * quantity,
                    "barcode": str(row[5] or ""),
                    "is_deleted": bool(row[6]),
                    "status": "Còn hàng" if quantity > 0 else "Hết hàng",
                })
            return result
        finally:
            cursor.close()

    def _movement_rows(self, start_date, end_date=None, product_code=None):
        """Lấy toàn bộ biến động từ start_date trở đi để suy ra số dư đầu kỳ
        từ SLTON hiện tại, kể cả khi có các giao dịch sau end_date.
        """
        return_date = self.RETURN_DATE_SQL
        sql = f"""
            SELECT M.MASP, M.MOVEMENT_DATE, M.DOC_TYPE, M.DOC_CODE,
                   M.IN_QTY, M.OUT_QTY, M.SORT_ORDER
            FROM (
                SELECT CT.MASP, PN.NGAYNHAP AS MOVEMENT_DATE,
                       N'Nhập' AS DOC_TYPE, PN.MAPN AS DOC_CODE,
                       COALESCE(CT.SOLUONG, 0) AS IN_QTY, 0 AS OUT_QTY,
                       1 AS SORT_ORDER
                FROM dbo.PHIEU_NHAP PN
                INNER JOIN dbo.CHI_TIET_PHIEU_NHAP CT ON CT.MAPN = PN.MAPN
                WHERE ISNULL(PN.TRANGTHAI, 1) = 1
                  AND PN.NGAYNHAP >= CONVERT(date, ?)

                UNION ALL

                SELECT CT.MASP, HD.NGAYLAP AS MOVEMENT_DATE,
                       N'Xuất bán' AS DOC_TYPE, HD.MAHD AS DOC_CODE,
                       0 AS IN_QTY, COALESCE(CT.SOLUONG, 0) AS OUT_QTY,
                       2 AS SORT_ORDER
                FROM dbo.HOA_DON HD
                INNER JOIN dbo.CHI_TIET_HOA_DON CT ON CT.MAHD = HD.MAHD
                WHERE ISNULL(HD.TRANGTHAI, 0) = 1
                  AND HD.NGAYLAP >= CONVERT(date, ?)

                UNION ALL

                SELECT CT.MASP, {return_date} AS MOVEMENT_DATE,
                       N'Đổi trả nhập lại' AS DOC_TYPE, PDT.MAPDT AS DOC_CODE,
                       COALESCE(CT.SOLUONG, 0) AS IN_QTY, 0 AS OUT_QTY,
                       3 AS SORT_ORDER
                FROM dbo.PHIEU_DOI_TRA PDT
                INNER JOIN dbo.HOA_DON HD ON HD.MAHD = PDT.MAHD
                INNER JOIN dbo.CHI_TIET_DOI_TRA CT ON CT.MAPDT = PDT.MAPDT
                WHERE {return_date} >= CONVERT(date, ?)
                  AND ISNULL(HD.TRANGTHAI, 0) = 1
                  AND CT.TINHTRANGHANG = 1
                  AND CT.HINH_THUC_XU_LY = 0
            ) M
            WHERE (? IS NULL OR M.MASP = ?)
            ORDER BY M.MASP, M.MOVEMENT_DATE, M.SORT_ORDER, M.DOC_CODE
        """
        conn = self._connection()
        cursor = conn.cursor()
        try:
            code = str(product_code).strip() if product_code else None
            cursor.execute(sql, start_date, start_date, start_date, code, code)
            rows = []
            for row in cursor.fetchall():
                rows.append({
                    "product_code": str(row[0]),
                    "movement_date": row[1],
                    "document_type": str(row[2]),
                    "document_code": str(row[3]),
                    "in_quantity": int(row[4] or 0),
                    "out_quantity": int(row[5] or 0),
                    "sort_order": int(row[6]),
                })
            return rows
        finally:
            cursor.close()

    def _current_stock(self, product_code=None):
        conn = self._connection()
        cursor = conn.cursor()
        try:
            sql = "SELECT MASP, COALESCE(SLTON, 0) FROM dbo.SAN_PHAM"
            params = []
            if product_code:
                sql += " WHERE MASP = ?"
                params.append(str(product_code).strip())
            cursor.execute(sql, *params)
            return {str(row[0]): int(row[1] or 0) for row in cursor.fetchall()}
        finally:
            cursor.close()

    def _product_names(self, product_codes):
        if not product_codes:
            return {}
        conn = self._connection()
        cursor = conn.cursor()
        try:
            placeholders = ",".join("?" for _ in product_codes)
            cursor.execute(
                f"SELECT MASP, COALESCE(TENSP, N'') FROM dbo.SAN_PHAM WHERE MASP IN ({placeholders})",
                *product_codes,
            )
            return {str(row[0]): str(row[1] or "") for row in cursor.fetchall()}
        finally:
            cursor.close()

    def inventory_movement_report(self, start_date, end_date):
        """Báo cáo nhập-xuất-tồn; số dư đầu kỳ được suy ra từ SLTON hiện tại."""
        current = self._current_stock()
        movements = self._movement_rows(start_date)
        net_since_start = defaultdict(int)
        period_in = defaultdict(int)
        period_out = defaultdict(int)
        start = self._date_value(start_date)
        end = self._date_value(end_date)
        for movement in movements:
            code = movement["product_code"]
            movement_day = self._date_value(movement["movement_date"])
            net_since_start[code] += movement["in_quantity"] - movement["out_quantity"]
            if start <= movement_day <= end:
                period_in[code] += movement["in_quantity"]
                period_out[code] += movement["out_quantity"]
        codes = sorted(set(current) | set(net_since_start) | set(period_in) | set(period_out))
        names = self._product_names(codes)
        result = []
        for code in codes:
            opening = current.get(code, 0) - net_since_start.get(code, 0)
            imported = period_in.get(code, 0)
            exported = period_out.get(code, 0)
            result.append({
                "product_code": code,
                "product_name": names.get(code, ""),
                "opening_quantity": opening,
                "import_quantity": imported,
                "export_quantity": exported,
                "closing_quantity": opening + imported - exported,
            })
        return result

    def stock_card(self, product_code, start_date, end_date):
        """Thẻ kho có số dư đầu kỳ và giao dịch trong kỳ theo thứ tự ổn định."""
        code = str(product_code or "").strip()
        if not code:
            raise ValueError("Vui lòng chọn sản phẩm để xem thẻ kho.")
        current = self._current_stock(code)
        if code not in current:
            raise LookupError("Không tìm thấy sản phẩm.")
        all_movements = self._movement_rows(start_date, product_code=code)
        start = self._date_value(start_date)
        end = self._date_value(end_date)
        net_since_start = sum(
            item["in_quantity"] - item["out_quantity"] for item in all_movements
        )
        opening = current[code] - net_since_start
        period = [
            item for item in all_movements
            if start <= self._date_value(item["movement_date"]) <= end
        ]
        period.sort(key=lambda item: (
            item["movement_date"], item["sort_order"], item["document_code"].casefold()
        ))
        balance = opening
        rows = [{
            "movement_date": start,
            "document_type": "Số dư đầu kỳ",
            "document_code": "—",
            "in_quantity": 0,
            "out_quantity": 0,
            "balance": balance,
        }]
        for item in period:
            balance += item["in_quantity"] - item["out_quantity"]
            rows.append({
                **item,
                "balance": balance,
            })
        return rows
