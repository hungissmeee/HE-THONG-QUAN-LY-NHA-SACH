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

_APP = QApplication.instance() or QApplication([])

__all__ = [name for name in globals() if not name.startswith("_")] + ["_APP"]
