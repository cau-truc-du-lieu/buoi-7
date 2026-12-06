"""Giao diện dòng lệnh (CLI) - Pharmacity Order Cleanup CLI.

Cung cấp menu tương tác cho nhân viên Pharmacity xem, nhận, hủy
và dọn danh sách đơn thuốc online trong ngày.
"""

import sys

from don_thuoc import (
    add_order,
    cancel_order,
    drop_cancelled,
    format_orders,
    has_order,
    is_valid_order_code,
    make_orders,
    merge_duplicates,
    normalize_order_code,
    reverse_in_place,
)


def configure_utf8_io():
    """Đảm bảo luồng nhập/xuất chuẩn hỗ trợ tiếng Việt UTF-8 trên Windows."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")


def print_main_menu():
    """Hiển thị menu chính của chương trình."""
    print("===== PHARMACITY - ĐƠN ONLINE TRONG NGÀY =====")
    print("1. Xem danh sách đơn")
    print("2. Nhận đơn")
    print("3. Hủy đơn")
    print("4. Dọn danh sách")
    print("5. Thoát")


def handle_view_orders(orders):
    """Chức năng 1: Hiển thị danh sách đơn hiện có."""
    print(format_orders(orders))


def handle_add_order(orders):
    """Chức năng 2: Nhận thêm đơn mới (mã PC + 4 chữ số, số tiền nguyên dương)."""
    raw_code = input("Mã đơn: ")
    if not is_valid_order_code(raw_code):
        print("Mã đơn không hợp lệ. Vui lòng nhập dạng PC + 4 chữ số (ví dụ: PC1001).")
        return

    raw_amount = input("Số tiền: ")
    _, message = add_order(orders, raw_code, raw_amount)
    print(message)


def handle_cancel_order(orders):
    """Chức năng 3: Chuyển mọi đơn đang 'MOI' của mã đã nhập sang 'HUY'."""
    raw_code = input("Mã đơn: ")
    if not is_valid_order_code(raw_code):
        print("Mã đơn không hợp lệ. Vui lòng nhập dạng PC + 4 chữ số (ví dụ: PC1001).")
        return

    normalized_code = normalize_order_code(raw_code)
    if not has_order(orders, normalized_code):
        print(f"Không tìm thấy đơn {normalized_code}.")
        return

    cancelled_count = cancel_order(orders, normalized_code)
    if cancelled_count == 0:
        print(f"Đơn {normalized_code} đã ở trạng thái HUY.")
    else:
        print(f"Đã hủy {cancelled_count} đơn.")


def handle_cleanup_menu(orders):
    """Chức năng 4: Menu phụ dọn danh sách tại chỗ."""
    print("1. Bỏ đơn hủy  2. Gộp đơn trùng liền nhau  3. Đảo thứ tự")
    sub_choice = input("Chọn thao tác: ").strip()

    if sub_choice == "1":
        removed_count = drop_cancelled(orders)
        print(f"Đã bỏ {removed_count} đơn hủy. Còn {len(orders)} đơn.")
    elif sub_choice == "2":
        merged_count = merge_duplicates(orders)
        print(f"Đã gộp {merged_count} đơn trùng. Còn {len(orders)} đơn.")
    elif sub_choice == "3":
        reverse_in_place(orders)
        print("Đã đảo thứ tự danh sách.")
    else:
        print("Thao tác không hợp lệ. Vui lòng chọn 1, 2 hoặc 3.")


def run_cli(orders=None):
    """Vòng lặp chính điều phối menu CLI."""
    configure_utf8_io()
    if orders is None:
        orders = make_orders()

    while True:
        print_main_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nTạm biệt!")
            break

        try:
            if choice == "1":
                handle_view_orders(orders)
            elif choice == "2":
                handle_add_order(orders)
            elif choice == "3":
                handle_cancel_order(orders)
            elif choice == "4":
                handle_cleanup_menu(orders)
            elif choice == "5":
                print("Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến 5.")
        except (EOFError, KeyboardInterrupt):
            print("\nTạm biệt!")
            break

        print()


if __name__ == "__main__":
    run_cli()
