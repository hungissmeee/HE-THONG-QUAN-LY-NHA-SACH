"""Các tiện ích phân quyền dùng chung cho giao diện nhà sách."""

ROLE_PAGE_ACCESS = {
    "Quản lý": (
        "home", "products", "suppliers", "imports", "invoices",
        "returns", "promotions", "authors", "genres", "publishers", "brands",
        "shifts", "report_center",
    ),
    "Thu ngân": ("home", "products", "invoices", "shifts"),
    "Nhân viên kho": (
        "home", "products", "suppliers", "imports", "authors",
        "genres", "publishers", "brands", "shifts",
    ),
    "Kế toán": (
        "home", "products", "suppliers", "imports", "invoices",
        "returns", "shifts", "report_center",
    ),
}

ALL_PAGE_KEYS = frozenset(
    page for pages in ROLE_PAGE_ACCESS.values() for page in pages
) | {"employees"}


def is_admin_account(username):
    """Nhận diện tài khoản quản trị hệ thống, không phân biệt hoa thường."""
    return str(username or "").strip().casefold() == "admin"


def allowed_pages_for_user(username, employee_role, role_page_access, all_page_keys):
    """Trả về các trang được phép mở; Admin được truy cập toàn bộ trang."""
    if is_admin_account(username):
        return set(all_page_keys)
    role = str(employee_role or "").strip().casefold()
    allowed = next(
        (
            pages for role_name, pages in role_page_access.items()
            if role_name.casefold() == role
        ),
        ("home",),
    )
    return set(allowed)



def can_access_page(username, employee_role, page_key):
    """Kiểm tra quyền mở phân hệ theo chính sách sidebar."""
    if is_admin_account(username):
        return str(page_key or "").strip() in ALL_PAGE_KEYS
    role = str(employee_role or "").strip().casefold()
    allowed = next(
        (
            pages for role_name, pages in ROLE_PAGE_ACCESS.items()
            if role_name.casefold() == role
        ),
        ("home",),
    )
    return str(page_key or "").strip() in allowed

