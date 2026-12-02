"""Trang quản lý hồ sơ và tài khoản nhân viên."""


import re

from PySide6.QtWidgets import (
    QWidget, QDialog, QLabel, QPushButton, QLineEdit,
    QVBoxLayout, QHBoxLayout, QFormLayout, QGroupBox,
    QTableWidget, QHeaderView,
    QStackedWidget, QMessageBox, QAbstractItemView, QComboBox
)

from PySide6.QtCore import Qt
from core.nhan_vien.repository import NhanVienRepository
from core.nhan_vien.service import NhanVienService
from ui.table_sort import (
    SortableTableWidgetItem as QTableWidgetItem,
    prepare_sortable_table,
    pause_table_sorting,
    resume_table_sorting,
    populate_table_in_batches,
)

class EmployeeWindow(QWidget):

    """Trang tìm kiếm, xem và quản lý hồ sơ nhân viên; chỉ admin được tạo tài khoản."""
    def __init__(self, db):
        """Khởi tạo trang nhân viên và chỉ bật chức năng tạo nhân viên cho admin."""
        super().__init__()

        self.db = db
        self.service = NhanVienService(NhanVienRepository(db))

        self.is_admin = (
            str(getattr(self.db, "username", "") or "").strip().lower() == "admin"
        )

        # Stack chứa các giao diện con
        self.stack = QStackedWidget()

        self.list_page = self.create_list_page()

        self.stack.addWidget(self.list_page)


        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.stack)

        self.load_employees()

    # ======================================
    # GIAO DIỆN DANH SÁCH NHÂN VIÊN
    # ======================================

    def create_list_page(self):
        """Tạo bảng danh sách nhân viên, tìm kiếm và mở quản lý quyền."""

        page = QWidget()
        layout = QVBoxLayout(page)

        # Tiêu đề
        top_layout = QHBoxLayout()

        title = QLabel("DANH SÁCH NHÂN VIÊN")
        title.setStyleSheet("""
            font-size: 20px;
            font-weight: bold;
        """)

        top_layout.addWidget(title)
        top_layout.addStretch()

        # Nút làm mới
        refresh_button = QPushButton("Làm mới")
        refresh_button.clicked.connect(self.load_employees)

        top_layout.addWidget(refresh_button)

        layout.addLayout(top_layout)

        # Tìm kiếm
        search_layout = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Tìm theo mã nhân viên hoặc họ tên..."
        )

        search_button = QPushButton("Tìm kiếm")
        search_button.clicked.connect(self.load_employees)

        self.search_input.returnPressed.connect(
            self.load_employees
        )

        search_layout.addWidget(self.search_input)
        search_layout.addWidget(search_button)

        layout.addLayout(search_layout)

        # Bảng nhân viên
        self.table = QTableWidget()

        self.table.setColumnCount(4)

        self.table.setHorizontalHeaderLabels([
            "Mã nhân viên",
            "Họ tên",
            "Vai trò",
            "Số điện thoại"
        ])
        prepare_sortable_table(self.table)

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )


        self.table.setAlternatingRowColors(True)

        header = self.table.horizontalHeader()

        header.setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )

        header.setSectionResizeMode(
            1, QHeaderView.ResizeMode.Stretch
        )

        layout.addWidget(self.table)

        # Tổng số nhân viên
        self.total_label = QLabel("Tổng số nhân viên: 0")
        layout.addWidget(self.total_label)

        return page

    # ======================================
    # TẢI DANH SÁCH NHÂN VIÊN
    # ======================================

    def load_employees(self):
        """Tải danh sách nhân viên qua Service."""
        try:
            employees = self.service.list_employees(self.search_input.text())
            self.total_label.setText(f"Tổng số nhân viên: {len(employees)}")
            self.table.setRowCount(0)

            def append_row(row_index, employee):
                self.table.insertRow(row_index)
                for col_index, value in enumerate(employee):
                    item = QTableWidgetItem("" if value is None else str(value))
                    self.table.setItem(row_index, col_index, item)

            def on_finished():
                pass

            populate_table_in_batches(
                self.table, employees, append_row, batch_size=50,
                on_finished=on_finished,
            )
        except Exception as error:
            QMessageBox.critical(
                self, "Lỗi", f"Không thể tải danh sách nhân viên!\\n{error}"
            )
