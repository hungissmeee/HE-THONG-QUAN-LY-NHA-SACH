"""Quy tắc cho mật khẩu mới khi nhân viên tự đổi mật khẩu."""

from unicodedata import category


MIN_PASSWORD_LENGTH = 8


def validate_new_password(password):
    """Kiểm tra mật khẩu mới mà không thay đổi nội dung người dùng nhập."""
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError(f"Mật khẩu mới phải có ít nhất {MIN_PASSWORD_LENGTH} ký tự.")

    # Chỉ tính dấu câu (P) và ký hiệu (S), không tính khoảng trắng hay dấu thanh.
    if not any(category(char)[0] in ("P", "S") for char in password):
        raise ValueError("Mật khẩu mới phải có ít nhất 1 ký tự đặc biệt, ví dụ !, @ hoặc #.")
