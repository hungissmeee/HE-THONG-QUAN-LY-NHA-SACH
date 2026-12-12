"""ImportWindow: thành phần giao diện nghiệp vụ phiếu nhập."""

from PySide6.QtCore import (
    Qt,
    QDate,
)
from PySide6.QtWidgets import (
    QWidget,
    QDialog,
    QLabel,
    QPushButton,
    QLineEdit,
    QVBoxLayout,
    QHBoxLayout,
    QTableWidget,
    QHeaderView,
    QAbstractItemView,
    QMessageBox,
    QDateEdit,
    QComboBox,
)
from ui.calendar_utils import configure_date_edit_calendar
from ui.table_sort import (
    SortableTableWidgetItem as QTableWidgetItem,
    prepare_sortable_table,
    pause_table_sorting,
    resume_table_sorting,
    populate_table_in_batches,
)
from .dung_chung import money, date_text
from core.phieu_nhap.repository import PhieuNhapRepository
from core.phieu_nhap.service import PhieuNhapService


IMPORT_VIEW_ROLES = frozenset({"quản lý", "nhân viên kho", "kế toán"})


def can_view_imports(username, employee_role):
    """Xác định tài khoản có quyền xem trang phiếu nhập hay không."""
    if (username or "").strip().casefold() == "admin":
        return True
    return (employee_role or "").strip().casefold() in IMPORT_VIEW_ROLES


def can_cancel_imports(username, employee_role):
    """Chỉ Admin/Quản lý được hủy phiếu nhập."""
    return (
        str(username or "").strip().casefold() == "admin"
        or str(employee_role or "").strip().casefold() == "quản lý"
    )


