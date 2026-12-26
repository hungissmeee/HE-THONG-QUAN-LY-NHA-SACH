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
    def current_inventory_report(self, threshold=5, status="all", keyword=""):
        status_sql = ""
        params = [threshold]
        if status == "low":
            status_sql = " AND COALESCE(SP.SLTON, 0) > 0 AND SP.SLTON <= ?"
            params.append(threshold)
        elif status == "out":
            status_sql = " AND COALESCE(SP.SLTON, 0) <= 0"
        search_sql = ""
        if keyword:
            search_sql = """
                AND (SP.MASP LIKE ? OR SP.TENSP LIKE ? OR SP.BARCODE LIKE ?)
            """
            params.extend([f"%{keyword}%"] * 3)
        return self._fetch_all(f"""
            SELECT ROW_NUMBER() OVER (
                    ORDER BY COALESCE(SP.TENSP, N''), SP.MASP
                ) AS STT,
                SP.MASP, COALESCE(SP.TENSP, N''),
                COALESCE(SP.DVT, N''), COALESCE(SP.SLTON, 0),
                COALESCE(SP.SLTON, 0) * COALESCE(SP.GIANHAP, 0),
                COALESCE(SP.GIANHAP, 0), COALESCE(SP.GIABAN, 0),
                COALESCE(SP.BARCODE, N''),
                CASE WHEN COALESCE(SP.SLTON, 0) <= 0 THEN N'Hết hàng'
                     WHEN SP.SLTON <= ? THEN N'Sắp hết' ELSE N'Còn hàng' END
            FROM dbo.SAN_PHAM SP
            WHERE COALESCE(SP.IS_DELETED, 0) = 0
              {status_sql}
              {search_sql}
            ORDER BY COALESCE(SP.TENSP, N''), SP.MASP
        """, tuple(params))

    @staticmethod
    def _stock_movements_cte():
        """
        Dựng sổ biến động kho theo đúng ngày phát sinh từng chứng từ.

        Nhập: chỉ phiếu nhập hợp lệ.
        Xuất: hóa đơn hợp lệ; phiếu đổi trả được ghi nhận riêng theo ngày xử lý:
          - Hàng nguyên vẹn hoàn tiền: giảm lượng xuất ròng (nhập lại tồn).
          - Hàng hỏng hoàn tiền: không giảm xuất vì hàng không quay lại tồn.
          - Đổi hàng: tính sản phẩm mới giao cho khách vào lượng xuất.
        """
        return """
            WITH Bounds AS (
                SELECT CONVERT(date, ?) AS START_DATE,
                       DATEADD(day, 1, CONVERT(date, ?)) AS END_EXCLUSIVE
            ),
            Movements AS (
                SELECT CT.MASP, PN.NGAYNHAP AS NGAY, PN.MAPN AS CHUNG_TU,
                    N'Phiếu nhập' AS LOAI_CHUNG_TU, N'Nhập hàng' AS LOAI,
                    SUM(COALESCE(CT.SOLUONG, 0)) AS SL_NHAP,
                    SUM(COALESCE(CT.SOLUONG, 0)
                        * COALESCE(CT.DONGIA, 0)) AS GT_NHAP,
                    CAST(0 AS BIGINT) AS SL_XUAT,
                    CAST(0 AS DECIMAL(18, 2)) AS GT_XUAT
                FROM dbo.PHIEU_NHAP PN
                INNER JOIN dbo.CHI_TIET_PHIEU_NHAP CT
                    ON CT.MAPN = PN.MAPN
                WHERE ISNULL(PN.TRANGTHAI, 1) = 1
                GROUP BY CT.MASP, PN.NGAYNHAP, PN.MAPN

                UNION ALL

                SELECT CT.MASP, HD.NGAYLAP, HD.MAHD,
                    N'Hóa đơn' AS LOAI_CHUNG_TU, N'Bán hàng' AS LOAI,
                    CAST(0 AS BIGINT) AS SL_NHAP,
                    CAST(0 AS DECIMAL(18, 2)) AS GT_NHAP,
                    SUM(COALESCE(CT.SOLUONG, 0)) AS SL_XUAT,
                    SUM(COALESCE(CT.SOLUONG, 0)
                        * COALESCE(CT.GIAVON, 0)) AS GT_XUAT
                FROM dbo.HOA_DON HD
                INNER JOIN dbo.CHI_TIET_HOA_DON CT
                    ON CT.MAHD = HD.MAHD
                WHERE HD.TRANGTHAI = 1
                GROUP BY CT.MASP, HD.NGAYLAP, HD.MAHD

                UNION ALL

                SELECT CTDT.MASP, PDT.NGAY_DOI_TRA, PDT.MAPDT,
                    N'Phiếu đổi trả' AS LOAI_CHUNG_TU,
                    N'Đối trừ hàng trả / xuất hàng đổi' AS LOAI,
                    CAST(0 AS BIGINT) AS SL_NHAP,
                    CAST(0 AS DECIMAL(18, 2)) AS GT_NHAP,
                    (
                        SUM(CASE
                            WHEN CTDT.HINH_THUC_XU_LY = 1
                            THEN COALESCE(CTDT.SOLUONG, 0) ELSE 0
                        END)
                        - SUM(CASE
                            WHEN CTDT.HINH_THUC_XU_LY = 0
                             AND CTDT.TINHTRANGHANG = 1
                            THEN COALESCE(CTDT.SOLUONG, 0) ELSE 0
                        END)
                    ) AS SL_XUAT,
                    (
                        SUM(CASE
                            WHEN CTDT.HINH_THUC_XU_LY = 1
                            THEN COALESCE(CTDT.SOLUONG, 0) ELSE 0
                        END)
                        - SUM(CASE
                            WHEN CTDT.HINH_THUC_XU_LY = 0
                             AND CTDT.TINHTRANGHANG = 1
                            THEN COALESCE(CTDT.SOLUONG, 0) ELSE 0
                        END)
                    ) * COALESCE(CTHD.GIAVON, 0) AS GT_XUAT
                FROM dbo.PHIEU_DOI_TRA PDT
                INNER JOIN dbo.CHI_TIET_DOI_TRA CTDT
                    ON CTDT.MAPDT = PDT.MAPDT
                INNER JOIN dbo.CHI_TIET_HOA_DON CTHD
                    ON CTHD.MAHD = PDT.MAHD AND CTHD.MASP = CTDT.MASP
                GROUP BY CTDT.MASP, PDT.NGAY_DOI_TRA, PDT.MAPDT, CTHD.GIAVON
            )
        """

    def stock_movement_report(self, start_date, end_date, keyword=""):
        search_sql = ""
        params = [start_date, end_date]
        if keyword:
            search_sql = """
                AND (SP.MASP LIKE ? OR SP.TENSP LIKE ? OR SP.BARCODE LIKE ?)
            """
            params.extend([f"%{keyword}%"] * 3)
        sql = self._stock_movements_cte() + f"""
            , MovementSummary AS (
                SELECT M.MASP,
                    SUM(CASE WHEN M.NGAY < B.START_DATE
                        THEN M.SL_NHAP - M.SL_XUAT ELSE 0 END) AS TON_DAU,
                    SUM(CASE
                        WHEN M.NGAY >= B.START_DATE AND M.NGAY < B.END_EXCLUSIVE
                        THEN M.SL_NHAP ELSE 0 END) AS SL_NHAP,
                    SUM(CASE
                        WHEN M.NGAY >= B.START_DATE AND M.NGAY < B.END_EXCLUSIVE
                        THEN M.GT_NHAP ELSE 0 END) AS GT_NHAP,
                    SUM(CASE
                        WHEN M.NGAY >= B.START_DATE AND M.NGAY < B.END_EXCLUSIVE
                        THEN M.SL_XUAT ELSE 0 END) AS SL_XUAT,
                    SUM(CASE
                        WHEN M.NGAY >= B.START_DATE AND M.NGAY < B.END_EXCLUSIVE
                        THEN M.GT_XUAT ELSE 0 END) AS GT_XUAT
                FROM Movements M
                CROSS JOIN Bounds B
                GROUP BY M.MASP
            )
            SELECT SP.MASP, COALESCE(SP.TENSP, N''), COALESCE(SP.DVT, N''),
                COALESCE(M.TON_DAU, 0),
                COALESCE(M.TON_DAU, 0) * COALESCE(SP.GIANHAP, 0),
                COALESCE(M.SL_NHAP, 0), COALESCE(M.GT_NHAP, 0),
                COALESCE(M.SL_XUAT, 0), COALESCE(M.GT_XUAT, 0),
                COALESCE(M.TON_DAU, 0)
                    + COALESCE(M.SL_NHAP, 0)
                    - COALESCE(M.SL_XUAT, 0),
                (
                    COALESCE(M.TON_DAU, 0)
                    + COALESCE(M.SL_NHAP, 0)
                    - COALESCE(M.SL_XUAT, 0)
                ) * COALESCE(SP.GIANHAP, 0)
            FROM dbo.SAN_PHAM SP
            LEFT JOIN MovementSummary M ON M.MASP = SP.MASP
            WHERE (COALESCE(SP.IS_DELETED, 0) = 0 OR M.MASP IS NOT NULL)
            {search_sql}
            ORDER BY SP.TENSP, SP.MASP
        """
        return self._fetch_all(sql, tuple(params))

    def stock_card_report(self, start_date, end_date, keyword=""):
        search_sql = ""
        params = [start_date, end_date]
        if keyword:
            search_sql = """
                AND (A.MASP LIKE ? OR A.TENSP LIKE ? OR A.BARCODE LIKE ?)
            """
            params.extend([f"%{keyword}%"] * 3)
        sql = self._stock_movements_cte() + f"""
            , Opening AS (
                SELECT SP.MASP,
                    COALESCE(SUM(CASE WHEN M.NGAY < B.START_DATE
                        THEN M.SL_NHAP - M.SL_XUAT ELSE 0 END), 0) AS TON_DAU
                FROM dbo.SAN_PHAM SP
                CROSS JOIN Bounds B
                LEFT JOIN Movements M ON M.MASP = SP.MASP
                GROUP BY SP.MASP
            ),
            PeriodMovements AS (
                SELECT M.*
                FROM Movements M
                CROSS JOIN Bounds B
                WHERE M.NGAY >= B.START_DATE
                  AND M.NGAY < B.END_EXCLUSIVE
            ),
            RunningMovements AS (
                SELECT P.*,
                    O.TON_DAU + SUM(P.SL_NHAP - P.SL_XUAT) OVER (
                        PARTITION BY P.MASP
                        ORDER BY P.NGAY, P.CHUNG_TU, P.LOAI_CHUNG_TU
                        ROWS UNBOUNDED PRECEDING
                    ) AS TON_SAU
                FROM PeriodMovements P
                INNER JOIN Opening O ON O.MASP = P.MASP
            ),
            AllRows AS (
                SELECT SP.MASP, COALESCE(SP.TENSP, N'') AS TENSP,
                    CAST(NULL AS DATETIME) AS NGAY,
                    CAST(NULL AS VARCHAR(20)) AS CHUNG_TU,
                    CAST(N'' AS NVARCHAR(100)) AS LOAI_CHUNG_TU,
                    N'Số dư đầu kỳ' AS DIEN_GIAI,
                    COALESCE(SP.DVT, N'') AS DVT,
                    COALESCE(SP.GIANHAP, 0) AS DON_GIA,
                    CAST(0 AS BIGINT) AS SL_NHAP,
                    CAST(0 AS DECIMAL(18, 2)) AS GT_NHAP,
                    CAST(0 AS BIGINT) AS SL_XUAT,
                    CAST(0 AS DECIMAL(18, 2)) AS GT_XUAT,
                    O.TON_DAU AS TON_SAU,
                    O.TON_DAU * COALESCE(SP.GIANHAP, 0) AS GT_TON,
                    COALESCE(SP.BARCODE, N'') AS BARCODE,
                    0 AS SORT_ORDER
                FROM Opening O
                INNER JOIN dbo.SAN_PHAM SP ON SP.MASP = O.MASP
                WHERE (
                    COALESCE(SP.IS_DELETED, 0) = 0
                    OR EXISTS (
                        SELECT 1 FROM Movements M WHERE M.MASP = SP.MASP
                    )
                )
                  -- Chỉ hiển thị sản phẩm có ít nhất một chứng từ trong kỳ.
                  -- Dòng số dư đầu kỳ vẫn được giữ cho sản phẩm có phát sinh.
                  AND EXISTS (
                      SELECT 1
                      FROM PeriodMovements PM
                      WHERE PM.MASP = SP.MASP
                        AND NULLIF(
                            LTRIM(RTRIM(CONVERT(nvarchar(100), PM.CHUNG_TU))),
                            N''
                        ) IS NOT NULL
                  )

                UNION ALL

                SELECT P.MASP, COALESCE(SP.TENSP, N''),
                    P.NGAY, P.CHUNG_TU, P.LOAI_CHUNG_TU, P.LOAI,
                    COALESCE(SP.DVT, N''),
                    CASE
                        WHEN P.SL_NHAP > 0 THEN P.GT_NHAP / NULLIF(P.SL_NHAP, 0)
                        WHEN P.SL_XUAT > 0 THEN P.GT_XUAT / NULLIF(P.SL_XUAT, 0)
                        ELSE COALESCE(SP.GIANHAP, 0)
                    END,
                    P.SL_NHAP, P.GT_NHAP, P.SL_XUAT, P.GT_XUAT,
                    P.TON_SAU,
                    P.TON_SAU * COALESCE(SP.GIANHAP, 0),
                    COALESCE(SP.BARCODE, N''),
                    1 AS SORT_ORDER
                FROM RunningMovements P
                INNER JOIN dbo.SAN_PHAM SP ON SP.MASP = P.MASP
                WHERE NULLIF(
                    LTRIM(RTRIM(CONVERT(nvarchar(100), P.CHUNG_TU))),
                    N''
                ) IS NOT NULL
            )
            SELECT A.MASP, A.TENSP, A.NGAY, A.CHUNG_TU,
                A.LOAI_CHUNG_TU, A.DIEN_GIAI, A.DVT, A.DON_GIA,
                A.SL_NHAP, A.GT_NHAP, A.SL_XUAT, A.GT_XUAT,
                A.TON_SAU, A.GT_TON
            FROM AllRows A
            WHERE 1 = 1 {search_sql}
            ORDER BY A.MASP, A.SORT_ORDER, A.NGAY, A.CHUNG_TU, A.LOAI_CHUNG_TU
        """
        return self._fetch_all(sql, tuple(params))