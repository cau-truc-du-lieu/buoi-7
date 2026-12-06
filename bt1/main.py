"""Chương trình CLI quản lý quầy thuốc Nhà thuốc Long Châu (Long Chau Counter CLI)."""

import sys

from quay_thuoc import (
    MSG_INVALID_MENU,
    format_shelf,
    import_drug,
    lookup_drug,
    make_shelf,
    sell_drug,
)

MENU_TEXT = (
    "===== NHÀ THUỐC LONG CHÂU - QUẦY THUỐC =====\n"
    "1. Xem quầy thuốc\n"
    "2. Nhập thuốc\n"
    "3. Tra cứu thuốc\n"
    "4. Bán thuốc\n"
    "5. Thoát"
)


def configure_utf8_io() -> None:
    """Đảm bảo stdin/stdout dùng mã hóa UTF-8 để hiển thị đúng tiếng Việt."""
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except (ValueError, OSError):
                pass


def safe_input(prompt: str) -> str | None:
    """Đọc một dòng từ bàn phím; trả về None nếu gặp EOF hoặc ngắt Ctrl+C."""
    try:
        return input(prompt)
    except (EOFError, KeyboardInterrupt):
        return None


def run_cli() -> None:
    """Vòng lặp menu chính của chương trình quầy thuốc."""
    configure_utf8_io()
    shelf = make_shelf()
    first_round = True

    while True:
        if not first_round:
            print()
        first_round = False

        print(MENU_TEXT)
        raw_choice = safe_input("Chọn chức năng (1-5): ")
        if raw_choice is None:
            print("\nĐã thoát chương trình. Hẹn gặp lại!")
            break

        choice = raw_choice.strip()

        if choice == "1":
            print(format_shelf(shelf))

        elif choice == "2":
            raw_code = safe_input("Mã thuốc: ")
            if raw_code is None:
                print("\nĐã thoát chương trình. Hẹn gặp lại!")
                break
            raw_name = safe_input("Tên thuốc: ")
            if raw_name is None:
                print("\nĐã thoát chương trình. Hẹn gặp lại!")
                break
            raw_quantity = safe_input("Số hộp: ")
            if raw_quantity is None:
                print("\nĐã thoát chương trình. Hẹn gặp lại!")
                break

            _, message = import_drug(shelf, raw_code, raw_name, raw_quantity)
            print(message)

        elif choice == "3":
            raw_code = safe_input("Mã thuốc: ")
            if raw_code is None:
                print("\nĐã thoát chương trình. Hẹn gặp lại!")
                break

            _, message = lookup_drug(shelf, raw_code)
            print(message)

        elif choice == "4":
            raw_code = safe_input("Mã thuốc: ")
            if raw_code is None:
                print("\nĐã thoát chương trình. Hẹn gặp lại!")
                break
            raw_quantity = safe_input("Số hộp: ")
            if raw_quantity is None:
                print("\nĐã thoát chương trình. Hẹn gặp lại!")
                break

            _, message = sell_drug(shelf, raw_code, raw_quantity)
            print(message)

        elif choice == "5":
            print("Đã thoát chương trình. Hẹn gặp lại!")
            break

        else:
            print(MSG_INVALID_MENU)


if __name__ == "__main__":
    run_cli()
