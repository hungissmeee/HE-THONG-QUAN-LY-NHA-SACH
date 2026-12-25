# Báo cáo tồn kho và biến động kho

## Các file được bổ sung

- `core/kho/repository.py`: truy vấn tồn kho, nhập-xuất-tồn và thẻ kho.
- `core/kho/service.py`: kiểm tra bộ lọc, khoảng ngày và mã sản phẩm.
- `ui/kho/danh_sach.py`: giao diện ba báo cáo.
- `tests/test_kho.py`: kiểm thử các điều kiện đầu vào của service.

## Quy ước đang được áp dụng

1. Nhập kho: chỉ tính phiếu nhập có `PHIEU_NHAP.TRANGTHAI = 1`.
2. Xuất kho: chỉ tính hóa đơn có `HOA_DON.TRANGTHAI = 1`.
3. Hàng đổi trả nhập lại: chỉ tính dòng có `TINHTRANGHANG = 1` và `HINH_THUC_XU_LY = 0`, đồng thời hóa đơn gốc còn hiệu lực. Điều kiện này khớp với `ReturnRepository.get_stock_in_product_codes`.
4. Ngày ghi nhận đổi trả hiện dùng `PHIEU_DOI_TRA.NGAY_DOI_TRA`. Chưa tìm thấy tài liệu trong repository quy định chuyển ngày đổi trả về ngày hóa đơn gốc. Cần xác nhận quy ước với nhóm/giảng viên nếu yêu cầu đó khác.
5. Số dư đầu kỳ được suy ra bằng tồn hiện tại trừ tổng biến động hợp lệ phát sinh từ ngày bắt đầu kỳ trở đi. Cách này giữ được số dư nền ban đầu ngay cả khi dự án không có bảng số dư đầu kỳ riêng.
6. Giá trị tồn hiện tại là `SLTON * GIANHAP` theo giá nhập hiện tại, không phải giá vốn bình quân lịch sử.

## Phạm vi kiểm thử

Chạy: `python -m unittest tests.test_kho -v`

Các test này kiểm tra validation và điều phối service. Cần chạy thêm trên SQL Server đã khởi tạo database để xác nhận truy vấn tích hợp với dữ liệu thực tế.
