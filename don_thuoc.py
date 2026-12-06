"""Các hàm xử lý danh sách đơn thuốc online cho Pharmacity Order Cleanup CLI."""

from __future__ import annotations

import re

ORDER_CODE_PATTERN = re.compile(r"^PC\d{4}$")
VALID_STATUSES = {"MOI", "HUY"}


def make_orders() -> list[list[object]]:
    """Trả về 9 đơn mẫu có 2 đơn hủy và các đơn PC1003, PC1005 gửi trùng liền nhau."""
    return [
        ["PC1001", "MOI", 75_000],
        ["PC1002", "HUY", 120_000],
        ["PC1003", "MOI", 90_000],
        ["PC1003", "MOI", 90_000],
        ["PC1004", "HUY", 55_000],
        ["PC1005", "MOI", 150_000],
        ["PC1005", "MOI", 150_000],
        ["PC1006", "MOI", 64_000],
        ["PC1007", "MOI", 82_000],
    ]


def normalize_order_code(raw_code: object) -> str | None:
    """Chuẩn hóa và kiểm tra mã đơn dạng PC + 4 chữ số."""
    if not isinstance(raw_code, str):
        return None
    normalized = raw_code.strip().upper()
    if ORDER_CODE_PATTERN.fullmatch(normalized):
        return normalized
    return None


def format_vnd(amount: int) -> str:
    """Định dạng số nguyên thành chuỗi tiền tệ kiểu Việt Nam, ví dụ 75000 -> '75.000đ'."""
    return f"{amount:,}".replace(",", ".") + "đ"


def format_orders(orders: list[list[object]]) -> str:
    """Định dạng danh sách đơn hàng thành chuỗi hiển thị."""
    if not orders:
        return "Danh sách đơn trống."

    lines: list[str] = []
    for idx, order in enumerate(orders, start=1):
        code = str(order[0])
        status = str(order[1])
        amount_raw = order[2]
        amount_str = format_vnd(amount_raw) if isinstance(amount_raw, int) else str(amount_raw)
        lines.append(f"{idx}. {code} | {status} | {amount_str}")
    return "\n".join(lines)


def add_order(orders: list[list[object]], raw_code: object, amount: object) -> tuple[bool, str]:
    """Thêm đơn mới trạng thái 'MOI' vào cuối danh sách nếu mã và số tiền hợp lệ."""
    code = normalize_order_code(raw_code)
    if code is None:
        return False, "Mã đơn không hợp lệ. Định dạng đúng: PC và 4 chữ số (ví dụ: PC1008)."

    if isinstance(amount, bool) or not isinstance(amount, int) or amount <= 0:
        return False, "Số tiền phải là số nguyên dương lớn hơn 0."

    orders.append([code, "MOI", amount])
    return True, f"Đã thêm đơn {code}."


def cancel_order(orders: list[list[object]], raw_code: object) -> tuple[bool, str]:
    """Chuyển mọi đơn có mã khớp đang 'MOI' sang 'HUY'; không dùng pop/remove/insert."""
    code = normalize_order_code(raw_code)
    if code is None:
        return False, "Mã đơn không hợp lệ. Định dạng đúng: PC và 4 chữ số (ví dụ: PC1005)."

    cancelled_count = 0
    for order in orders:
        if order[0] == code and order[1] == "MOI":
            order[1] = "HUY"
            cancelled_count += 1

    if cancelled_count == 0:
        return False, f"Không tìm thấy đơn {code} đang ở trạng thái MOI để hủy."

    return True, f"Đã hủy {cancelled_count} đơn."


def compact(orders: list[list[object]]) -> tuple[int, int]:
    """Dồn các đơn 'MOI' lên đầu giữ thứ tự, cắt phần đuôi, trả về (số lần gán, số đơn bị bỏ).

    Thực hiện tại chỗ trong một lượt, không dùng pop, remove, insert.
    """
    total_before = len(orders)
    write_idx = 0
    assign_count = 0

    for read_idx in range(total_before):
        order = orders[read_idx]
        if order[1] == "MOI":
            orders[write_idx] = order
            assign_count += 1
            write_idx += 1

    del orders[write_idx:]
    removed_count = total_before - len(orders)
    return assign_count, removed_count


def drop_cancelled(orders: list[list[object]]) -> str:
    """Loại bỏ các đơn 'HUY' tại chỗ trong một lượt và trả về thông báo chuẩn."""
    _, removed_count = compact(orders)
    return f"Đã bỏ {removed_count} đơn hủy. Còn {len(orders)} đơn."


def merge_duplicates(orders: list[list[object]]) -> str:
    """Gộp các đơn trùng mã liền nhau tại chỗ (giữ đơn đầu mỗi nhóm), không dùng pop/remove/insert."""
    total_before = len(orders)
    if total_before == 0:
        return "Đã gộp 0 đơn trùng. Còn 0 đơn."

    write_idx = 1
    for read_idx in range(1, total_before):
        current_order = orders[read_idx]
        prev_kept_order = orders[write_idx - 1]
        if current_order[0] != prev_kept_order[0]:
            orders[write_idx] = current_order
            write_idx += 1

    del orders[write_idx:]
    merged_count = total_before - len(orders)
    return f"Đã gộp {merged_count} đơn trùng. Còn {len(orders)} đơn."


def reverse_in_place(orders: list[list[object]]) -> str:
    """Đảo thứ tự danh sách tại chỗ bằng hai chỉ số; không dùng reverse(), [::-1], reversed()."""
    left = 0
    right = len(orders) - 1

    while left < right:
        orders[left], orders[right] = orders[right], orders[left]
        left += 1
        right -= 1

    return "Đã đảo thứ tự danh sách."