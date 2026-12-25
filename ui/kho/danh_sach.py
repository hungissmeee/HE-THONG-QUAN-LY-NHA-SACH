"""Giao diện ba báo cáo: tồn hiện tại, nhập-xuất-tồn và thẻ kho."""

from datetime import date

from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QComboBox, QSpinBox, QDateEdit, QTabWidget, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox, QAbstractItemView,
)

from core.kho import KhoRepository, KhoService
from ui.calendar_utils import configure_date_edit_calendar


REPORT_VIEW_ROLES = frozenset({"quản lý", "kế toán"})


def can_view_inventory_reports(username, employee_role):
    return (
        str(username or "").strip().casefold() == "admin"
        or str(employee_role or "").strip().casefold() in REPORT_VIEW_ROLES
    )


class InventoryReportWindow(QWidget):
    """Trang báo cáo kho, chỉ dành cho Admin/Quản lý/Kế toán."""

    def __init__(self, db):
        super().__init__()
        self.db = db
        self.service = KhoService(KhoRepository(db))
        self.username = str(getattr(db, "username", "") or "").strip()
        self.employee_role = self._load_role()
        self.can_view = can_view_inventory_reports(self.username, self.employee_role)
        self._build_ui()
        if self.can_view:
            self.load_inventory()
        else:
            self.tabs.setEnabled(False)
            QMessageBox.warning(
                self, "Không có quyền", "Chỉ Admin, Quản lý và Kế toán được xem báo cáo kho."
            )

    def _load_role(self):
        if self.username.casefold() == "admin":
            return "Quản trị hệ thống"
        try:
            from core.nhan_vien.repository import NhanVienRepository
            employee = NhanVienRepository(self.db).get_employee(self.username)
            return str(employee[2] or "") if employee else ""
        except Exception:
            return ""

    @staticmethod
    def _date_edit(default_date):
        widget = QDateEdit()
        configure_date_edit_calendar(widget)
        widget.setCalendarPopup(True)
        widget.setDisplayFormat("dd/MM/yyyy")
        widget.setDate(default_date)
        return widget

    def _build_ui(self):
        root = QVBoxLayout(self)
        title = QLabel("BÁO CÁO TỒN KHO VÀ BIẾN ĐỘNG KHO")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        root.addWidget(title)
        self.tabs = QTabWidget()
        root.addWidget(self.tabs)

        current_tab = QWidget()
        current_layout = QVBoxLayout(current_tab)
        filters = QHBoxLayout()
        self.keyword_input = QLineEdit()
        self.keyword_input.setPlaceholderText("Tìm mã, tên hoặc mã vạch sản phẩm...")
        self.threshold_input = QSpinBox()
        self.threshold_input.setRange(0, 2_000_000_000)
        self.threshold_input.setSpecialValueText("Không giới hạn")
        self.status_filter = QComboBox()
        self.status_filter.addItems(["Tất cả", "Còn hàng", "Hết hàng", "Dưới ngưỡng"])
        search = QPushButton("Lọc tồn kho")
        search.clicked.connect(self.load_inventory)
        filters.addWidget(self.keyword_input, 3)
        filters.addWidget(QLabel("Ngưỡng tồn ≤"))
        filters.addWidget(self.threshold_input)
        filters.addWidget(self.status_filter)
        filters.addWidget(search)
        current_layout.addLayout(filters)
        self.inventory_table = self._table([
            "Mã SP", "Tên sản phẩm", "ĐVT", "Số lượng tồn",
            "Giá nhập hiện tại", "Giá trị tồn ước tính", "Trạng thái"
        ])
        current_layout.addWidget(self.inventory_table)
        self.tabs.addTab(current_tab, "Tồn kho hiện tại")

        period_tab = QWidget()
        period_layout = QVBoxLayout(period_tab)
        period_filters = QHBoxLayout()
        today = QDate.currentDate()
        self.period_from = self._date_edit(QDate(today.year(), today.month(), 1))
        self.period_to = self._date_edit(today)
        run_period = QPushButton("Xem nhập – xuất – tồn")
        run_period.clicked.connect(self.load_movement_report)
        period_filters.addWidget(QLabel("Từ ngày"))
        period_filters.addWidget(self.period_from)
        period_filters.addWidget(QLabel("Đến ngày"))
        period_filters.addWidget(self.period_to)
        period_filters.addWidget(run_period)
        period_layout.addLayout(period_filters)
        self.movement_table = self._table([
            "Mã SP", "Tên sản phẩm", "Số dư đầu kỳ", "Nhập",
            "Xuất", "Số dư cuối kỳ"
        ])
        period_layout.addWidget(self.movement_table)
        self.tabs.addTab(period_tab, "Nhập – xuất – tồn")

        card_tab = QWidget()
        card_layout = QVBoxLayout(card_tab)
        card_filters = QHBoxLayout()
        self.product_code_input = QLineEdit()
        self.product_code_input.setPlaceholderText("Nhập mã sản phẩm...")
        self.card_from = self._date_edit(QDate(today.year(), today.month(), 1))
        self.card_to = self._date_edit(today)
        run_card = QPushButton("Xem thẻ kho")
        run_card.clicked.connect(self.load_stock_card)
        card_filters.addWidget(self.product_code_input)
        card_filters.addWidget(QLabel("Từ"))
        card_filters.addWidget(self.card_from)
        card_filters.addWidget(QLabel("Đến"))
        card_filters.addWidget(self.card_to)
        card_filters.addWidget(run_card)
        card_layout.addLayout(card_filters)
        self.card_table = self._table([
            "Ngày", "Loại chứng từ", "Mã chứng từ", "Nhập", "Xuất", "Tồn sau giao dịch"
        ])
        card_layout.addWidget(self.card_table)
        self.tabs.addTab(card_tab, "Thẻ kho chi tiết")

    @staticmethod
    def _table(headers):
        table = QTableWidget(0, len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setAlternatingRowColors(True)
        table.verticalHeader().setVisible(False)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        return table

    @staticmethod
    def _put_rows(table, rows, columns):
        table.setSortingEnabled(False)
        table.setRowCount(len(rows))
        for row_index, row in enumerate(rows):
            for col_index, key in enumerate(columns):
                value = row.get(key, "")
                if hasattr(value, "strftime"):
                    value = value.strftime("%d/%m/%Y")
                elif value is None:
                    value = ""
                elif isinstance(value, (int, float)):
                    value = f"{value:,}".replace(",", ".")
                elif key in {"current_purchase_price", "stock_value_estimate"}:
                    value = f"{value:,.2f}".replace(",", ".")
                item = QTableWidgetItem(str(value))
                if col_index == 0:
                    item.setData(Qt.ItemDataRole.UserRole, str(row.get("product_code", "")))
                table.setItem(row_index, col_index, item)
        table.setSortingEnabled(True)

    def _period(self, start_widget, end_widget):
        return start_widget.date().toPython(), end_widget.date().toPython()

    def _show_error(self, error):
        QMessageBox.warning(self, "Không thể tải báo cáo", str(error))

    def load_inventory(self):
        try:
            threshold = self.threshold_input.value() if self.threshold_input.value() > 0 else None
            status = self.status_filter.currentText()
            rows = self.service.list_current_inventory(
                self.keyword_input.text(), threshold, status
            )
            self._put_rows(self.inventory_table, rows, [
                "product_code", "product_name", "unit", "stock_quantity",
                "current_purchase_price", "stock_value_estimate", "status"
            ])
        except Exception as error:
            self._show_error(error)

    def load_movement_report(self):
        try:
            start, end = self._period(self.period_from, self.period_to)
            rows = self.service.inventory_movement_report(start, end)
            self._put_rows(self.movement_table, rows, [
                "product_code", "product_name", "opening_quantity", "import_quantity",
                "export_quantity", "closing_quantity"
            ])
        except Exception as error:
            self._show_error(error)

    def load_stock_card(self):
        try:
            start, end = self._period(self.card_from, self.card_to)
            rows = self.service.stock_card(self.product_code_input.text(), start, end)
            self._put_rows(self.card_table, rows, [
                "movement_date", "document_type", "document_code", "in_quantity",
                "out_quantity", "balance"
            ])
        except Exception as error:
            self._show_error(error)
