# Tổng quan
- Môn học: Công Nghệ Phần Mềm
    - Tên dự án: Hệ thống quản lý nhà sách
    - Giảng viên: Trần Văn Long
- Thành viên:
  - [Nguyễn Quang Hưng](https://github.com/hungissmeee) - 25S1020043
  - [Nguyễn Trung Hậu](https://github.com/nguyentrunghauqh2-netizen) - 25S1020033
  - [Trần Hưng Hiếu](https://github.com/hiramytran-dev) - 25S1020037
  - [Châu Nguyên Phúc](https://github.com/pcphuc) - 25S1020079
  - [Nguyễn Văn Thuận](https://github.com/vanthuan230620079865-lab) - 25S1020105
  - [Cao Tiến Khang](https://github.com/caotienkhang2007-dev) - 25S1020051
  - [Nguyễn Văn Hoàng](https://github.com/nguyenvanhoang070207-arch) - 25S1020040
- Công nghệ:
  - Ngôn ngữ: Python
  - Database: SQL Server

---

## Mục Lục
- [1. Giới thiệu dự án](#1-giới-thiệu-dự-án)
- [2. Đối tượng sử dụng hệ thống](#2-đối-tượng-sử-dụng-hệ-thống)
- [3. Quy ước viết mã](#3-quy-ước-viết-mã)
- [4. Hướng dẫn cài đặt](#4-hướng-dẫn-cài-đặt)
  - [4.1. Tải mã nguồn và bộ cài](#41-tải-mã-nguồn-và-bộ-cài)
  - [4.2. Cài SQL Server 2025 Standard Developer](#42-cài-sql-server-2025-standard-developer)
  - [4.3. Mở SQL Server bằng SSMS](#43-mở-sql-server-bằng-ssms)
  - [4.4. Bật đăng nhập SQL và đặt mật khẩu cho sa](#44-bật-đăng-nhập-sql-và-đặt-mật-khẩu-cho-sa)
  - [4.5. Tạo cơ sở dữ liệu, các bảng và tài khoản admin](#45-tạo-cơ-sở-dữ-liệu-các-bảng-và-tài-khoản-admin)
  - [4.6. Cài trình điều khiển ODBC, Python và thư viện](#46-cài-trình-điều-khiển-odbc-python-và-thư-viện)
  - [4.7. Kiểm tra file kết nối](#47-kiểm-tra-file-kết-nối)
  - [4.8. Mở phần mềm và đăng nhập](#48-mở-phần-mềm-và-đăng-nhập)
- [5. Các lỗi thường gặp](#5-các-lỗi-thường-gặp)

---

## 1. Giới Thiệu Dự Án

Dự án xây dựng giải pháp quản lý tập trung cho mô hình kinh doanh nhà sách với danh mục hàng hóa đa dạng (sách giáo khoa, sách tham khảo, từ điển, văn phòng phẩm, dụng cụ học tập và các mặt hàng tiêu dùng khác).

**Mục tiêu chính của dự án:**
- Thay thế phương thức ghi chép sổ sách thủ công bằng hệ thống cơ sở dữ liệu quan hệ chuẩn hóa, nhất quán.
- Tự động hóa việc theo dõi biến động tồn kho qua từng phiếu nhập, hóa đơn bán hàng và phiếu đổi trả.
- Minh bạch hóa doanh thu theo từng ca làm việc và phân quyền thao tác chặt chẽ theo vai trò nhân sự.

---

## 2. Đối Tượng Sử Dụng Hệ Thống

| Vai trò | Chức năng & Quyền hạn chính |
| :--- | :--- |
| **Quản lý** | Giám sát nhân sự, kiểm tra hàng hóa, phê duyệt phiếu đổi trả trong ngày, xử lý sự cố đền bù hàng hỏng/vỡ. |
| **Nhân viên kho** | Thêm mới thông tin sản phẩm, lập phiếu nhập kho, phiếu xuất chuyển kho và kiểm soát số lượng tồn. |
| **Nhân viên thu ngân** | Quét mã vạch lập hóa đơn, áp dụng khuyến mãi, nhận thanh toán, in phiếu tính tiền và chốt tiền cuối ca. |
| **Kế toán** | Tổng hợp doanh thu từ hóa đơn bán hàng, đối soát chi phí nhập kho và xuất hóa đơn đỏ (VAT) theo yêu cầu. |

---

# 3. Quy ước viết mã

## 3.1. Quy tắc đặt tên
| Kiểu | Mô tả | Ví dụ |
| :--- | :--- | :--- |
| `snake_case` | Tất cả các chữ cái đều viết thường, các từ được nối với nhau bằng dấu gạch dưới (`_`). | `coding_conv`, `ma_sach` |
| `PascalCase` (CapWords) | Chữ cái đầu tiên của mỗi từ đều viết hoa, không sử dụng dấu gạch dưới. | `CodingConv`, `HoaDon` |
| `UPPER_SNAKE_CASE` | Tất cả các chữ cái đều viết hoa, các từ được nối với nhau bằng dấu gạch dưới (`_`). | `FIRST_WEEK_DAY`, `MAX_ITEMS` |
| `_leading_underscore` | Có một dấu gạch dưới ở đầu để biểu thị thành phần sử dụng nội bộ (private/protected). | `_tinh_tong_tien` |

## 3.2. Quy tắc sử dụng khi code
| Loại | Kiểu | Ví dụ | Ghi chú |
| :--- | :--- | :--- | :--- |
| Tên biến | `snake_case` | `first_name`, `so_luong_ton` | Danh từ |
| Tham số | `snake_case` | `display_time`, `ma_nhan_vien` | Danh từ |
| Hằng số | `UPPER_SNAKE_CASE` | `FIRST_WEEK_DAY`, `VAT_RATE` | Viết hoa toàn bộ, có gạch dưới giữa các từ |
| Tên class, Enum, Exception | `PascalCase` | `CreateUser`, `PhieuNhap`, `BookNotFoundError` | Danh từ (Exception dùng hậu tố `Error`) |
| Thuộc tính (Attribute/Property) | `snake_case` | `background_color`, `don_gia` | Danh từ |
| Hàm, phương thức (Function/Method) | `snake_case` | `get_age()`, `tinh_thanh_tien()` | Động từ hoặc cụm động từ |
| Thành phần nội bộ (Private) | `_snake_case` | `_validate_input()` | Bắt đầu bằng 1 dấu gạch dưới |
| Tên file (Module) & thư mục (Package) | `snake_case` | `book_service.py`, `repositories` | Viết thường toàn bộ, nối bằng gạch dưới |
| Lớp trừu tượng / Giao diện (`ABC`, `Protocol`) | `PascalCase` | `BaseRepository`, `PaymentProtocol` | Dùng tiền tố `Base` hoặc hậu tố `ABC`/`Protocol` |

## 3.3. Quy định phân bố mã nguồn
- Tên file mã nguồn Python (`.py`) phải viết theo quy tắc `snake_case` và phản ánh đúng nội dung bên trong. Mỗi file thường chứa một class chính trùng nghĩa với tên file (ví dụ: class `Student` đặt trong file `student.py`, class `HoaDon` đặt trong file `hoa_don.py`).
- Cho phép gộp các class phụ trợ nhỏ, `Enum`, `dataclass` hoặc các lớp ngoại lệ (`Exception`) có liên quan mật thiết trong cùng một module (`.py`) để tránh phân mảnh file không cần thiết.
- Python không có từ khóa `interface` riêng biệt; các giao diện chuẩn được định nghĩa thông qua lớp cơ sở trừu tượng (`abc.ABC`) hoặc `typing.Protocol` và phải được khai báo trong các module riêng biệt (ví dụ: `base_repository.py` hoặc đặt trong package `interfaces/`).
- Các thư mục chức năng (package) cần được tổ chức rõ ràng theo từng tầng (như `models/`, `repositories/`, `services/`, `ui/`) và có file `__init__.py` để quản lý việc import.

---

# 4. Hướng dẫn cài đặt

Hướng dẫn này dành cho máy cá nhân chạy **Windows 11 64-bit**. Bạn chỉ cần cài **một instance SQL Server**. Giữ tên mặc định `MSSQLSERVER` và nhập `localhost` mỗi khi được hỏi tên máy chủ. `localhost` nghĩa là máy tính bạn đang dùng.

> **Cách xem hình** — Làm theo số thứ tự trong các khung màu cam. Các hình mô phỏng tập trung vào những nút cần bấm, nên giao diện thực tế có thể khác đôi chút. Hình 06 là ảnh chụp từ tài liệu Microsoft.

| Khi nào? | Dùng tài khoản nào? |
| :--- | :--- |
| Lần đầu mở SQL Server bằng SSMS | Chọn **Windows Authentication**. Máy tự dùng tài khoản Windows hiện tại. |
| Sau khi cài xong SQL Server | Đặt mật khẩu cho `sa` để tạo cơ sở dữ liệu trong SSMS. |
| Khi mở phần mềm quản lý nhà sách | Dùng `admin` với mật khẩu tự đặt trong file SQL ở mục 4.5. |

## 4.1. Tải mã nguồn và bộ cài

**Tải mã nguồn**

1. Mở [trang GitHub của dự án](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH), bấm nút **Code** màu xanh rồi chọn **Download ZIP**.
2. Mở thư mục **Downloads**, nhấp chuột phải vào file ZIP vừa tải, chọn **Extract All... → Extract** để giải nén.
3. Mở thư mục vừa giải nén cho đến khi thấy `main.py`, `requirements.txt` và thư mục `database` nằm cạnh nhau. Đây là **thư mục dự án**. Giữ cửa sổ này để dùng ở các bước sau.

**Tải các bộ cài**

Bấm lần lượt vào tên phần mềm trong bảng. Tải xong, bắt đầu cài từ mục 4.2.

| Phần mềm | Dùng để làm gì? | File tải về |
| :--- | :--- | :--- |
| [SQL Server 2025 Standard Developer](https://aka.ms/sql2025StandardDev) | Lưu dữ liệu nhà sách. | `SQL2025-SSEI-StdDev.exe` |
| [SQL Server Management Studio 22 (SSMS)](https://aka.ms/ssms/22/release/vs_SSMS.exe) | Quản lý SQL Server và chạy file tạo bảng. | `vs_SSMS.exe` |
| [Microsoft ODBC Driver 18 for SQL Server (x64)](https://go.microsoft.com/fwlink/?linkid=2378279) | Giúp Python kết nối với SQL Server. | `msodbcsql.msi` |
| [Python install manager](https://www.python.org/ftp/python/pymanager/python-manager-26.5.msix) | Cài Python 3.12 để chạy phần mềm. | `python-manager-26.5.msix` |

Bản [Standard Developer](https://learn.microsoft.com/en-us/sql/sql-server/editions-and-components-of-sql-server-2025) miễn phí cho học tập, phát triển và kiểm thử. Giấy phép này không cho phép dùng để vận hành nhà sách thực tế.

<details>
<summary>Nếu bấm vào tên phần mềm mà không tải được</summary>

- [Trang tải SQL Server](https://www.microsoft.com/en-us/sql-server/sql-server-downloads) — Tìm **SQL Server 2025 Developer** và chọn **Download Standard Developer edition**.
- [Trang tải SSMS](https://learn.microsoft.com/en-us/ssms/install/install) — Chọn **Download SQL Server Management Studio 22 installer**.
- [Trang tải ODBC](https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server) — Chọn **Download Microsoft ODBC Driver 18 for SQL Server (x64)**.
- [Trang tải Python](https://www.python.org/downloads/windows/) — Chọn **Latest Python install manager** và tải bản **MSIX**. Số phiên bản trong tên file có thể thay đổi.

</details>

## 4.2. Cài SQL Server 2025 Standard Developer

**Kiểm tra xem máy đã cài SQL Server chưa**

Nhấn tổ hợp phím **Windows + R**, gõ `services.msc` rồi nhấn **Enter**. Trong danh sách dịch vụ, tìm dòng có tên **SQL Server (MSSQLSERVER)**.

- Nếu đã có dòng này, dùng lại bản đã cài. Nếu cột **Status** chưa hiện **Running**, nhấp chuột phải vào dòng đó và chọn **Start**. Chuyển đến mục 4.3.
- Nếu đã có **SQL Server (...)** với tên khác trong ngoặc, đừng cài thêm. Xem dòng đầu ở [mục 5](#5-các-lỗi-thường-gặp) để dùng lại máy chủ hiện có.
- Nếu máy chưa có dịch vụ **SQL Server (...)**, đóng cửa sổ và làm theo các bước bên dưới. **SQL Server Browser** và **SQL Server Agent** là các dịch vụ khác.

![Hình 01. Cửa sổ Run mở services.msc và dịch vụ SQL Server (MSSQLSERVER) đang Running.](docs/huong-dan-sql/01-kiem-tra-sql.png)

**Cài mới bằng chế độ Basic**

1. Mở file `SQL2025-SSEI-StdDev.exe`. Nếu Windows hỏi có cho phép cài đặt hay không, bấm **Yes**.
2. Tại màn hình **Select an installation type**, chọn **Basic**.

   ![Hình 02. Trong ba lựa chọn Basic, Custom và Download Media, chọn Basic ở bên trái.](docs/huong-dan-sql/02-chon-basic.png)

3. Bấm **Accept**, giữ nguyên thư mục cài đặt rồi bấm **Install**.

   ![Hình 03. Lần lượt bấm Accept và Install, giữ nguyên thư mục mặc định.](docs/huong-dan-sql/03-accept-install.png)

4. Chờ đến khi thấy **Installation has completed successfully**. Kiểm tra **Instance name** là `MSSQLSERVER` rồi bấm **Close**. Đến đây bạn đã cài xong SQL Server. SSMS ở bước sau là công cụ quản lý, không tạo thêm instance.

![Hình 04. Cài đặt thành công với tên MSSQLSERVER. Bấm Close.](docs/huong-dan-sql/04-cai-thanh-cong.png)

Ở bước này bạn chưa cần đặt mật khẩu `sa`. Bước tiếp theo dùng tài khoản Windows để mở SQL Server vừa cài.

## 4.3. Mở SQL Server bằng SSMS

1. Mở `vs_SSMS.exe`. Bấm **Continue** nếu được hỏi, giữ nguyên lựa chọn mặc định trong **Visual Studio Installer** rồi bấm **Install**.

   ![Hình 05. Chọn Continue nếu được hỏi, rồi Install trong Visual Studio Installer để cài SSMS.](docs/huong-dan-sql/05-cai-ssms.png)

2. Cài xong, mở **Start**, gõ `SSMS` và chọn **SQL Server Management Studio**.
3. Nếu chưa thấy cửa sổ kết nối, mở **View → Object Explorer** rồi bấm **Connect → Database Engine**.

   ![Hình 06. Trong Object Explorer, bấm Connect rồi chọn Database Engine.](docs/huong-dan-sql/06-mo-ket-noi.png)

   *Hình 06. Mở kết nối trong Object Explorer. Ảnh từ [Microsoft Learn](https://learn.microsoft.com/en-us/ssms/quickstarts/ssms-connect-query-sql-server#connect-to-a-sql-server-instance).*

4. Điền thông tin theo bảng dưới đây và bấm **Connect**.

| Ô trên màn hình | Giá trị cần chọn hoặc nhập |
| :--- | :--- |
| Server name | `localhost` |
| Authentication | `Windows Authentication` |
| User name và Password | Để Windows tự điền. |
| Trust server certificate | Đánh dấu khi kết nối với SQL Server vừa cài trên máy cá nhân này. |

![Hình 07. Nhập localhost, chọn Windows Authentication, đánh dấu Trust Server Certificate rồi bấm Connect.](docs/huong-dan-sql/07-windows-authentication.png)

Khi kết nối thành công, cột **Object Explorer** bên trái sẽ có dòng bắt đầu bằng `localhost`. Bấm dấu **+** hoặc mũi tên cạnh dòng đó để thấy các thư mục **Databases** và **Security**.

## 4.4. Bật đăng nhập SQL và đặt mật khẩu cho sa

**Bước 1. Cho phép đăng nhập bằng tên tài khoản và mật khẩu**

1. Trong **Object Explorer**, nhấp chuột phải vào dòng `localhost` ở trên cùng, chọn **Properties**.

   ![Hình 08. Nhấp chuột phải vào máy chủ localhost rồi chọn Properties ở cuối menu.](docs/huong-dan-sql/08-server-properties.png)

2. Chọn **Security** ở cột trái. Trong phần **Server authentication**, chọn **SQL Server and Windows Authentication mode**.
3. Bấm **OK**. Khi SSMS nhắc khởi động lại SQL Server, bấm **OK** để đóng thông báo. Hãy đặt mật khẩu cho `sa` ở bước 2 trước khi khởi động lại dịch vụ.

![Hình 09. Trong Server Properties, vào Security, chọn SQL Server and Windows Authentication mode và bấm OK.](docs/huong-dan-sql/09-che-do-dang-nhap.png)

**Bước 2. Đặt mật khẩu và bật tài khoản `sa`**

1. Mở **Security → Logins** ngay dưới `localhost`. Nhấp chuột phải vào `sa` và chọn **Properties**.

   ![Hình 10. Mở Security và Logins của máy chủ. Nhấp chuột phải vào sa, chọn Properties.](docs/huong-dan-sql/10-tim-sa.png)

2. Tại **General**, nhập mật khẩu mới vào **Password** và nhập lại vào **Confirm password**. Nên dùng ít nhất 12 ký tự gồm chữ hoa, chữ thường, số và ký tự đặc biệt.

   ![Hình 11. Hai ô Password và Confirm password trong General phải chứa cùng mật khẩu mới của sa.](docs/huong-dan-sql/11-mat-khau-sa.png)

3. Chọn **Status** ở cột trái. Tại dòng **Login**, chọn **Enabled** rồi bấm **OK**.

![Hình 12. Vào Status của sa và chọn Enabled trong nhóm Login trước khi bấm OK.](docs/huong-dan-sql/12-bat-sa.png)

**Bước 3. Khởi động lại SQL Server một lần**

Sau khi bật `sa` và lưu mật khẩu, hãy khởi động lại dịch vụ để [chế độ đăng nhập mới có hiệu lực](https://learn.microsoft.com/en-us/sql/database-engine/configure-windows/change-server-authentication-mode).

1. Lưu công việc đang làm và đóng phần mềm nhà sách nếu đang mở. Giữ SSMS mở. Khi dịch vụ khởi động lại, các kết nối SQL đang dùng sẽ tạm thời bị ngắt.
2. Trong **Object Explorer**, nhấp chuột phải vào dòng **localhost** ở trên cùng, chọn **Restart** rồi bấm **Yes** để xác nhận. Nếu Windows hỏi quyền, bấm **Yes**.

   ![Hình 13. Nhấp phải localhost, chọn Restart và xác nhận Yes để khởi động lại dịch vụ MSSQLSERVER một lần.](docs/huong-dan-sql/13-restart.png)

3. Chờ dịch vụ chạy lại. Để kiểm tra, nhấn **Windows + R**, nhập `services.msc` rồi nhấn **Enter**. Khi dòng **SQL Server (MSSQLSERVER)** hiện **Running**, quay lại SSMS. Bạn không cần khởi động lại máy tính.

**Bước 4. Đăng nhập thử bằng `sa`**

Trong **Object Explorer**, nếu phiên Windows vẫn đang kết nối, nhấp chuột phải vào `localhost` và chọn **Disconnect**. Sau đó chọn **Connect → Database Engine** như hình 06 và điền thông tin theo bảng sau.

| Ô trên màn hình | Giá trị |
| :--- | :--- |
| Server name | `localhost` |
| Authentication | `SQL Server Authentication` |
| Login hoặc User name | `sa` |
| Password | Mật khẩu vừa đặt ở bước 2. |

![Hình 14. Chọn SQL Server Authentication. Nhập sa, mật khẩu và bấm Connect.](docs/huong-dan-sql/14-dang-nhap-sa.png)

Giữ lựa chọn **Trust server certificate** như mục 4.3 rồi bấm **Connect**. Khi thấy lại **Databases** và **Security**, giữ cửa sổ này để tạo dữ liệu. Tài khoản `sa` có toàn quyền trên SQL Server, chỉ dùng trong SSMS để thiết lập hệ thống.

## 4.5. Tạo cơ sở dữ liệu, các bảng và tài khoản admin

File [`database/scripts.sql`](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/blob/main/database/scripts.sql) đã có đủ lệnh để tạo **CSDLQLNHASACH**, **20 bảng**, **4 nhóm quyền** và tài khoản **`admin`**. Bạn chỉ cần chạy file một lần.

> **Kiểm tra trước khi chạy**
> - Mở **Databases**. Nếu đã thấy `CSDLQLNHASACH`, bỏ qua bước tạo mới và kiểm tra theo bước 3. Không xóa dữ liệu cũ.
> - Mở **Security → Logins**. Nếu đã có `admin` từ phần mềm khác, dừng trước khi chạy script. Script giữ nguyên mật khẩu cũ và cấp thêm quyền quản lý tài khoản SQL cho `admin`.

**Bước 1. Mở file và đặt mật khẩu để đăng nhập phần mềm**

1. Trong SSMS đang kết nối bằng `sa`, nhấn **Ctrl + O**.
2. Mở thư mục dự án đã giải nén ở mục 4.1, mở tiếp thư mục `database`, chọn `scripts.sql` rồi bấm **Open**. Nếu SSMS hỏi lại thông tin kết nối, dùng `localhost` và `sa` như mục 4.4.

   ![Hình 15. Trong cửa sổ Open File, chọn scripts.sql trong thư mục database của dự án rồi bấm Open.](docs/huong-dan-sql/15-mo-scripts.png)

3. Nhấn **Ctrl + F**, tìm `ADMIN_PASSWORD` rồi nhấn **Esc** để đóng ô tìm kiếm. Bạn sẽ thấy dòng sau ở gần đầu file.

```sql
    WITH PASSWORD = N'ADMIN_PASSWORD',
```

4. Trong file đang mở, chỉ thay phần chữ `ADMIN_PASSWORD` bằng mật khẩu mới cho `admin`. Giữ nguyên chữ `N`, hai dấu nháy đơn và dấu phẩy cuối dòng. Chọn mật khẩu mạnh, khác mật khẩu `sa`. Để dễ nhập vào câu lệnh SQL, tránh dùng dấu nháy đơn trong mật khẩu.
5. Ghi nhớ mật khẩu `admin` để dùng ở mục 4.8. Không bấm **Ctrl + S**.

![Hình 16. Ở dòng WITH PASSWORD của CREATE LOGIN admin, chỉ thay chữ ADMIN_PASSWORD bên trong hai dấu nháy.](docs/huong-dan-sql/16-doi-mat-khau-admin.png)

**Bước 2. Tạo toàn bộ bảng**

1. Bấm vào vùng chứa mã SQL. Nhấn **Ctrl + A** để chọn toàn bộ nội dung, sau đó bấm **Execute** hoặc nhấn **F5**.

   ![Hình 17. Nhấn Ctrl + A để chọn cả file scripts.sql rồi nhấn F5 hoặc bấm Execute đúng một lần.](docs/huong-dan-sql/17-chay-toan-bo.png)

2. Đợi chạy xong và xem tab **Messages** phía dưới. Nếu thấy dòng lỗi màu đỏ, ghi lại lỗi đầu tiên và xem [mục 5](#5-các-lỗi-thường-gặp). Không bấm **F5** lần nữa vì một số bảng có thể đã được tạo.
3. Đóng tab `scripts.sql`. Nếu SSMS hỏi có lưu thay đổi không, chọn **Don't Save** để tránh lưu mật khẩu thật vào mã nguồn.

![Hình 18. Kiểm tra lỗi trong Messages và chọn Don’t Save khi đóng scripts.sql để không lưu mật khẩu.](docs/huong-dan-sql/18-messages.png)

**Bước 3. Kiểm tra kết quả**

Trong **Object Explorer**, nhấp chuột phải vào **Databases**, chọn **Refresh**. Mở **Databases → CSDLQLNHASACH → Tables**. Bạn sẽ thấy các bảng như `dbo.NHAN_VIEN`, `dbo.SAN_PHAM` và `dbo.PHIEU_NHAP`.

![Hình 19. Chọn Refresh trên Databases rồi mở CSDLQLNHASACH và Tables để xem các bảng đã tạo.](docs/huong-dan-sql/19-kiem-tra-bang.png)

<details>
<summary>Kiểm tra đủ 20 bảng, 23 khóa ngoại, 4 nhóm quyền và hồ sơ admin</summary>

Bấm **New Query**, sao chép đoạn sau vào cửa sổ trống rồi nhấn **F5**. Đoạn này chỉ đọc dữ liệu, có thể chạy lại để kiểm tra.

```sql
USE [CSDLQLNHASACH];
GO

SELECT (SELECT COUNT(*) FROM sys.tables
        WHERE schema_id = SCHEMA_ID(N'dbo') AND name <> N'sysdiagrams') AS SoBang,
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

![Hình 20. Kết quả mẫu của truy vấn kiểm tra gồm 20 bảng, 23 khóa ngoại, 4 nhóm quyền và hồ sơ admin.](docs/huong-dan-sql/20-ket-qua-kiem-tra.png)

| Nhóm dữ liệu | Các bảng |
| :--- | :--- |
| Nhân viên và ca làm việc | `NHAN_VIEN`, `CA_LAM_VIEC`, `LAMCA` |
| Sản phẩm | `SAN_PHAM`, `SACH`, `SAN_PHAM_KHAC` |
| Danh mục | `TAC_GIA`, `THE_LOAI`, `NHA_XUAT_BAN`, `THUONG_HIEU`, `THUOC_TG`, `THUOC_TL` |
| Nhà cung cấp và nhập hàng | `NHA_CUNG_CAP`, `PHIEU_NHAP`, `CHI_TIET_PHIEU_NHAP` |
| Bán hàng và khuyến mãi | `CHUONG_TRINH_KM`, `HOA_DON`, `CHI_TIET_HOA_DON` |
| Đổi trả | `PHIEU_DOI_TRA`, `CHI_TIET_DOI_TRA` |

</details>

Sau khi tạo `admin`, bạn có thể đóng SSMS. Nếu đã khởi động lại SQL Server ở [mục 4.4, bước 3](#44-bật-đăng-nhập-sql-và-đặt-mật-khẩu-cho-sa), bạn không cần làm lại bước đó.

## 4.6. Cài trình điều khiển ODBC, Python và thư viện

**Bước 1. Cài ODBC Driver 18**

Mở `msodbcsql.msi` đã tải ở mục 4.1, bấm **Next**, chọn đồng ý với điều khoản, giữ nguyên các tùy chọn rồi bấm **Next → Install → Finish**.

**Bước 2. Cài Python và thư viện của dự án**

1. Mở file `python-manager-26.5.msix` và bấm **Install** để cài Python install manager.
2. Quay lại thư mục chứa `main.py` và `requirements.txt`. Bấm vào **thanh địa chỉ** ở phía trên cửa sổ thư mục, gõ `powershell` rồi nhấn **Enter**.
3. Trong cửa sổ PowerShell vừa mở, sao chép **từng dòng** dưới đây và nhấn **Enter**. Chờ mỗi lệnh chạy xong rồi mới nhập dòng tiếp theo.

```powershell
py install 3.12
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Dòng đầu cài Python 3.12. Dòng thứ hai tạo thư mục `.venv` để chứa thư viện riêng của dự án. Dòng cuối cài `PySide6` để hiển thị giao diện và `pyodbc` để kết nối SQL Server. Quá trình tải có thể mất vài phút.

**Bước 3. Kiểm tra máy đã nhận driver**

Trong cùng cửa sổ PowerShell, chạy lệnh sau.

```powershell
.\.venv\Scripts\python.exe -c "import PySide6, pyodbc; print(pyodbc.drivers())"
```

Nếu danh sách có `ODBC Driver 18 for SQL Server`, bạn đã cài đủ thư viện và driver. Giữ cửa sổ PowerShell để chạy chương trình.

## 4.7. Kiểm tra file kết nối

**Nếu đã làm đúng các bước trên, bạn có thể giữ nguyên [`database/connection.py`](https://github.com/hungissmeee/HE-THONG-QUAN-LY-NHA-SACH/blob/main/database/connection.py).** Dự án đã đặt sẵn tên máy chủ `localhost` và tên cơ sở dữ liệu `CSDLQLNHASACH`.

Để kiểm tra, dán lệnh này vào PowerShell rồi nhấn **Enter**.

```powershell
.\.venv\Scripts\python.exe -c "from database.connection import Database; db = Database(); print(db.server, db.database, db.driver)"
```

Nếu thấy dòng dưới đây, chuyển sang mục 4.8.

```text
localhost CSDLQLNHASACH ODBC Driver 18 for SQL Server
```

<details>
<summary>Nếu kết quả khác, bấm vào đây để xem cách sửa cấu hình</summary>

1. Trong thư mục dự án, mở `database`, nhấp chuột phải vào `connection.py` rồi chọn **Open with → Notepad**.
2. Nhấn **Ctrl + F** để tìm `DB_NAME`. Kiểm tra dòng này ở đầu file.

```python
DB_NAME = "CSDLQLNHASACH"
```

3. Tìm `self.server` trong hàm `__init__`. Đối chiếu từng dòng với đoạn dưới đây. Nếu có khác biệt, chỉ sửa giá trị tương ứng, giữ nguyên khoảng trắng đầu dòng rồi nhấn **Ctrl + S**.

```python
        self.server = os.getenv("BOOKHUB_SQL_SERVER", r"localhost")
        self.database = os.getenv("BOOKHUB_SQL_DATABASE", DB_NAME)
        self.driver = os.getenv(
            "BOOKHUB_SQL_DRIVER", "ODBC Driver 18 for SQL Server"
        )
        self.encrypt = os.getenv("BOOKHUB_SQL_ENCRYPT", "yes")
        self.trust_server_certificate = os.getenv(
            "BOOKHUB_TRUST_SERVER_CERTIFICATE", "yes"
        )
```

4. Nếu file đã đúng nhưng chương trình vẫn đọc giá trị cũ, Windows có thể đang lưu biến môi trường được ưu tiên hơn file. Dán các lệnh sau vào PowerShell để đặt lại cấu hình cho **cửa sổ hiện tại**.

```powershell
$env:BOOKHUB_SQL_SERVER = 'localhost'
$env:BOOKHUB_SQL_DATABASE = 'CSDLQLNHASACH'
$env:BOOKHUB_SQL_DRIVER = 'ODBC Driver 18 for SQL Server'
$env:BOOKHUB_SQL_ENCRYPT = 'yes'
$env:BOOKHUB_TRUST_SERVER_CERTIFICATE = 'yes'
```

5. Chạy lại lệnh kiểm tra ở đầu mục 4.7 và mở phần mềm trong cùng cửa sổ. Nếu muốn sửa lâu dài, vào **Start → Edit environment variables for your account → User variables**, chọn biến sai, bấm **Edit**, sửa giá trị rồi mở lại PowerShell.

Các giá trị trên dùng cho máy cá nhân chạy SQL Server tại `localhost`. Chương trình đọc biến môi trường qua `os.getenv()` và không tự đọc file `.env`. Bạn sẽ nhập tài khoản và mật khẩu trên màn hình đăng nhập, không ghi chúng vào `connection.py`.

</details>

## 4.8. Mở phần mềm và đăng nhập

Chạy lệnh sau trong PowerShell.

```powershell
.\.venv\Scripts\python.exe main.py
```

1. Tại màn hình **ĐĂNG NHẬP HỆ THỐNG**, nhập **Tài khoản** là `admin` và **Mật khẩu** đã đặt thay cho `ADMIN_PASSWORD` ở mục 4.5. Chỉ nhập mật khẩu, bỏ chữ `N` và hai dấu nháy của câu lệnh SQL.
2. Bấm **Đăng nhập**. Khi thấy trang **Tổng quan** và tên **Quản trị viên** ở góc dưới bên trái, bạn đã đăng nhập thành công.
3. Chọn **QUẢN LÝ KHO → Sản phẩm**. Nếu thấy **Tổng số sản phẩm: 0** thì quá trình cài mới đã hoàn tất. File SQL chưa thêm sản phẩm mẫu.

**Tạo tài khoản nhân viên đầu tiên (nếu cần)**

Đăng nhập bằng `admin`, chọn **QUẢN LÝ NHÂN SỰ → Nhân viên → + Thêm nhân viên**. Điền họ tên, chọn vai trò, nhập và xác nhận mật khẩu rồi bấm **Tạo tài khoản**. Ghi lại mã được cấp, ví dụ `NV001`. Nhân viên dùng mã này và mật khẩu vừa đặt để đăng nhập.

> **Sau khi tạo hoặc chỉnh sửa tài khoản**, chọn **Đăng xuất** rồi đăng nhập lại bằng tài khoản cần kiểm tra để phần mềm tải đúng quyền mới. Nếu chỉ thêm nhân viên, đổi mật khẩu hoặc đổi vai trò, bạn không cần khởi động lại SQL Server.

**Những lần mở phần mềm sau**

Mở thư mục chứa `main.py`, gõ `powershell` vào thanh địa chỉ và nhấn **Enter**. Chỉ cần chạy `.\.venv\Scripts\python.exe main.py`. Không cần mở SSMS hay chạy lại file SQL.

---

# 5. Các lỗi thường gặp

| Hiện tượng | Cách xử lý |
| :--- | :--- |
| Máy đã có một dịch vụ SQL Server với tên khác `MSSQLSERVER` | Dùng lại dịch vụ đó. Trong SSMS, nhập `localhost\` rồi thêm tên nằm trong ngoặc. Sau khi kết nối thành công, dùng cùng tên máy chủ ở dòng `self.server` trong mục 4.7. Không chạy bộ cài SQL Server lần nữa. |
| Không kết nối được `localhost` | Nhấn **Windows + R**, nhập `services.msc` và tìm **SQL Server (MSSQLSERVER)**. Nếu dịch vụ đang dừng, nhấp chuột phải và chọn **Start**. |
| Không bấm được **Restart** trong SSMS | Nhấn **Windows + R**, nhập `services.msc` rồi nhấn **Enter**. Nhấp chuột phải vào **SQL Server (MSSQLSERVER)** và chọn **Restart**. Khi thấy **Running**, chuyển thẳng đến mục 4.4, bước 4. |
| SSMS báo lỗi chứng chỉ | Khi kết nối với `localhost` trên máy cá nhân, đánh dấu **Trust server certificate** rồi bấm **Connect**. |
| `sa` đăng nhập thất bại | Vào lại bằng **Windows Authentication**. Kiểm tra **SQL Server and Windows Authentication mode** và **Login → Enabled** của `sa`. Nếu vừa đổi chế độ đăng nhập mà chưa khởi động lại dịch vụ, làm [mục 4.4, bước 3](#44-bật-đăng-nhập-sql-và-đặt-mật-khẩu-cho-sa) một lần rồi thử lại. |
| SQL báo lỗi mật khẩu | Kiểm tra mật khẩu có chữ hoa, chữ thường, số và ký tự đặc biệt. Nếu lỗi xuất hiện khi chạy `scripts.sql`, kiểm tra phần đã tạo trước khi sửa, tránh chạy lại cả file. |
| SQL báo `already exists` | Kiểm tra **Databases → CSDLQLNHASACH → Tables** theo mục 4.5. Không xóa database hoặc tạo thêm instance. |
| Lỗi tại dòng `GRANT CREATE LOGIN TO admin` | Kết nối lại bằng `sa` và kiểm tra phiên bản ở **Properties → General** của máy chủ. Lệnh cấp quyền này yêu cầu [SQL Server 2022 trở lên](https://learn.microsoft.com/en-us/sql/t-sql/statements/grant-server-permissions-transact-sql). |
| PowerShell báo không tìm thấy `py` | Cài xong Python install manager, đóng PowerShell và mở lại từ thư mục dự án. Nếu máy đã có Python 3.12, kiểm tra bằng `py -3.12 --version` rồi tiếp tục từ dòng tạo `.venv`. |
| Không tìm thấy `main.py` hoặc `requirements.txt` | Gõ `dir` để xem danh sách file. Nếu chưa thấy cả hai file, mở đúng thư mục đã giải nén rồi làm lại mục 4.6. |
| Không tìm thấy driver ODBC | Kiểm tra mục 4.6. Máy cần cả bộ cài `msodbcsql.msi` và thư viện Python `pyodbc`. |
| `admin` không đăng nhập được | Thử đăng nhập bằng `admin` trong SSMS với **SQL Server Authentication** và mật khẩu ở mục 4.5. Nếu SSMS thành công, kiểm tra mục 4.7. Nếu `admin` đã tồn tại trước khi chạy script, mật khẩu cũ vẫn được giữ nguyên. |
| Không thấy mục **Nhân viên** | Chọn **Đăng xuất** rồi vào lại bằng `admin`. Phần mềm chỉ hiện chức năng này cho tài khoản có tên `admin`. |
