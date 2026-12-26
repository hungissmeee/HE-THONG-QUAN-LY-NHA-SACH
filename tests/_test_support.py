"""Shared imports for the ten business-function unit test modules."""

import os
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from ui.login import LoginWindow
from core.nhan_vien import NhanVienRepository
from core.nhan_vien import NhanVienService
from core.nha_cung_cap.repository import NhaCungCapRepository
from core.nha_cung_cap.service import NhaCungCapService
from core.phieu_nhap.repository import PhieuNhapRepository
from core.phieu_nhap.service import PhieuNhapService
from core.nhan_vien import NhanVienRepository
from core.nhan_vien import NhanVienService
from core.hoa_don.repository import HoaDonRepository
from core.hoa_don.service import HoaDonService
from core.san_pham.repository import SanPhamRepository
from core.san_pham.service import SanPhamService
from core.khuyen_mai.repository import KhuyenMaiRepository
from core.khuyen_mai.service import KhuyenMaiService
from ui.san_pham.bieu_mau import ProductFormDialog
from ui.san_pham.tim_kiem import find_matching_product_codes
from ui.hoa_don.danh_sach import InvoiceWindow
from ui.hoa_don.tao_bieu_mau import CreateInvoiceDialog
from core.doi_tra.repository import ReturnRepository
from core.doi_tra.service import ReturnService
from ui.doi_tra.tao_bieu_mau import CreateReturnDialog
from core.bao_cao.repository import BaoCaoRepository
from core.bao_cao.service import BaoCaoService

_APP = QApplication.instance() or QApplication([])

__all__ = [name for name in globals() if not name.startswith("_")] + ["_APP"]
