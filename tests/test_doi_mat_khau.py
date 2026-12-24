"""Kiểm thử đổi mật khẩu, không cần kết nối SQL Server thật."""

import unittest
from unittest.mock import Mock, patch

from tests._test_support import _APP  # Khởi tạo QApplication trước khi tạo hộp thoại.
from PySide6.QtWidgets import QLabel
from core.password_policy import validate_new_password
from database.connection import Database
from ui.doi_mat_khau import ChangePasswordDialog


class ChangePasswordDialogTests(unittest.TestCase):
    def setUp(self):
        self.db = Mock(spec=Database)
        self.dialog = ChangePasswordDialog(self.db)
        self.addCleanup(self.dialog.close)
        messages = patch("ui.doi_mat_khau.QMessageBox")
        self.messages = messages.start()
        self.addCleanup(messages.stop)

    def submit(self, new, old="cu", confirm=None):
        self.dialog.old_password.setText(old)
        self.dialog.new_password.setText(new)
        self.dialog.confirm_password.setText(new if confirm is None else confirm)
        self.dialog.change_button.click()

    def test_dialog_explains_both_requirements(self):
        self.dialog.show()
        _APP.processEvents()
        labels = [label.text() for label in self.dialog.findChildren(QLabel) if label.isVisible()]
        self.assertTrue(any("8 ký tự" in text and "ký tự đặc biệt" in text for text in labels))

    def test_rejects_weak_passwords_before_calling_database(self):
        for password, reason in [
            ("Abc123!", "8 ký tự"),
            ("Abcd1234", "ký tự đặc biệt"),
            ("MậtKhẩu123", "ký tự đặc biệt"),
            ("Abcd 123", "ký tự đặc biệt"),
            ("Abcd123\t", "ký tự đặc biệt"),
        ]:
            with self.subTest(password=password):
                self.messages.reset_mock()
                self.submit(password)
                self.messages.warning.assert_called_once()
                self.assertIn(reason, self.messages.warning.call_args.args[2])
                self.db.change_password.assert_not_called()
                self.messages.information.assert_not_called()

    def test_accepts_exactly_eight_characters_and_short_old_password(self):
        self.submit("Abcd123!")
        self.db.change_password.assert_called_once_with("cu", "Abcd123!")
        self.messages.information.assert_called_once()
        self.assertEqual(self.dialog.result(), self.dialog.DialogCode.Accepted)

    def test_accepts_special_characters_in_the_requirement(self):
        for symbol in "@#$!%":
            with self.subTest(symbol=symbol):
                validate_new_password("abcdefg" + symbol)

    def test_preserves_existing_checks(self):
        for fields in [
            {"old": ""},
            {"confirm": ""},
            {"old": "Abcd123!"},
            {"confirm": "Abcd123?"},
        ]:
            with self.subTest(fields=fields):
                self.messages.reset_mock()
                self.submit("Abcd123!", **fields)
                self.messages.warning.assert_called_once()
                self.db.change_password.assert_not_called()


class DatabasePasswordTests(unittest.TestCase):
    @patch("database.connection.pyodbc.connect", side_effect=RuntimeError("Sai mật khẩu cũ"))
    def test_invalid_current_password_stops_before_update(self, connect):
        db = Database()
        db.username = "NV001"
        with self.assertRaisesRegex(RuntimeError, "Sai mật khẩu cũ"):
            db.change_password("cu", "Abcd123@")
        connect.assert_called_once()
        self.assertIn("PWD={cu};", connect.call_args.args[0])
        connect.return_value.cursor.assert_not_called()

    @patch("database.connection.pyodbc.connect")
    def test_direct_call_rejects_invalid_password_before_connecting(self, connect):
        db = Database()
        db.username = "NV001"
        for password in ("Abc123!", "Abcd1234", "Abcd123\u200b"):
            with self.subTest(password=password), self.assertRaises(ValueError):
                db.change_password("cu", password)
        connect.assert_not_called()

    @patch("database.connection.pyodbc.connect")
    def test_valid_password_reaches_database_and_closes_temporary_connection(self, connect):
        db = Database()
        db.username = "NV001"
        db.change_password("cu", "Abcd123@")
        connection = connect.return_value
        connection.cursor.return_value.execute.assert_called_once()
        connection.close.assert_called_once()