class ImportWindow(QWidget):
    """Trang danh sách phiếu nhập, tìm kiếm, lập mới, xem chi tiết và hủy phiếu theo quyền."""

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.service = PhieuNhapService(PhieuNhapRepository(db))
        self.username = (getattr(db, "username", "") or "").strip()
        self.employee_role = self._get_employee_role()
        self.is_admin = self.username.casefold() == "admin"
        self.is_manager = self.employee_role.casefold() == "quản lý"
        self.is_warehouse = self.employee_role.casefold() == "nhân viên kho"
        self.can_view = can_view_imports(self.username, self.employee_role)
        self.can_create = self.is_admin or self.is_manager or self.is_warehouse
        # Hủy phiếu nhập chỉ dành cho Admin/Quản lý; Nhân viên kho chỉ lập/sửa theo quy định.
        self.can_cancel = can_cancel_imports(self.username, self.employee_role)
        self._build_ui()
        # Trang được khởi tạo cho mọi tài khoản trong MainWindow, kể cả tài khoản
        # không có menu Phiếu nhập. Không được chạy truy vấn JOIN nhà cung cấp
        # khi vai trò hiện tại không có quyền xem trang này.
        if self.can_view:
            self.load_imports()

    def _get_employee_role(self):
        try:
            return self.service.get_employee(self.username, self.username.casefold() == "admin")["vaitro"]
        except Exception:
            return ""

    def _build_ui(self):
        """Tạo bộ lọc, bảng phiếu nhập và các nút thao tác."""
        root = QVBoxLayout(self)
        root.setContentsMargins(4, 4, 4, 4)
        root.setSpacing(10)

        top = QHBoxLayout()
        title = QLabel("QUẢN LÝ PHIẾU NHẬP")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        top.addWidget(title)
        top.addStretch()
        refresh_button = QPushButton("Làm mới")
        refresh_button.clicked.connect(self.load_imports)
        top.addWidget(refresh_button)
        root.addLayout(top)

        filters = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Tìm mã phiếu, số HĐ NCC, nhà cung cấp hoặc nhân viên..."
        )
        self.search_input.returnPressed.connect(self.load_imports)
        today = QDate.currentDate()
        self.from_date = QDateEdit()
        configure_date_edit_calendar(self.from_date)
        self.from_date.setDisplayFormat("dd/MM/yyyy")
        self.from_date.setDate(QDate(today.year(), today.month(), 1))
        self.to_date = QDateEdit()
        configure_date_edit_calendar(self.to_date)
        self.to_date.setDisplayFormat("dd/MM/yyyy")
        self.to_date.setDate(today)

        self._updating_quick_date = False
        self.quick_date_filter = QComboBox()
        self.quick_date_filter.addItem("Tùy chỉnh", "custom")
        self.quick_date_filter.addItem("Hôm nay", "today")
        self.quick_date_filter.addItem("Hôm qua", "yesterday")
        self.quick_date_filter.addItem("7 ngày qua", "last_7_days")
        self.quick_date_filter.addItem("30 ngày qua", "last_30_days")
        self.quick_date_filter.addItem("Tuần này", "this_week")
        self.quick_date_filter.addItem("Tháng này", "this_month")
        self.quick_date_filter.addItem("Tháng trước", "last_month")
        self.quick_date_filter.addItem("Năm nay", "this_year")
        self.quick_date_filter.addItem("Toàn bộ", "all")
        self.quick_date_filter.setCurrentIndex(6)  # Mặc định: tháng này
        self.quick_date_filter.setMinimumWidth(125)
        self.quick_date_filter.currentIndexChanged.connect(
            self.apply_quick_date_filter
        )
        self.from_date.dateChanged.connect(self._on_manual_date_change)
        self.to_date.dateChanged.connect(self._on_manual_date_change)

        search_button = QPushButton("Tìm kiếm")
        search_button.clicked.connect(self.load_imports)
        clear_button = QPushButton("Xóa lọc")
        clear_button.clicked.connect(self.clear_filters)
        filters.addWidget(self.search_input, 2)
        filters.addWidget(QLabel("Lọc nhanh:"))
        filters.addWidget(self.quick_date_filter)
        filters.addWidget(QLabel("Từ ngày:"))
        filters.addWidget(self.from_date)
        filters.addWidget(QLabel("Đến ngày:"))
        filters.addWidget(self.to_date)
        filters.addWidget(search_button)
        filters.addWidget(clear_button)
        root.addLayout(filters)

        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels([
            "Mã phiếu", "Ngày nhập", "Nhà cung cấp", "Nhân viên lập",
            "Loại phiếu", "Số HĐ NCC", "Tổng giá trị", "Trạng thái"
        ])
        prepare_sortable_table(
            self.table,
            default_column=1,
            default_order=Qt.SortOrder.DescendingOrder
        )
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        root.addWidget(self.table, 1)

        self.total_label = QLabel("Tổng số phiếu nhập: 0")
        root.addWidget(self.total_label)


    def _on_manual_date_change(self, _date):
        """Chuyển về tùy chỉnh khi người dùng sửa ngày thủ công."""
        if not self._updating_quick_date:
            self.quick_date_filter.setCurrentIndex(0)

    def apply_quick_date_filter(self, _index=None):
        """Áp dụng nhanh khoảng ngày và tải lại danh sách phiếu nhập."""
        preset = self.quick_date_filter.currentData()
        if preset == "custom":
            return

        today = QDate.currentDate()
        if preset == "today":
            start_date = end_date = today
        elif preset == "yesterday":
            start_date = end_date = today.addDays(-1)
        elif preset == "last_7_days":
            start_date, end_date = today.addDays(-6), today
        elif preset == "last_30_days":
            start_date, end_date = today.addDays(-29), today
        elif preset == "this_week":
            start_date, end_date = today.addDays(1 - today.dayOfWeek()), today
        elif preset == "this_month":
            start_date, end_date = QDate(today.year(), today.month(), 1), today
        elif preset == "last_month":
            end_date = QDate(today.year(), today.month(), 1).addDays(-1)
            start_date = QDate(end_date.year(), end_date.month(), 1)
        elif preset == "this_year":
            start_date, end_date = QDate(today.year(), 1, 1), today
        elif preset == "all":
            start_date, end_date = QDate(1753, 1, 1), today
        else:
            return

        self._updating_quick_date = True
        try:
            self.from_date.setDate(start_date)
            self.to_date.setDate(end_date)
        finally:
            self._updating_quick_date = False
        self.load_imports()

    def clear_filters(self):
        """Xóa từ khóa và hiển thị toàn bộ phiếu nhập."""
        self.search_input.clear()
        all_index = self.quick_date_filter.findData("all")
        if all_index == self.quick_date_filter.currentIndex():
            self.apply_quick_date_filter()
        else:
            self.quick_date_filter.setCurrentIndex(all_index)

    def load_imports(self):
        if not self.can_view:
            return
        if self.from_date.date() > self.to_date.date():
            QMessageBox.warning(self, "Khoảng ngày không hợp lệ", "Ngày bắt đầu không được lớn hơn ngày kết thúc.")
            return
        try:
            rows = self.service.list_imports(
                self.from_date.date().toString("yyyy-MM-dd"),
                self.to_date.date().toString("yyyy-MM-dd"),
                self.search_input.text().strip(),
            )
            self.total_label.setText(f"Tổng số phiếu nhập: {len(rows)}")
            self.table.setRowCount(0)

            def append_row(index, row):
                self.table.insertRow(index)
                status = "Có hiệu lực" if int(row[9] or 0) == 1 else "Đã hủy"
                supplier = f"{row[5] or ''} ({row[4] or ''})"
                employee = f"{row[3] or ''} ({row[2] or ''})"
                values = [row[0], date_text(row[1]), supplier, employee, row[6], row[7], money(row[8]), status]
                for column, value in enumerate(values):
                    item = QTableWidgetItem(str(value or ""))
                    if column == 0:
                        item.setData(Qt.ItemDataRole.UserRole + 1, row[9])
                        item.setData(Qt.ItemDataRole.UserRole + 2, row[1])
                    self.table.setItem(index, column, item)

            def on_finished():
                self.update_action_buttons()

            populate_table_in_batches(
                self.table, rows, append_row, batch_size=50,
                on_finished=on_finished,
            )
        except Exception as error:
            QMessageBox.critical(self, "Lỗi tải phiếu nhập", str(error))

    def update_action_buttons(self):
        """Chỉ Admin/Quản lý được hủy phiếu nhập đang có hiệu lực."""
        self._selected_can_cancel = False
        if not self.can_view or not self.can_cancel:
            return

        row = self.table.currentRow()
        if row < 0:
            return
        code_item = self.table.item(row, 0)
        if code_item is None:
            return
        status = int(code_item.data(Qt.ItemDataRole.UserRole + 1) or 0)
        self._selected_can_cancel = status == 1