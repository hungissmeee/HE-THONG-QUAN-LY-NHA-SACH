"""ProductWindow: thành phần giao diện quản lý sản phẩm."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QLabel,
    QPushButton,
    QLineEdit,
    QVBoxLayout,
    QHBoxLayout,
    QTableWidget,
    QHeaderView,
    QMessageBox,
    QAbstractItemView,
)
from ui.table_sort import (
    SortableTableWidgetItem as QTableWidgetItem,
    prepare_sortable_table,
    pause_table_sorting,
    resume_table_sorting,
    populate_table_in_batches,
)

from .bieu_mau import ProductFormDialog
from ui.formatters import format_product_number
from core.san_pham.repository import SanPhamRepository, ProductHasStockError
from core.san_pham.service import SanPhamService


PRODUCT_TABLE_HEADERS = (
    "Mã sản phẩm", "Tên sản phẩm", "Loại sản phẩm", "Đơn vị tính",
    "Giá nhập", "Giá bán", "Số lượng tồn", "VAT (%)", "Mã vạch",
)


class ProductWindow(QWidget):
    """Trang tra cứu, thêm mới, xem và chỉnh sửa sản phẩm."""

    def __init__(self, db):
        """Khởi tạo trang sản phẩm, tải dữ liệu và áp dụng quyền của nhân viên."""
        super().__init__()
        self.db = db
        self.service = SanPhamService(SanPhamRepository(db))
        self.can_edit_products = False
        self.can_delete_products = False
        self.setObjectName("productPage")
        self.setup_ui()
        # Xác định quyền thao tác trước khi tải dữ liệu trang.
        self.load_products()

    @staticmethod
    def format_number(value):
        """Định dạng số lượng hoặc đơn giá để hiển thị thống nhất."""
        return format_product_number(value)

    def setup_ui(self):
        """Tạo thanh tìm kiếm, bảng sản phẩm và các nút thao tác."""
        root = QVBoxLayout(self)

        top = QHBoxLayout()
        title = QLabel("DANH SÁCH SẢN PHẨM")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")
        top.addWidget(title)
        top.addStretch()

        self.add_button = QPushButton("+ Thêm sản phẩm")
        self.add_button.setProperty("buttonRole", "primary")
        self.add_button.setObjectName("primaryButton")
        self.add_button.clicked.connect(self.open_add_dialog)
        top.addWidget(self.add_button)

        refresh_button = QPushButton("Làm mới")
        refresh_button.clicked.connect(self.load_products)
        top.addWidget(refresh_button)
        root.addLayout(top)

        # Thanh tìm kiếm sản phẩm
        search_layout = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Tìm theo mã, mã vạch, tên, ISBN, tác giả, thể loại, NXB hoặc thương hiệu..."
        )
        self.search_input.returnPressed.connect(self.load_products)

        search_button = QPushButton("Tìm kiếm")
        search_button.clicked.connect(self.load_products)

        clear_search_button = QPushButton("Xóa tìm kiếm")
        clear_search_button.clicked.connect(self.clear_search)

        search_layout.addWidget(self.search_input)
        search_layout.addWidget(search_button)
        search_layout.addWidget(clear_search_button)
        root.addLayout(search_layout)

        self.table = QTableWidget()
        self.table.setColumnCount(len(PRODUCT_TABLE_HEADERS))
        self.table.setHorizontalHeaderLabels(PRODUCT_TABLE_HEADERS)
        prepare_sortable_table(self.table)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        root.addWidget(self.table)

        self.total_label = QLabel("Tổng số sản phẩm: 0")
        root.addWidget(self.total_label)


    def load_products(self):
        try:
            products = self.service.list_products(self.search_input.text().strip())
            self.total_label.setText(f'Tổng số sản phẩm: {len(products)}')
            self.table.setRowCount(0)

            def append_row(row_index, product):
                self.table.insertRow(row_index)
                values = [
                    product['masp'], product['tensp'], product['loai'], product['dvt'],
                    self.format_number(product['gianhap']),
                    self.format_number(product['giaban']),
                    product['slton'], self.format_number(product['vat']), product['barcode']
                ]
                for col_index, value in enumerate(values):
                    item = QTableWidgetItem('' if value is None else str(value))
                    if col_index in (4, 5, 6, 7):
                        item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                    self.table.setItem(row_index, col_index, item)

            def on_finished():
                pass

            populate_table_in_batches(
                self.table, products, append_row, batch_size=50,
                on_finished=on_finished,
            )
        except Exception as error:
            QMessageBox.critical(self, 'Lỗi', f'Không thể tải danh sách sản phẩm!\\n{error}')

    def clear_search(self):
        """Xóa từ khóa và tải lại toàn bộ sản phẩm."""
        self.search_input.clear()
        self.load_products()

    def get_selected_product(self):
        """Lấy mã và dữ liệu sản phẩm đang được chọn trong bảng."""
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Thông báo", "Vui lòng chọn một sản phẩm!")
            return None
        item = self.table.item(row, 0)
        return item.text() if item else None


    def open_add_dialog(self):
        """Mở biểu mẫu thêm sản phẩm mới."""
        dialog = ProductFormDialog(self.db, self)
        if dialog.exec():
            self.load_products()
