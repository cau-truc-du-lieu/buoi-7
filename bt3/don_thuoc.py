"""Module nghiệp vụ xử lý danh sách đơn thuốc online của Pharmacity.

Mỗi đơn hàng có cấu trúc: [ma_don, trang_thai, so_tien]
- ma_don (str): định dạng 'PC' + 4 chữ số (ví dụ: 'PC1001').
- trang_thai (str): 'MOI' hoặc 'HUY'.
- so_tien (int): số nguyên dương (VNĐ).

Lưu ý: Tất cả hàm nghiệp vụ trong module này không gọi input() hoặc print().
"""

STATUS_NEW = "MOI"
STATUS_CANCELLED = "HUY"


def make_orders():
    """Tạo danh sách 9 đơn thuốc mẫu trong ngày (có 2 đơn hủy và các đơn PC1003, PC1005 trùng liền nhau)."""
    return [
        ["PC1001", STATUS_NEW, 125000],
        ["PC1002", STATUS_CANCELLED, 85000],
        ["PC1003", STATUS_NEW, 210000],
        ["PC1003", STATUS_NEW, 210000],
        ["PC1003", STATUS_NEW, 210000],
        ["PC1004", STATUS_CANCELLED, 150000],
        ["PC1005", STATUS_NEW, 320000],
        ["PC1005", STATUS_NEW, 320000],
        ["PC1006", STATUS_NEW, 95000],
    ]


def normalize_order_code(raw_code):
    """Chuẩn hóa mã đơn: bỏ khoảng trắng hai đầu và chuyển sang chữ in hoa."""
    if not isinstance(raw_code, str):
        return ""
    return raw_code.strip().upper()


def is_valid_order_code(code):
    """Kiểm tra mã đơn có đúng dạng 'PC' + 4 chữ số ASCII hay không."""
    normalized = normalize_order_code(code)
    if len(normalized) != 6 or not normalized.startswith("PC"):
        return False
    digits_part = normalized[2:]
    return digits_part.isascii() and digits_part.isdigit()


def parse_positive_amount(raw_amount):
    """Chuyển đổi và kiểm tra số tiền có phải là số nguyên dương hay không.

    Trả về giá trị int (> 0) nếu hợp lệ, ngược lại trả về None.
    """
    if isinstance(raw_amount, bool):
        return None
    if isinstance(raw_amount, int):
        return raw_amount if raw_amount > 0 else None
    if isinstance(raw_amount, str):
        cleaned = raw_amount.strip()
        # Chỉ chấp nhận chuỗi chữ số nguyên dương (không dấu thập phân, không dấu âm)
        if not cleaned or not (cleaned.isascii() and cleaned.isdigit()):
            return None
        value = int(cleaned)
        return value if value > 0 else None
    return None


def has_order(orders, code):
    """Kiểm tra xem danh sách có chứa ít nhất một đơn với mã đã cho hay không."""
    target_code = normalize_order_code(code)
    for order in orders:
        if order[0] == target_code:
            return True
    return False


def format_orders(orders):
    """Định dạng danh sách đơn thành chuỗi bảng để hiển thị."""
    if not orders:
        return "Danh sách đơn trống."

    lines = [
        f"{'STT':<5} {'Mã đơn':<10} {'Trạng thái':<12} {'Số tiền (VNĐ)':>15}",
        "-" * 46,
    ]
    for index, order in enumerate(orders, start=1):
        order_code, status, amount = order
        lines.append(f"{index:<5} {order_code:<10} {status:<12} {amount:>15,}")
    lines.append("-" * 46)
    lines.append(f"Tổng số đơn: {len(orders)}")
    return "\n".join(lines)


