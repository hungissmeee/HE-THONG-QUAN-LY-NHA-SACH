"""Read-model truy vấn cho trung tâm báo cáo POS nhà sách."""

from core.sql_support import resolve_connection


class BaoCaoRepository:
    """Chỉ truy vấn dữ liệu báo cáo; không chứa logic giao diện."""

    def __init__(self, connection_source):
        self.connection_source = connection_source

    def _fetch_all(self, sql, params=()):
        connection = resolve_connection(self.connection_source)
        cursor = connection.cursor()
        try:
            cursor.execute(sql, params)
            return cursor.fetchall()
        finally:
            cursor.close()

    def _fetch_one(self, sql, params=()):
        rows = self._fetch_all(sql, params)
        return rows[0] if rows else None

    def employees(self):
        return self._fetch_all("""
            SELECT MANV, COALESCE(TENNV, N'')
            FROM dbo.NHAN_VIEN
            ORDER BY TENNV, MANV
        """)



    def daily_sales_report(self, start_date, end_date, employee_code=None, keyword=""):
        search_sql = ""
        employee_sql = ""
        params = [start_date, end_date]
        if employee_code:
            employee_sql = " AND HD.MANV = ?"
            params.append(employee_code)
        if keyword:
            search_sql = """
                AND (I.MAHD LIKE ? OR I.TENNV LIKE ?
                     OR I.MANV LIKE ? OR CONVERT(nvarchar(20), I.MACA) LIKE ?)
            """
            params.extend([f"%{keyword}%"] * 4)
        return self._fetch_all(f"""
            WITH InvoiceLines AS (
                SELECT HD.MAHD, HD.NGAYLAP, HD.MANV, HD.MACA,
                    HD.TRANGTHAI,
                    COALESCE(NV.TENNV, HD.MANV, N'') AS TENNV,
                    C.SOCA,
                    COALESCE(SUM(CT.SOLUONG), 0) AS SO_LUONG,
                    COALESCE(SUM(COALESCE(CT.DONGIA, 0)
                        * COALESCE(CT.SOLUONG, 0)), 0) AS TIEN_HANG,
                    COALESCE(KM.TYLEGIAM, 0) AS TYLEGIAM
                FROM dbo.HOA_DON HD
                LEFT JOIN dbo.CHI_TIET_HOA_DON CT ON CT.MAHD = HD.MAHD
                LEFT JOIN dbo.NHAN_VIEN NV ON NV.MANV = HD.MANV
                LEFT JOIN dbo.CA_LAM_VIEC C ON C.MACA = HD.MACA
                LEFT JOIN dbo.CHUONG_TRINH_KM KM ON KM.MAKM = HD.MAKM
                WHERE HD.NGAYLAP >= CONVERT(date, ?)
                  AND HD.NGAYLAP < DATEADD(day, 1, CONVERT(date, ?))
                  {employee_sql}
                GROUP BY HD.MAHD, HD.NGAYLAP, HD.MANV, HD.MACA,
                         HD.TRANGTHAI, NV.TENNV, C.SOCA, KM.TYLEGIAM
            ),
            ReturnHeaders AS (
                SELECT MAHD, SUM(COALESCE(TONG_TIEN_HOAN, 0)) AS TIEN_HOAN
                FROM dbo.PHIEU_DOI_TRA
                GROUP BY MAHD
            )
            SELECT I.MAHD, I.NGAYLAP, I.SO_LUONG, I.TIEN_HANG,
                ROUND(I.TIEN_HANG * I.TYLEGIAM / 100.0, 2) AS TIEN_GIAM,
                CASE WHEN I.TRANGTHAI = 1
                    THEN I.TIEN_HANG - ROUND(I.TIEN_HANG * I.TYLEGIAM / 100.0, 2)
                    ELSE 0 END AS THUC_THU,
                COALESCE(RH.TIEN_HOAN, 0),
                CASE WHEN I.TRANGTHAI = 1
                    THEN I.TIEN_HANG - ROUND(I.TIEN_HANG * I.TYLEGIAM / 100.0, 2)
                         - COALESCE(RH.TIEN_HOAN, 0) ELSE 0 END AS DOANH_THU_SAU_HOAN,
                I.TENNV,
                CASE WHEN I.SOCA IS NULL THEN N'—' ELSE CONCAT(N'Ca ', I.SOCA) END,
                CASE WHEN I.TRANGTHAI = 1 THEN N'Hợp lệ' ELSE N'Đã hủy' END,
                N'Bán hàng'
            FROM InvoiceLines I
            LEFT JOIN ReturnHeaders RH ON RH.MAHD = I.MAHD
            WHERE 1 = 1 {search_sql}
            ORDER BY I.NGAYLAP DESC, I.MAHD DESC
        """, tuple(params))

    def sales_by_period_report(self, start_date, end_date, period="day"):
        sales_periods = {
            "day": "CAST(NGAYLAP AS date)",
            "month": "DATEFROMPARTS(YEAR(NGAYLAP), MONTH(NGAYLAP), 1)",
            "year": "DATEFROMPARTS(YEAR(NGAYLAP), 1, 1)",
        }
        return_periods = {
            "day": "CAST(NGAY_DOI_TRA AS date)",
            "month": "DATEFROMPARTS(YEAR(NGAY_DOI_TRA), MONTH(NGAY_DOI_TRA), 1)",
            "year": "DATEFROMPARTS(YEAR(NGAY_DOI_TRA), 1, 1)",
        }
        sales_key, return_key = sales_periods[period], return_periods[period]
        return self._fetch_all(f"""
            WITH InvoiceTotals AS (
                SELECT HD.MAHD, HD.NGAYLAP, HD.TRANGTHAI,
                    COALESCE(KM.TYLEGIAM, 0) AS TYLEGIAM,
                    COALESCE(SUM(COALESCE(CT.DONGIA, 0)
                        * COALESCE(CT.SOLUONG, 0)), 0) AS TIEN_HANG
                FROM dbo.HOA_DON HD
                LEFT JOIN dbo.CHI_TIET_HOA_DON CT ON CT.MAHD = HD.MAHD
                LEFT JOIN dbo.CHUONG_TRINH_KM KM ON KM.MAKM = HD.MAKM
                WHERE HD.NGAYLAP >= CONVERT(date, ?)
                  AND HD.NGAYLAP < DATEADD(day, 1, CONVERT(date, ?))
                GROUP BY HD.MAHD, HD.NGAYLAP, HD.TRANGTHAI, KM.TYLEGIAM
            ),
            Sales AS (
                SELECT {sales_key} AS KY,
                    COUNT(CASE WHEN TRANGTHAI = 1 THEN 1 END) AS SO_HOA_DON,
                    SUM(CASE WHEN TRANGTHAI = 1 THEN TIEN_HANG ELSE 0 END) AS TIEN_HANG,
                    SUM(CASE WHEN TRANGTHAI = 1
                        THEN ROUND(TIEN_HANG * TYLEGIAM / 100.0, 2) ELSE 0 END) AS TIEN_GIAM,
                    SUM(CASE WHEN TRANGTHAI = 1
                        THEN TIEN_HANG - ROUND(TIEN_HANG * TYLEGIAM / 100.0, 2)
                        ELSE 0 END) AS DOAN_SO
                FROM InvoiceTotals GROUP BY {sales_key}
            ),
            ReturnHeaders AS (
                SELECT {return_key} AS KY,
                    SUM(COALESCE(TONG_TIEN_HOAN, 0)) AS TIEN_HOAN
                FROM dbo.PHIEU_DOI_TRA
                WHERE NGAY_DOI_TRA >= CONVERT(date, ?)
                  AND NGAY_DOI_TRA < DATEADD(day, 1, CONVERT(date, ?))
                GROUP BY {return_key}
            )
            SELECT COALESCE(S.KY, H.KY), COALESCE(S.SO_HOA_DON, 0),
                COALESCE(S.TIEN_HANG, 0), COALESCE(S.TIEN_GIAM, 0),
                COALESCE(S.DOAN_SO, 0), COALESCE(H.TIEN_HOAN, 0),
                COALESCE(S.DOAN_SO, 0) - COALESCE(H.TIEN_HOAN, 0)
            FROM Sales S
            FULL OUTER JOIN ReturnHeaders H ON H.KY = S.KY
            ORDER BY 1
        """, (start_date, end_date, start_date, end_date))

    def sales_by_employee_report(self, start_date, end_date, keyword=""):
        search_sql = ""
        params = [start_date, end_date, start_date, end_date]
        if keyword:
            search_sql = " AND (NV.MANV LIKE ? OR NV.TENNV LIKE ?)"
            params.extend((f"%{keyword}%", f"%{keyword}%"))
        return self._fetch_all(f"""
            WITH InvoiceTotals AS (
                SELECT HD.MAHD, HD.MANV, COALESCE(KM.TYLEGIAM, 0) AS TYLEGIAM,
                    COALESCE(SUM(COALESCE(CT.DONGIA, 0)
                        * COALESCE(CT.SOLUONG, 0)), 0) AS TIEN_HANG
                FROM dbo.HOA_DON HD
                LEFT JOIN dbo.CHI_TIET_HOA_DON CT ON CT.MAHD = HD.MAHD
                LEFT JOIN dbo.CHUONG_TRINH_KM KM ON KM.MAKM = HD.MAKM
                WHERE HD.TRANGTHAI = 1
                  AND HD.NGAYLAP >= CONVERT(date, ?)
                  AND HD.NGAYLAP < DATEADD(day, 1, CONVERT(date, ?))
                GROUP BY HD.MAHD, HD.MANV, KM.TYLEGIAM
            ),
            Sales AS (
                SELECT MANV, COUNT(*) AS SO_HD, SUM(TIEN_HANG) AS TIEN_HANG,
                    SUM(ROUND(TIEN_HANG * TYLEGIAM / 100.0, 2)) AS TIEN_GIAM,
                    SUM(TIEN_HANG - ROUND(TIEN_HANG * TYLEGIAM / 100.0, 2)) AS DOAN_SO
                FROM InvoiceTotals GROUP BY MANV
            ),
            ReturnHeaders AS (
                SELECT HD.MANV, SUM(COALESCE(PDT.TONG_TIEN_HOAN, 0)) AS TIEN_HOAN
                FROM dbo.PHIEU_DOI_TRA PDT
                INNER JOIN dbo.HOA_DON HD ON HD.MAHD = PDT.MAHD
                WHERE PDT.NGAY_DOI_TRA >= CONVERT(date, ?)
                  AND PDT.NGAY_DOI_TRA < DATEADD(day, 1, CONVERT(date, ?))
                GROUP BY HD.MANV
            )
            SELECT COALESCE(NV.MANV, S.MANV, H.MANV), COALESCE(NV.TENNV, N''),
                COALESCE(S.SO_HD, 0), COALESCE(S.TIEN_HANG, 0),
                COALESCE(S.TIEN_GIAM, 0), COALESCE(S.DOAN_SO, 0),
                COALESCE(H.TIEN_HOAN, 0)
            FROM Sales S
            FULL OUTER JOIN ReturnHeaders H ON H.MANV = S.MANV
            LEFT JOIN dbo.NHAN_VIEN NV ON NV.MANV = COALESCE(S.MANV, H.MANV)
            WHERE 1 = 1 {search_sql}
            ORDER BY COALESCE(S.DOAN_SO, 0) DESC, NV.TENNV
        """, tuple(params))

    def sales_by_product_report(self, start_date, end_date, keyword=""):
        search_sql = ""
        params = [start_date, end_date, start_date, end_date]
        if keyword:
            search_sql = """
                AND (SP.MASP LIKE ? OR SP.TENSP LIKE ?
                     OR SP.BARCODE LIKE ? OR BK.ISBN LIKE ?)
            """
            params.extend([f"%{keyword}%"] * 4)
        return self._fetch_all(f"""
            WITH InvoiceLineBase AS (
                SELECT HD.MAHD, CT.MASP,
                    COALESCE(CT.SOLUONG, 0) AS SO_LUONG,
                    CAST(
                        COALESCE(CT.SOLUONG, 0) * COALESCE(CT.DONGIA, 0)
                        AS DECIMAL(28, 2)
                    ) AS TIEN_HANG_DONG,
                    COALESCE(KM.TYLEGIAM, 0) AS TYLEGIAM
                FROM dbo.HOA_DON HD
                INNER JOIN dbo.CHI_TIET_HOA_DON CT ON CT.MAHD = HD.MAHD
                LEFT JOIN dbo.CHUONG_TRINH_KM KM ON KM.MAKM = HD.MAKM
                WHERE HD.TRANGTHAI = 1
                  AND HD.NGAYLAP >= CONVERT(date, ?)
                  AND HD.NGAYLAP < DATEADD(day, 1, CONVERT(date, ?))
            ),
            InvoiceLineRunning AS (
                SELECT MAHD, MASP, SO_LUONG, TIEN_HANG_DONG, TYLEGIAM,
                    SUM(TIEN_HANG_DONG) OVER (
                        PARTITION BY MAHD
                    ) AS TIEN_HANG_HD,
                    SUM(TIEN_HANG_DONG) OVER (
                        PARTITION BY MAHD
                        ORDER BY MASP
                        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
                    ) AS TIEN_HANG_LUY_KE,
                    COALESCE(SUM(TIEN_HANG_DONG) OVER (
                        PARTITION BY MAHD
                        ORDER BY MASP
                        ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
                    ), 0) AS TIEN_HANG_TRUOC
                FROM InvoiceLineBase
            ),
            InvoiceLineDiscount AS (
                SELECT MAHD, MASP, SO_LUONG, TIEN_HANG_DONG,
                    TIEN_HANG_HD, TIEN_HANG_LUY_KE, TIEN_HANG_TRUOC,
                    ROUND(TIEN_HANG_HD * TYLEGIAM / 100.0, 2) AS TIEN_GIAM_HD
                FROM InvoiceLineRunning
            ),
            AllocatedDiscount AS (
                SELECT MAHD, MASP, SO_LUONG, TIEN_HANG_DONG,
                    CASE
                        WHEN TIEN_HANG_HD > 0 THEN
                            ROUND(
                                CAST(TIEN_GIAM_HD AS DECIMAL(18, 2))
                                * CAST(TIEN_HANG_LUY_KE AS DECIMAL(18, 2))
                                / NULLIF(CAST(TIEN_HANG_HD AS DECIMAL(18, 2)), 0), 2
                            )
                            - ROUND(
                                CAST(TIEN_GIAM_HD AS DECIMAL(18, 2))
                                * CAST(TIEN_HANG_TRUOC AS DECIMAL(18, 2))
                                / NULLIF(CAST(TIEN_HANG_HD AS DECIMAL(18, 2)), 0), 2
                            )
                        ELSE 0
                    END AS TIEN_GIAM_DONG
                FROM InvoiceLineDiscount
            ),
            Sales AS (
                SELECT MASP,
                    COUNT(DISTINCT MAHD) AS SO_HD,
                    SUM(SO_LUONG) AS SL_BAN,
                    SUM(TIEN_HANG_DONG) AS DOANH_SO,
                    SUM(TIEN_HANG_DONG - TIEN_GIAM_DONG) AS DOANH_THU_THUAN
                FROM AllocatedDiscount
                GROUP BY MASP
            ),
            Returns AS (
                SELECT CTDT.MASP,
                    SUM(CASE WHEN CTDT.HINH_THUC_XU_LY = 0
                        THEN CTDT.SOLUONG ELSE 0 END) AS SL_HOAN,
                    SUM(CASE WHEN CTDT.HINH_THUC_XU_LY = 1
                        THEN CTDT.SOLUONG ELSE 0 END) AS SL_DOI
                FROM dbo.PHIEU_DOI_TRA PDT
                INNER JOIN dbo.CHI_TIET_DOI_TRA CTDT ON CTDT.MAPDT = PDT.MAPDT
                WHERE PDT.NGAY_DOI_TRA >= CONVERT(date, ?)
                  AND PDT.NGAY_DOI_TRA < DATEADD(day, 1, CONVERT(date, ?))
                GROUP BY CTDT.MASP
            )
            SELECT SP.MASP, COALESCE(SP.TENSP, N''), COALESCE(SP.DVT, N''),
                COALESCE(S.SL_BAN, 0), COALESCE(S.DOANH_SO, 0),
                COALESCE(S.DOANH_THU_THUAN, 0),
                COALESCE(SP.BARCODE, N''), COALESCE(BK.ISBN, N''),
                COALESCE(S.SO_HD, 0), COALESCE(R.SL_HOAN, 0),
                COALESCE(R.SL_DOI, 0), COALESCE(SP.SLTON, 0)
            FROM dbo.SAN_PHAM SP
            LEFT JOIN Sales S ON S.MASP = SP.MASP
            LEFT JOIN Returns R ON R.MASP = SP.MASP
            LEFT JOIN dbo.SACH BK ON BK.MASP = SP.MASP
            WHERE (COALESCE(SP.IS_DELETED, 0) = 0
                   OR S.MASP IS NOT NULL OR R.MASP IS NOT NULL)
              {search_sql}
            ORDER BY COALESCE(S.SL_BAN, 0) DESC, SP.TENSP
        """, tuple(params))

    def promotion_report(self, start_date, end_date, keyword=""):
        search_sql = ""
        params = [start_date, end_date]
        if keyword:
            search_sql = " AND (KM.MAKM LIKE ? OR KM.TENKM LIKE ?)"
            params.extend((f"%{keyword}%", f"%{keyword}%"))
        return self._fetch_all(f"""
            WITH InvoiceTotals AS (
                SELECT HD.MAHD, HD.MAKM,
                    COALESCE(KM.TENKM, N'Không áp dụng') AS TENKM,
                    COALESCE(KM.TYLEGIAM, 0) AS TYLEGIAM,
                    COALESCE(SUM(COALESCE(CT.DONGIA, 0)
                        * COALESCE(CT.SOLUONG, 0)), 0) AS TIEN_HANG
                FROM dbo.HOA_DON HD
                LEFT JOIN dbo.CHI_TIET_HOA_DON CT ON CT.MAHD = HD.MAHD
                LEFT JOIN dbo.CHUONG_TRINH_KM KM ON KM.MAKM = HD.MAKM
                WHERE HD.TRANGTHAI = 1
                  AND HD.NGAYLAP >= CONVERT(date, ?)
                  AND HD.NGAYLAP < DATEADD(day, 1, CONVERT(date, ?))
                GROUP BY HD.MAHD, HD.MAKM, KM.TENKM, KM.TYLEGIAM
            ),
            Returns AS (
                SELECT MAHD, SUM(COALESCE(TONG_TIEN_HOAN, 0)) AS TIEN_HOAN
                FROM dbo.PHIEU_DOI_TRA GROUP BY MAHD
            ),
            Sales AS (
                SELECT I.MAKM, I.TENKM, I.TYLEGIAM, COUNT(*) AS SO_HD,
                    SUM(I.TIEN_HANG) AS TIEN_HANG,
                    SUM(ROUND(I.TIEN_HANG * I.TYLEGIAM / 100.0, 2)) AS TIEN_GIAM,
                    SUM(I.TIEN_HANG - ROUND(I.TIEN_HANG * I.TYLEGIAM / 100.0, 2)) AS DOAN_SO,
                    SUM(COALESCE(R.TIEN_HOAN, 0)) AS TIEN_HOAN
                FROM InvoiceTotals I
                LEFT JOIN Returns R ON R.MAHD = I.MAHD
                GROUP BY I.MAKM, I.TENKM, I.TYLEGIAM
            )
            SELECT S.MAKM, S.TENKM, S.TYLEGIAM, S.SO_HD, S.TIEN_HANG,
                S.TIEN_GIAM, S.DOAN_SO, S.TIEN_HOAN,
                S.DOAN_SO - S.TIEN_HOAN
            FROM Sales S
            LEFT JOIN dbo.CHUONG_TRINH_KM KM ON KM.MAKM = S.MAKM
            WHERE 1 = 1 {search_sql}
            ORDER BY S.DOAN_SO DESC, S.TENKM
        """, tuple(params))
