# Hệ thống quản lý nhà sách

## Giới thiệu

- **Nhóm**: 17
- **Đề tài**: Hệ thống quản lý nhà sách
- **Mô tả**: Ứng dụng giúp nhân viên nhà sách theo dõi hàng hóa từ khi nhập kho đến khi bán tại quầy. Nhân viên kho tra cứu sản phẩm, còn thu ngân lập hóa đơn, áp dụng khuyến mãi và tính tiền cho khách. Hệ thống quản lý nhà cung cấp, phiếu nhập, ca làm việc và giao dịch đổi trả. Trung tâm báo cáo tổng hợp doanh thu, tồn kho, số lượng nhập và xuất trong kỳ, đồng thời cho phép tra cứu thẻ kho và xuất dữ liệu ra Excel.
- **Công nghệ**: Python 3.12, PySide6, Microsoft SQL Server, pyodbc và XlsxWriter
- **Link Jira**: https://qhung.atlassian.net/jira/software/projects/QLNS/boards/36/backlog

---

## Cài đặt và chạy

1. **Yêu cầu**: Windows 11 64-bit, Python 3.12, SQL Server 2022 trở lên, SSMS và Microsoft ODBC Driver 18 for SQL Server.
2. **Cài thư viện**: Tạo môi trường `.venv` theo [mục 6](#6-cài-odbc-python-và-thư-viện), rồi chạy `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`.
3. **Tạo cơ sở dữ liệu**: Mở `database/scripts.sql` trong SSMS bằng tài khoản quản trị, thay `ADMIN_PASSWORD` bằng mật khẩu riêng rồi nhấn **F5** một lần theo [mục 5](#5-tạo-cơ-sở-dữ-liệu-và-tài-khoản-admin).
4. **Chạy chương trình**: Mở PowerShell tại thư mục dự án và chạy `.\.venv\Scripts\python.exe main.py`.
5. **Tài khoản dùng thử**: Đăng nhập bằng `admin` và mật khẩu đã đặt trong `scripts.sql`.

---

**Hướng dẫn chi tiết trên Windows**

Nếu cài lần đầu, hãy làm lần lượt từ mục 1 đến mục 8. Nếu đã có cơ sở dữ liệu và thư viện, chuyển đến [mục 8](#8-chạy-chương-trình-và-đăng-nhập).

[Tải mã nguồn](#1-yêu-cầu-và-tải-mã-nguồn) · [SQL Server](#2-cài-sql-server) · [SSMS](#3-kết-nối-sql-server-bằng-ssms) · [Xác thực](#4-bật-đăng-nhập-sql-server) · [Tạo dữ liệu](#5-tạo-cơ-sở-dữ-liệu-và-tài-khoản-admin) · [Thư viện](#6-cài-odbc-python-và-thư-viện) · [Kết nối](#7-kiểm-tra-cấu-hình-kết-nối) · [Đăng nhập](#8-chạy-chương-trình-và-đăng-nhập) · [Xử lý lỗi](#9-các-lỗi-thường-gặp)

Các hình minh họa đánh số thao tác trong khung màu cam. Giao diện thực tế có thể khác đôi chút tùy phiên bản.

### 1. Yêu cầu và tải mã nguồn

Máy cần Python 3.12, SQL Server 2022 trở lên, SQL Server Management Studio (SSMS) và Microsoft ODBC Driver 18 for SQL Server. Hướng dẫn dưới đây dùng SQL Server 2025 Standard Developer.

#### Cách 1. Tải bằng Git

Nếu đã cài [Git cho Windows](https://git-scm.com/downloads/win), mở PowerShell tại thư mục muốn lưu dự án và chạy lần lượt hai lệnh sau.

```powershell
git clone https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH.git
Set-Location HE-THONG-QUAN-LY-NHA-SACH
```

#### Cách 2. Tải tệp ZIP nếu chưa cài Git

1. Mở [trang GitHub của dự án](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH), bấm nút **Code** màu xanh rồi chọn **Download ZIP**.
2. Mở thư mục **Downloads**, nhấp chuột phải vào file ZIP vừa tải, chọn **Extract All... → Extract** để giải nén.
3. Mở thư mục vừa giải nén cho đến khi thấy `main.py`, `requirements.txt` và thư mục `database` nằm cạnh nhau. Đây là **thư mục dự án**. Giữ cửa sổ này để dùng ở các bước sau.

#### Tải các bộ cài

Chỉ tải các thành phần máy chưa có. Nếu đã cài SQL Server, kiểm tra dịch vụ ở mục 2 trước khi cài thêm.

| Phần mềm | Dùng để làm gì? | File tải về |
| :--- | :--- | :--- |
| [SQL Server 2025 Standard Developer](https://aka.ms/sql2025StandardDev) | Lưu dữ liệu nhà sách. | `SQL2025-SSEI-StdDev.exe` |
| [SQL Server Management Studio 22 (SSMS)](https://aka.ms/ssms/22/release/vs_SSMS.exe) | Quản lý SQL Server và chạy file tạo bảng. | `vs_SSMS.exe` |
| [Microsoft ODBC Driver 18 for SQL Server (x64)](https://go.microsoft.com/fwlink/?linkid=2378279) | Giúp Python kết nối với SQL Server. | `msodbcsql.msi` |
| [Python install manager](https://www.python.org/downloads/windows/) | Chọn **Latest Python install manager** rồi tải bản **MSIX** để cài Python 3.12. | `python-manager-*.msix` |

Bản [Standard Developer](https://learn.microsoft.com/en-us/sql/sql-server/editions-and-components-of-sql-server-2025) miễn phí cho học tập, phát triển và kiểm thử. Giấy phép này không cho phép dùng để vận hành nhà sách thực tế.

#### Nếu liên kết tải trực tiếp không hoạt động

- [Trang tải SQL Server](https://www.microsoft.com/en-us/sql-server/sql-server-downloads) — Tìm **SQL Server 2025 Developer** và chọn **Download Standard Developer edition**.
- [Trang tải SSMS](https://learn.microsoft.com/en-us/ssms/install/install) — Chọn **Download SQL Server Management Studio 22 installer**.
- [Trang tải ODBC](https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server) — Chọn **Download Microsoft ODBC Driver 18 for SQL Server (x64)**.
- [Trang tải Python](https://www.python.org/downloads/windows/) — Chọn **Latest Python install manager** và tải bản **MSIX**. Số phiên bản trong tên file có thể thay đổi.

---

### 2. Cài SQL Server

#### Kiểm tra xem máy đã cài SQL Server chưa

Nhấn tổ hợp phím **Windows + R**, gõ `services.msc` rồi nhấn **Enter**. Trong danh sách dịch vụ, tìm dòng có tên **SQL Server (MSSQLSERVER)**.

- Nếu đã có dòng này và đang dùng SQL Server 2022 trở lên, dùng lại bản đã cài. Nếu cột **Status** chưa hiện **Running**, nhấp chuột phải vào dòng đó và chọn **Start**. Chuyển đến mục 3.
- Nếu dịch vụ có tên riêng, ví dụ **SQL Server (SQLEXPRESS)**, kiểm tra dịch vụ đang **Running** rồi chuyển đến mục 3. Dùng `localhost\SQLEXPRESS` trong SSMS và trong cấu hình ở mục 7.
- Nếu máy chưa có dịch vụ **SQL Server (...)**, đóng cửa sổ và làm theo các bước bên dưới. **SQL Server Browser** và **SQL Server Agent** là các dịch vụ khác.

![Hình 01. Cửa sổ Run mở services.msc và dịch vụ SQL Server (MSSQLSERVER) đang Running.](https://raw.githubusercontent.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/main/docs/huong-dan-sql/01-kiem-tra-sql.png)

#### Cài mới bằng chế độ Basic

1. Mở file `SQL2025-SSEI-StdDev.exe`. Nếu Windows hỏi có cho phép cài đặt hay không, bấm **Yes**.
2. Tại màn hình **Select an installation type**, chọn **Basic**.

   ![Hình 02. Trong ba lựa chọn Basic, Custom và Download Media, chọn Basic ở bên trái.](https://raw.githubusercontent.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/main/docs/huong-dan-sql/02-chon-basic.png)

3. Bấm **Accept**, giữ nguyên thư mục cài đặt rồi bấm **Install**.

   ![Hình 03. Lần lượt bấm Accept và Install, giữ nguyên thư mục mặc định.](https://raw.githubusercontent.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/main/docs/huong-dan-sql/03-accept-install.png)

4. Chờ đến khi thấy **Installation has completed successfully**. Kiểm tra **Instance name** là `MSSQLSERVER` rồi bấm **Close**. Đến đây bạn đã cài xong SQL Server. SSMS ở bước sau là công cụ quản lý, không tạo thêm instance.

![Hình 04. Cài đặt thành công với tên MSSQLSERVER. Bấm Close.](https://raw.githubusercontent.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/main/docs/huong-dan-sql/04-cai-thanh-cong.png)

Ở bước này bạn chưa cần đặt mật khẩu `sa`. Bước tiếp theo dùng tài khoản Windows để mở SQL Server vừa cài.

### 3. Kết nối SQL Server bằng SSMS

1. Nếu đã cài SSMS, chuyển đến bước 2. Nếu chưa, mở `vs_SSMS.exe`, bấm **Continue** nếu được hỏi, giữ nguyên lựa chọn mặc định trong **Visual Studio Installer** rồi bấm **Install**.

   ![Hình 05. Chọn Continue nếu được hỏi, rồi Install trong Visual Studio Installer để cài SSMS.](https://raw.githubusercontent.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/main/docs/huong-dan-sql/05-cai-ssms.png)

2. Cài xong, mở **Start**, gõ `SSMS` và chọn **SQL Server Management Studio**.
3. Nếu chưa thấy cửa sổ kết nối, mở **View → Object Explorer** rồi bấm **Connect → Database Engine**.

   ![Hình 06. Trong Object Explorer, bấm Connect rồi chọn Database Engine.](https://raw.githubusercontent.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/main/docs/huong-dan-sql/06-mo-ket-noi.png)

   *Hình 06. Mở kết nối trong Object Explorer. Ảnh từ [Microsoft Learn](https://learn.microsoft.com/en-us/ssms/quickstarts/ssms-connect-query-sql-server#connect-to-a-sql-server-instance).*

4. Điền thông tin theo bảng sau và bấm **Connect**. Nếu dùng instance có tên riêng, thay `localhost` bằng tên máy chủ đã xác định ở mục 2.

| Ô trên màn hình | Giá trị cần chọn hoặc nhập |
| :--- | :--- |
| Server name | `localhost` |
| Authentication | `Windows Authentication` |
| User name và Password | Để Windows tự điền. |
| Trust server certificate | Đánh dấu khi kết nối với SQL Server vừa cài trên máy cá nhân này. |

![Hình 07. Nhập localhost, chọn Windows Authentication, đánh dấu Trust Server Certificate rồi bấm Connect.](https://raw.githubusercontent.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/main/docs/huong-dan-sql/07-windows-authentication.png)

Khi kết nối thành công, cột **Object Explorer** bên trái sẽ có dòng bắt đầu bằng `localhost`. Bấm dấu **+** hoặc mũi tên cạnh dòng đó để thấy các thư mục **Databases** và **Security**.

### 4. Bật đăng nhập SQL Server

Ứng dụng dùng tài khoản SQL Server để đăng nhập. Trong SSMS, tài khoản Windows có quyền `sysadmin` có thể tạo cơ sở dữ liệu và tài khoản ứng dụng. Nếu dùng cách này, giữ `sa` ở trạng thái tắt.

#### Chọn chế độ xác thực

1. Trong **Object Explorer**, nhấp chuột phải vào dòng `localhost` ở trên cùng, chọn **Properties**.

   ![Hình 08. Nhấp chuột phải vào máy chủ localhost rồi chọn Properties ở cuối menu.](https://raw.githubusercontent.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/main/docs/huong-dan-sql/08-server-properties.png)

2. Chọn **Security** ở cột trái. Trong phần **Server authentication**, chọn **SQL Server and Windows Authentication mode**.
3. Bấm **OK**. Nếu SSMS nhắc khởi động lại, bấm **OK** để đóng thông báo. Nếu chế độ này đã bật và dịch vụ đã được khởi động lại từ trước, chuyển đến [mục 5](#5-tạo-cơ-sở-dữ-liệu-và-tài-khoản-admin).

![Hình 09. Trong Server Properties, vào Security, chọn SQL Server and Windows Authentication mode và bấm OK.](https://raw.githubusercontent.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/main/docs/huong-dan-sql/09-che-do-dang-nhap.png)

#### Bật tài khoản `sa` trên máy thực hành (tùy chọn)

Nếu dùng **Windows Authentication** như ở mục 3, bỏ qua hình 10–12 và chuyển đến [khởi động lại dịch vụ](#khởi-động-lại-dịch-vụ-sau-khi-đổi-chế-độ-xác-thực). Chỉ bật `sa` trên máy thực hành riêng khi cần vì tài khoản này có toàn quyền trên máy chủ.

1. Mở **Security → Logins** ngay dưới `localhost`. Nhấp chuột phải vào `sa` và chọn **Properties**.

   ![Hình 10. Mở Security và Logins của máy chủ. Nhấp chuột phải vào sa, chọn Properties.](https://raw.githubusercontent.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/main/docs/huong-dan-sql/10-tim-sa.png)

2. Tại **General**, nhập mật khẩu mới vào **Password** và nhập lại vào **Confirm password**. Nên dùng ít nhất 12 ký tự gồm chữ hoa, chữ thường, số và ký tự đặc biệt.

   ![Hình 11. Hai ô Password và Confirm password trong General phải chứa cùng mật khẩu mới của sa.](https://raw.githubusercontent.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/main/docs/huong-dan-sql/11-mat-khau-sa.png)

3. Chọn **Status** ở cột trái. Tại dòng **Login**, chọn **Enabled** rồi bấm **OK**.

![Hình 12. Vào Status của sa và chọn Enabled trong nhóm Login trước khi bấm OK.](https://raw.githubusercontent.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/main/docs/huong-dan-sql/12-bat-sa.png)

#### Khởi động lại dịch vụ sau khi đổi chế độ xác thực

Khởi động lại dịch vụ một lần để [chế độ đăng nhập mới có hiệu lực](https://learn.microsoft.com/en-us/sql/database-engine/configure-windows/change-server-authentication-mode).

1. Lưu công việc đang làm và đóng phần mềm nhà sách nếu đang mở. Giữ SSMS mở. Khi dịch vụ khởi động lại, các kết nối SQL đang dùng sẽ tạm thời bị ngắt.
2. Trong **Object Explorer**, nhấp chuột phải vào dòng **localhost** ở trên cùng, chọn **Restart** rồi bấm **Yes** để xác nhận. Nếu Windows hỏi quyền, bấm **Yes**.

   ![Hình 13. Nhấp phải localhost, chọn Restart và xác nhận Yes để khởi động lại dịch vụ MSSQLSERVER một lần.](https://raw.githubusercontent.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/main/docs/huong-dan-sql/13-restart.png)

3. Chờ dịch vụ chạy lại. Để kiểm tra, nhấn **Windows + R**, nhập `services.msc` rồi nhấn **Enter**. Khi dòng **SQL Server (MSSQLSERVER)** hiện **Running**, quay lại SSMS. Bạn không cần khởi động lại máy tính.

Kết nối lại trong SSMS bằng **Windows Authentication** như ở mục 3 rồi chuyển đến [mục 5](#5-tạo-cơ-sở-dữ-liệu-và-tài-khoản-admin). Nếu đã bật `sa` và muốn dùng tài khoản này, làm theo hướng dẫn dưới đây.

#### Đăng nhập SSMS bằng `sa` (tùy chọn)

Trong **Object Explorer**, nếu phiên Windows vẫn đang kết nối, nhấp chuột phải vào `localhost` và chọn **Disconnect**. Sau đó chọn **Connect → Database Engine** như hình 06 và điền thông tin theo bảng sau.

| Ô trên màn hình | Giá trị |
| :--- | :--- |
| Server name | `localhost` |
| Authentication | `SQL Server Authentication` |
| Login hoặc User name | `sa` |
| Password | Mật khẩu vừa đặt cho `sa`. |

![Hình 14. Chọn SQL Server Authentication. Nhập sa, mật khẩu và bấm Connect.](https://raw.githubusercontent.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/main/docs/huong-dan-sql/14-dang-nhap-sa.png)

Giữ lựa chọn **Trust server certificate** như mục 3 rồi bấm **Connect**. Khi thấy lại **Databases** và **Security**, giữ cửa sổ này để tạo dữ liệu. Tài khoản `sa` có toàn quyền trên SQL Server, chỉ dùng trong SSMS để thiết lập hệ thống.

### 5. Tạo cơ sở dữ liệu và tài khoản admin

File [`database/scripts.sql`](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/blob/main/database/scripts.sql) đã có đủ lệnh để tạo **CSDLQLNHASACH**, **20 bảng**, **4 nhóm quyền** và tài khoản **`admin`**. Bạn chỉ cần chạy file một lần.

> **Kiểm tra trước khi chạy**
> - Mở **Databases**. Nếu đã thấy `CSDLQLNHASACH`, bỏ qua bước tạo mới và kiểm tra theo bước 3. Không xóa dữ liệu cũ.
> - Mở **Security → Logins**. Nếu đã có `admin` từ phần mềm khác, hãy dùng máy chủ thử nghiệm riêng. Script giữ nguyên mật khẩu cũ và cấp thêm quyền quản lý tài khoản SQL cho `admin`.

#### Bước 1. Mở file và đặt mật khẩu để đăng nhập phần mềm

1. Trong SSMS, kiểm tra đúng máy chủ và tài khoản quản trị rồi nhấn **Ctrl + O**.
2. Trong thư mục dự án ở mục 1, mở `database`, chọn `scripts.sql` rồi bấm **Open**. Nếu SSMS hỏi lại, kết nối với cùng máy chủ và tài khoản quản trị như ở mục 4.

   ![Hình 15. Trong cửa sổ Open File, chọn scripts.sql trong thư mục database của dự án rồi bấm Open.](https://raw.githubusercontent.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/main/docs/huong-dan-sql/15-mo-scripts.png)

3. Nhấn **Ctrl + F**, tìm `ADMIN_PASSWORD` rồi nhấn **Esc** để đóng ô tìm kiếm. Bạn sẽ thấy dòng sau ở gần đầu file.

   ```sql
   WITH PASSWORD = N'ADMIN_PASSWORD',
   ```

4. Trong file đang mở, chỉ thay phần chữ `ADMIN_PASSWORD` bằng mật khẩu mới cho `admin`. Giữ nguyên chữ `N`, hai dấu nháy đơn và dấu phẩy cuối dòng. Chọn mật khẩu mạnh, khác mật khẩu quản trị máy chủ. Để dễ nhập vào câu lệnh SQL, tránh dùng dấu nháy đơn trong mật khẩu.
5. Ghi nhớ mật khẩu `admin` để dùng ở mục 8. Không bấm **Ctrl + S**.

![Hình 16. Ở dòng WITH PASSWORD của CREATE LOGIN admin, chỉ thay chữ ADMIN_PASSWORD bên trong hai dấu nháy.](https://raw.githubusercontent.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/main/docs/huong-dan-sql/16-doi-mat-khau-admin.png)

#### Bước 2. Tạo toàn bộ bảng

1. Bấm vào vùng chứa mã SQL. Nhấn **Ctrl + A** để chọn toàn bộ nội dung, sau đó bấm **Execute** hoặc nhấn **F5**.

   ![Hình 17. Nhấn Ctrl + A để chọn cả file scripts.sql rồi nhấn F5 hoặc bấm Execute đúng một lần.](https://raw.githubusercontent.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/main/docs/huong-dan-sql/17-chay-toan-bo.png)

2. Đợi chạy xong và xem tab **Messages** phía dưới. Nếu thấy dòng lỗi màu đỏ, ghi lại lỗi đầu tiên và xem [mục 9](#9-các-lỗi-thường-gặp). Không bấm **F5** lần nữa vì một số bảng có thể đã được tạo.
3. Đóng tab `scripts.sql`. Nếu SSMS hỏi có lưu thay đổi không, chọn **Don't Save** để tránh lưu mật khẩu thật vào mã nguồn.

![Hình 18. Kiểm tra lỗi trong Messages và chọn Don't Save khi đóng scripts.sql để không lưu mật khẩu.](https://raw.githubusercontent.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/main/docs/huong-dan-sql/18-messages.png)

#### Bước 3. Kiểm tra kết quả

Trong **Object Explorer**, nhấp chuột phải vào **Databases**, chọn **Refresh**. Mở **Databases → CSDLQLNHASACH → Tables**. Bạn sẽ thấy các bảng như `dbo.NHAN_VIEN`, `dbo.SAN_PHAM` và `dbo.PHIEU_NHAP`.

![Hình 19. Chọn Refresh trên Databases rồi mở CSDLQLNHASACH và Tables để xem các bảng đã tạo.](https://raw.githubusercontent.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/main/docs/huong-dan-sql/19-kiem-tra-bang.png)

#### Kiểm tra số bảng, khóa ngoại, nhóm quyền và tài khoản `admin` bằng SQL

Bấm **New Query**, sao chép đoạn sau vào cửa sổ trống rồi nhấn **F5**. Đoạn này chỉ đọc dữ liệu, có thể chạy lại để kiểm tra.

```sql
USE [CSDLQLNHASACH];
GO

SELECT (SELECT COUNT(*) FROM sys.tables
        WHERE schema_id = SCHEMA_ID(N'dbo') AND name != N'sysdiagrams') AS SoBang,
       (SELECT COUNT(*) FROM sys.foreign_keys
        WHERE schema_id = SCHEMA_ID(N'dbo')) AS SoKhoaNgoai,
       (SELECT COUNT(*) FROM sys.database_principals
        WHERE type = 'R' AND name IN
        (N'rl_QuanLy', N'rl_ThuNgan', N'rl_NhanVienKho', N'rl_KeToan')) AS SoNhomQuyen;

SELECT MANV, TENNV, VAITRO
FROM dbo.NHAN_VIEN
WHERE MANV = 'admin';
```

Trong tab **Results**, bảng đầu tiên cần có các số `20`, `23`, `4`. Bảng thứ hai có một dòng gồm `admin`, `Quản trị viên` và `Quản trị hệ thống`.

![Hình 20. Kết quả mẫu của truy vấn kiểm tra gồm 20 bảng, 23 khóa ngoại, 4 nhóm quyền và hồ sơ admin.](https://raw.githubusercontent.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/main/docs/huong-dan-sql/20-ket-qua-kiem-tra.png)

| Nhóm dữ liệu | Các bảng |
| :--- | :--- |
| Nhân viên và ca làm việc | `NHAN_VIEN`, `CA_LAM_VIEC`, `LAMCA` |
| Sản phẩm | `SAN_PHAM`, `SACH`, `SAN_PHAM_KHAC` |
| Danh mục | `TAC_GIA`, `THE_LOAI`, `NHA_XUAT_BAN`, `THUONG_HIEU`, `THUOC_TG`, `THUOC_TL` |
| Nhà cung cấp và nhập hàng | `NHA_CUNG_CAP`, `PHIEU_NHAP`, `CHI_TIET_PHIEU_NHAP` |
| Bán hàng và khuyến mãi | `CHUONG_TRINH_KM`, `HOA_DON`, `CHI_TIET_HOA_DON` |
| Đổi trả | `PHIEU_DOI_TRA`, `CHI_TIET_DOI_TRA` |

---

### 6. Cài ODBC, Python và thư viện

#### Bước 1. Cài ODBC Driver 18

Mở `msodbcsql.msi` đã tải ở mục 1, bấm **Next**, chọn đồng ý với điều khoản, giữ nguyên các tùy chọn rồi bấm **Next → Install → Finish**.

#### Bước 2. Cài Python và thư viện của dự án

1. Nếu lệnh `py -3.12 --version` đã hiển thị Python 3.12, bỏ qua bước cài Python và bắt đầu từ lệnh tạo `.venv` bên dưới. Nếu chưa có Python, mở tệp `.msix` đã tải và bấm **Install** để cài Python install manager.
2. Quay lại thư mục chứa `main.py` và `requirements.txt`. Bấm vào **thanh địa chỉ** ở phía trên cửa sổ thư mục, gõ `powershell` rồi nhấn **Enter**.
3. Trong cửa sổ PowerShell vừa mở, sao chép **từng dòng** dưới đây và nhấn **Enter**. Chờ mỗi lệnh chạy xong rồi mới nhập dòng tiếp theo.

```powershell
py install 3.12
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Dòng đầu cài Python 3.12. Dòng thứ hai tạo thư mục `.venv` để chứa thư viện riêng của dự án. Dòng cuối cài `PySide6` để hiển thị giao diện, `pyodbc` để kết nối SQL Server và `XlsxWriter` để xuất báo cáo Excel. Quá trình tải có thể mất vài phút.

#### Bước 3. Kiểm tra máy đã nhận driver

Trong cùng cửa sổ PowerShell, chạy lệnh sau.

```powershell
.\.venv\Scripts\python.exe -c "import PySide6, pyodbc, xlsxwriter; print(pyodbc.drivers())"
```

Nếu danh sách có `ODBC Driver 18 for SQL Server`, bạn đã cài đủ thư viện và driver. Giữ cửa sổ PowerShell để chạy chương trình.

### 7. Kiểm tra cấu hình kết nối

Tệp [`database/connection.py`](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/blob/main/database/connection.py) đã đặt máy chủ `localhost` và cơ sở dữ liệu `CSDLQLNHASACH`. Nếu bạn dùng `localhost` trong SSMS, giữ nguyên cấu hình mặc định.

**Nếu SQL Server có tên riêng**, hãy đặt tên máy chủ giống hệt ô **Server name** trong SSMS. Ví dụ, với dịch vụ **SQL Server (SQLEXPRESS)**, chạy lệnh sau trong PowerShell.

```powershell
$env:BOOKHUB_SQL_SERVER = 'localhost\SQLEXPRESS'
```

Lệnh dưới đây in cấu hình mà ứng dụng sẽ dùng. Kết nối thực tế được mở khi đăng nhập.

```powershell
.\.venv\Scripts\python.exe -c "from database.connection import Database; db = Database(); print(db.server, db.database, db.driver)"
```

Kết quả mặc định là `localhost CSDLQLNHASACH ODBC Driver 18 for SQL Server`. Nếu dùng `SQLEXPRESS`, tên máy chủ ở đầu kết quả sẽ là `localhost\SQLEXPRESS`.

#### Đặt lại cấu hình nếu kết quả khác thông tin trong SSMS

Chạy các lệnh sau trong cùng cửa sổ PowerShell. Thay `localhost` bằng tên máy chủ thực tế nếu cần.

```powershell
$env:BOOKHUB_SQL_SERVER = 'localhost'
$env:BOOKHUB_SQL_DATABASE = 'CSDLQLNHASACH'
$env:BOOKHUB_SQL_DRIVER = 'ODBC Driver 18 for SQL Server'
$env:BOOKHUB_SQL_ENCRYPT = 'yes'
$env:BOOKHUB_TRUST_SERVER_CERTIFICATE = 'yes'
```

Ứng dụng đọc biến môi trường qua `os.getenv()`. Tệp `.env` không được nạp tự động. Để giữ cấu hình giữa các phiên, mở **Edit environment variables for your account → User variables**, chỉnh biến tương ứng và mở lại PowerShell. Nhập thông tin đăng nhập trong ứng dụng. Khi dùng máy chủ từ xa, nên dùng chứng chỉ hợp lệ và đặt `BOOKHUB_TRUST_SERVER_CERTIFICATE` thành `no`.

### 8. Chạy chương trình và đăng nhập

Trong cùng cửa sổ PowerShell, tại thư mục có `main.py`, chạy lệnh sau.

```powershell
.\.venv\Scripts\python.exe main.py
```

#### Tài khoản dùng thử

1. Tại màn hình **ĐĂNG NHẬP HỆ THỐNG**, nhập **Tài khoản** là `admin` và **Mật khẩu** đã đặt thay cho `ADMIN_PASSWORD` ở mục 5. Chỉ nhập mật khẩu, bỏ chữ `N` và hai dấu nháy của câu lệnh SQL.
2. Bấm **Đăng nhập**. Khi thấy trang **Tổng quan** và tên **Quản trị viên** ở góc dưới bên trái, bạn đã đăng nhập thành công.
3. Chọn **QUẢN LÝ KHO → Sản phẩm**. Nếu thấy **Tổng số sản phẩm: 0** thì quá trình cài mới đã hoàn tất. File SQL chưa thêm sản phẩm mẫu.
4. Để kiểm tra báo cáo kho, dùng tài khoản `admin` và mở **BÁO CÁO → Trung tâm báo cáo → BÁO CÁO HÀNG HÓA / KHO**. Chọn **Tồn kho hiện tại**, **Báo cáo nhập xuất tồn** hoặc **Xuất nhập tồn chi tiết** (thẻ kho). Khi chưa có dữ liệu, báo cáo có thể trống.

#### Tạo tài khoản nhân viên đầu tiên (nếu cần)

Đăng nhập bằng `admin`, chọn **QUẢN LÝ NHÂN SỰ → Nhân viên → + Thêm nhân viên**. Điền họ tên, chọn vai trò, nhập và xác nhận mật khẩu rồi bấm **Tạo tài khoản**. Ghi lại mã được cấp, ví dụ `NV001`. Nhân viên dùng mã này và mật khẩu vừa đặt để đăng nhập.

> **Sau khi tạo hoặc chỉnh sửa tài khoản**, chọn **Đăng xuất** rồi đăng nhập lại bằng tài khoản cần kiểm tra để phần mềm tải đúng quyền mới. Nếu chỉ thêm nhân viên, đổi mật khẩu hoặc đổi vai trò, bạn không cần khởi động lại SQL Server.

#### Những lần mở phần mềm sau

Mở thư mục chứa `main.py`, gõ `powershell` vào thanh địa chỉ và nhấn **Enter**. Nếu đã đặt biến môi trường tạm thời ở mục 7, hãy đặt lại trong cửa sổ mới. Chạy `.\.venv\Scripts\python.exe main.py`. Không cần mở SSMS hay chạy lại file SQL.

---

### 9. Các lỗi thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| Không tìm thấy `py`, `main.py` hoặc `requirements.txt` | Mở lại PowerShell sau khi cài Python. Dùng `Get-ChildItem` để kiểm tra thư mục hiện tại có hai tệp của dự án. |
| Thiếu mô-đun Python hoặc không tìm thấy driver | Chạy lại lệnh cài thư viện ở mục 6. Kiểm tra cả trình điều khiển ODBC 18 x64 trên Windows và gói `pyodbc` trong `.venv`. |
| Không kết nối được `localhost` | Kiểm tra tên máy chủ trong SSMS và trạng thái **Running** tại `services.msc`. Đặt `BOOKHUB_SQL_SERVER` theo đúng tên máy chủ nếu dùng instance có tên riêng. |
| Không thể chọn **Restart** trong SSMS | Mở `services.msc` với quyền quản trị, chọn đúng dịch vụ SQL Server rồi chọn **Restart**. |
| SSMS báo lỗi chứng chỉ trên máy cá nhân | Kiểm tra đúng máy chủ cục bộ trước khi chọn **Trust server certificate**. |
| Không đăng nhập được bằng `sa` | Dùng **Windows Authentication** để kiểm tra chế độ xác thực, trạng thái đăng nhập của `sa` và việc khởi động lại dịch vụ sau khi đổi chế độ. |
| SQL Server từ chối mật khẩu | Đặt mật khẩu đủ dài, có chữ hoa, chữ thường, chữ số và ký tự đặc biệt. Kiểm tra những đối tượng đã tạo trước khi sửa lỗi. |
| SQL Server báo `already exists` | Dùng truy vấn ở mục 5 để kiểm tra dữ liệu đã có. Tránh xóa dữ liệu hay chạy lại toàn bộ tập lệnh. |
| Lỗi tại `GRANT CREATE LOGIN TO admin` | Kiểm tra quyền quản trị và phiên bản máy chủ trong **Properties → General**. Quyền [`CREATE LOGIN`](https://learn.microsoft.com/en-us/sql/t-sql/statements/grant-server-permissions-transact-sql) yêu cầu SQL Server 2022 trở lên. |
| `admin` không đăng nhập được | Thử đăng nhập trong SSMS bằng **SQL Server Authentication**. Nếu thành công, kiểm tra cấu hình ở mục 7. Nếu `admin` đã có trước đó, mật khẩu cũ vẫn còn hiệu lực. |
| Không thấy menu **Nhân viên** | Đăng xuất và đăng nhập bằng `admin`. Chỉ tài khoản này có menu quản lý nhân viên. |
| PowerShell báo không tìm thấy `.\.venv\Scripts\python.exe` | Mở thư mục chứa `main.py` rồi chạy lại lệnh tạo môi trường ảo và cài thư viện ở mục 6. |
| SSMS kết nối được nhưng phần mềm không tìm thấy máy chủ | So sánh **Server name** trong SSMS với giá trị `BOOKHUB_SQL_SERVER` ở mục 7. Đặt lại biến và chạy phần mềm trong cùng cửa sổ PowerShell. |

---

## Thành viên

| Mã SV | Họ và tên | GitHub | Email commit | Vai trò |
|---|---|---|---|---|
| 25S1020043 | Nguyễn Quang Hưng | [hungissmeee](https://github.com/hungissmeee) | `124746286+hungissmeee@users.noreply.github.com`, `ybhung07@gmail.com` | Nhóm trưởng |
| 25S1020033 | Nguyễn Trung Hậu | [nguyentrunghauqh2-netizen](https://github.com/nguyentrunghauqh2-netizen) | `nguyentrunghauqh2@gmail.com` | Thành viên |
| 25S1020037 | Trần Hưng Hiếu | [hiramytran-dev](https://github.com/hiramytran-dev) | `hiramytran@gmail.com` | Thành viên |
| 25S1020079 | Châu Nguyên Phúc | [pcphuc](https://github.com/pcphuc) | `pcphuc007@gmail.com` | Thành viên |
| 25S1020105 | Nguyễn Văn Thuận | [vanthuan230620079865-lab](https://github.com/vanthuan230620079865-lab) | `Vanthuan230620079865@gmail.com`, `VANTHUAN230620079865` | Thành viên |
| 25S1020051 | Cao Tiến Khang | [caotienkhang2007-dev](https://github.com/caotienkhang2007-dev) | `CAOTIENKHANG2007@GMAIL.COM`, `caotienkhang2007@gmail.com` | Thành viên |
| 25S1020040 | Nguyễn Văn Hoàng | [nguyenvanhoang070207-arch](https://github.com/nguyenvanhoang070207-arch) | `nguyenvanhoang070207@gmail.com` | Thành viên |

---

## Phân công và đóng góp

| Mã SV | Họ và tên | Nhiệm vụ chính | PR tiêu biểu | Đóng góp (%) |
|---|---|---|---|---|
| 25S1020043 | Nguyễn Quang Hưng | Thêm **sách và sản phẩm khác**. Tìm, lọc **nhà cung cấp và hóa đơn**, xem chi tiết và in hóa đơn. Lập **báo cáo bán hàng và doanh thu**. Cùng Phúc thiết kế CSDL và viết SQL. Thiết lập **Git**, quy ước mã, kênh trao đổi và tài liệu nhóm. Cấu hình kết nối, chuẩn hóa mã nguồn và giao diện, viết hướng dẫn cài đặt. Tự động hóa kiểm thử sản phẩm và báo cáo, duyệt và gộp PR. | [#3](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/3), [#4](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/4), [#8](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/8), [#20](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/20), [#28](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/28), [#38](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/38), [#39](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/39), [#66](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/66) | 100 |
| 25S1020033 | Nguyễn Trung Hậu | Xử lý **đăng nhập SQL Server**, đăng xuất, đổi mật khẩu và kiểm tra độ dài, ký tự đặc biệt. Thêm, tự sinh mã, tra cứu, sửa và đổi trạng thái **nhà cung cấp**. Tạo, quản lý **ca làm việc** và xóa ca đủ điều kiện. Lập **phiếu đổi trả**, chọn cách xử lý, tính tiền hoàn và cập nhật kho. Phân tích yêu cầu, kiểm thử tài khoản, nhà cung cấp và đổi trả. | [#7](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/7), [#21](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/21), [#29](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/29), [#30](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/30), [#49](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/49), [#63](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/63) | 95 |
| 25S1020037 | Trần Hưng Hiếu | Tra cứu, xem chi tiết và sửa **sản phẩm**. Xem và in **phiếu nhập**. Ghi nhận **tiền cuối ca**. Kiểm tra hóa đơn và số lượng được **đổi trả**. Phác thảo giao diện, cập nhật kiểm thử quản lý nhân viên. | [#15](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/15), [#16](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/16), [#19](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/19), [#22](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/22), [#34](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/34), [#50](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/50), [#58](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/58) | 90 |
| 25S1020079 | Châu Nguyên Phúc | Cùng Hưng thiết kế **CSDL** và viết SQL. Tra cứu, thêm, sửa và xóa mềm **danh mục** tác giả, thể loại, nhà xuất bản và thương hiệu. Tìm, lọc **phiếu nhập** và kiểm thử chức năng tra cứu. Xem danh sách và lịch sử **ca làm việc**, đăng ký ca đang diễn ra. Thiết kế màn hình chọn **báo cáo**, lọc dữ liệu và tích hợp mã xuất Excel của Thuận. | [#25](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/25), [#33](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/33), [#40](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/40), [#41](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/41), [#65](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/65) | 91 |
| 25S1020105 | Nguyễn Văn Thuận | Thêm và xem chi tiết **nhân viên**, tạo tài khoản, đổi vai trò, khóa và mở khóa. Tìm, lọc, tạo, đổi tên và ngừng **khuyến mãi**. Xử lý **hủy hóa đơn** theo điều kiện, hoàn hàng vào kho và cập nhật giao diện. Viết chức năng **xuất báo cáo Excel**. Phác thảo luồng nghiệp vụ theo vai trò, kiểm thử nhân viên và khuyến mãi. | [#12](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/12), [#24](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/24), [#31](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/31), [#59](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/59), [#60](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/60) | 92 |
| 25S1020051 | Cao Tiến Khang | Xóa mềm **sản phẩm** hết hàng. Sửa và hủy **phiếu nhập** theo điều kiện. Xây dựng và kiểm thử **giỏ hàng**, kiểm tra tồn kho và lập **hóa đơn**. Xây dựng **báo cáo tồn kho**, **báo cáo nhập – xuất – tồn** và **thẻ kho**. Rà soát, vẽ lại ERD và lược đồ quan hệ. | [#26](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/26), [#35](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/35), [#44](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/44), [#67](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/67) | 92 |
| 25S1020040 | Nguyễn Văn Hoàng | Tra cứu **nhân viên**. Lập **phiếu nhập** và thêm sản phẩm. Áp dụng khuyến mãi, tính **tiền phải trả và tiền thừa**. Phân quyền, tra cứu, lọc và xóa **phiếu đổi trả**, hoàn tác thay đổi tồn kho. Lập Product Backlog, ước lượng và sắp xếp công việc theo ưu tiên. Kiểm thử nhập hàng, thanh toán và đổi trả. | [#10](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/10), [#37](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/37), [#48](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/48), [#55](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/55), [#62](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/pull/62) | 90 |

**Ghi chú**:

- Commit [`13ebb44`](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/commit/13ebb44b69a9dd3894e7a76085808a0835010f16) do Nguyễn Quang Hưng (25S1020043) tạo. Hưng và Châu Nguyên Phúc (25S1020079) cùng viết phần SQL trong commit này.
- Nguyễn Văn Thuận (25S1020105) viết chức năng xuất báo cáo Excel. Nguyễn Văn Thuận và Châu Nguyên Phúc (25S1020079) dùng chung máy. Phúc đưa mã của cả hai lên GitHub trong cùng commit [`067d6cc`](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/commit/067d6ccaa26e8229d69143246150922cec35aeb3).
- Ba commit [`c2a6ab3`](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/commit/c2a6ab3f8fc4c3003727a9de0c4b70c5ce14894b), [`46e659f`](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/commit/46e659f56a746c5bd8e8a4de4ff38b85a57d93f2) và [`59dc61b`](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/commit/59dc61b2608a8e4c722b13b45287105c504bab39) của Nguyễn Văn Thuận (25S1020105) dùng giá trị `VANTHUAN230620079865` ở trường email nên GitHub chưa liên kết chúng với tài khoản của Thuận.