def add_order(orders, code, amount):
    """Nhận thêm một đơn mới với trạng thái 'MOI' vào cuối danh sách.

    Trả về tuple (thanh_cong, thong_bao).
    """
    normalized_code = normalize_order_code(code)
    if not is_valid_order_code(normalized_code):
        return (
            False,
            "Mã đơn không hợp lệ. Vui lòng nhập dạng PC + 4 chữ số (ví dụ: PC1001).",
        )

    parsed_amount = parse_positive_amount(amount)
    if parsed_amount is None:
        return (False, "Số tiền không hợp lệ. Vui lòng nhập số nguyên dương.")

    orders.append([normalized_code, STATUS_NEW, parsed_amount])
    return (
        True,
        f"Đã nhận đơn {normalized_code} với số tiền {parsed_amount:,} đ.",
    )


def cancel_order(orders, code):
    """Chuyển tất cả đơn có mã khớp đang ở trạng thái 'MOI' sang 'HUY'.

    Trả về số đơn đã được chuyển trạng thái sang 'HUY'.
    """
    target_code = normalize_order_code(code)
    if not is_valid_order_code(target_code):
        return 0

    cancelled_count = 0
    for order in orders:
        if order[0] == target_code and order[1] == STATUS_NEW:
            order[1] = STATUS_CANCELLED
            cancelled_count += 1
    return cancelled_count


def compact(orders):
    """Dồn các đơn 'MOI' lên đầu danh sách tại chỗ trong một lượt, giữ nguyên thứ tự.

    Không sử dụng pop, remove, insert.
    Trả về tuple (so_don_moi, so_lan_gan):
        - so_don_moi: số lượng đơn trạng thái 'MOI' được dồn lên đầu.
        - so_lan_gan: số lần thực hiện phép gán ghi đè phần tử trong danh sách.
    """
    write_idx = 0
    assign_count = 0
    for read_idx in range(len(orders)):
        if orders[read_idx][1] == STATUS_NEW:
            # Chỉ gán khi vị trí ghi khác vị trí đọc để tránh tự gán dư thừa
            if write_idx != read_idx:
                orders[write_idx] = orders[read_idx]
                assign_count += 1
            write_idx += 1
    return write_idx, assign_count


def drop_cancelled(orders):
    """Bỏ toàn bộ đơn trạng thái 'HUY' tại chỗ trong một lượt, giữ thứ tự đơn còn lại.

    Không sử dụng pop, remove, insert; chỉ cắt phần đuôi một lần duy nhất ở cuối.
    Trả về số đơn hủy đã loại bỏ.
    """
    original_len = len(orders)
    kept_count, _ = compact(orders)
    removed_count = original_len - kept_count
    if removed_count > 0:
        del orders[kept_count:]
    return removed_count


def merge_duplicates(orders):
    """Gộp các đơn có mã trùng liền nhau tại chỗ trong một lượt, giữ đơn đầu mỗi nhóm.

    Không gộp các đơn trùng nhưng không nằm liền kề nhau (ví dụ: A, B, A).
    Không sử dụng pop, remove, insert; chỉ cắt phần đuôi một lần duy nhất ở cuối.
    Trả về số đơn trùng đã gộp (loại bỏ).
    """
    original_len = len(orders)
    if original_len <= 1:
        return 0

    write_idx = 1
    for read_idx in range(1, original_len):
        # So sánh mã đơn hiện tại với mã đơn cuối cùng đã giữ lại
        if orders[read_idx][0] != orders[write_idx - 1][0]:
            if write_idx != read_idx:
                orders[write_idx] = orders[read_idx]
            write_idx += 1

    removed_count = original_len - write_idx
    if removed_count > 0:
        del orders[write_idx:]
    return removed_count


def reverse_in_place(orders):
    """Đảo ngược thứ tự danh sách đơn tại chỗ bằng kỹ thuật hai chỉ số.

    Không sử dụng reverse(), [::-1], reversed(), pop, remove, insert.
    """
    left_idx = 0
    right_idx = len(orders) - 1
    while left_idx < right_idx:
        orders[left_idx], orders[right_idx] = orders[right_idx], orders[left_idx]
        left_idx += 1
        right_idx -= 1
