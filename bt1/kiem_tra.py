"""Bộ kiểm thử 6 mục cho dự án Long Chau Counter CLI."""

import ast
import copy
import os
from pathlib import Path
import subprocess
import sys

from quay_thuoc import (
    DrugArray,
    MSG_EMPTY_NAME,
    MSG_INVALID_CODE,
    MSG_INVALID_MENU,
    MSG_INVALID_QUANTITY,
    format_shelf,
    import_drug,
    lookup_drug,
    make_shelf,
    sell_drug,
)

BASE_DIR = Path(__file__).resolve().parent


def configure_utf8_stdout() -> None:
    """Đảm bảo stdout dùng UTF-8 khi in kết quả kiểm thử trên Windows."""
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except (ValueError, OSError):
            pass


def snapshot_shelf(shelf: DrugArray) -> tuple[int, int, int, list]:
    """Chụp lại toàn bộ trạng thái quầy để so sánh bất biến khi có lỗi."""
    return (
        shelf.size(),
        shelf.capacity(),
        shelf.copies,
        copy.deepcopy(shelf.items()),
    )


def test_1_empty_slots_not_drugs() -> None:
    """Mục 1: Bẫy 1 — Ô trống không phải thuốc; kiểm tra size/capacity/get/items."""
    shelf = DrugArray()
    for i in range(1, 6):
        shelf.append([f"LC10{i}", f"Thuốc số {i}", i * 5])

    assert shelf.size() == 5, f"Kỳ vọng size=5, nhận {shelf.size()}"
    assert shelf.capacity() == 8, f"Kỳ vọng capacity=8, nhận {shelf.capacity()}"

    drug_items = shelf.items()
    assert len(drug_items) == 5, f"items() phải trả 5 thuốc, nhận {len(drug_items)}"
    assert all(item is not None for item in drug_items), "items() không được chứa None"

    for idx in range(5):
        assert shelf.get(idx) == drug_items[idx], f"get({idx}) không khớp items()[{idx}]"

    for bad_idx in (-1, 5):
        raised = False
        try:
            shelf.get(bad_idx)
        except IndexError:
            raised = True
        assert raised, f"get({bad_idx}) phải ném IndexError"


def test_2_doubling_and_constraints() -> None:
    """Mục 2: Bẫy 2 — Gấp đôi đúng lúc từ 1 đến 9 thuốc & kiểm tra ràng buộc code."""
    shelf = DrugArray()
    expected = [
        (1, 1, 0),
        (2, 2, 1),
        (3, 4, 3),
        (4, 4, 3),
        (5, 8, 7),
        (6, 8, 7),
        (7, 8, 7),
        (8, 8, 7),
        (9, 16, 15),
    ]

    for step, (exp_size, exp_cap, exp_copies) in enumerate(expected, start=1):
        shelf.append([f"LC20{step}", f"Thuốc {step}", 10])
        actual = (shelf.size(), shelf.capacity(), shelf.copies)
        assert actual == (exp_size, exp_cap, exp_copies), (
            f"Bước thêm thứ {step}: kỳ vọng {(exp_size, exp_cap, exp_copies)}, nhận {actual}"
        )

    # Kiểm tra tĩnh mã nguồn quay_thuoc.py
    source_path = BASE_DIR / "quay_thuoc.py"
    tree = ast.parse(source_path.read_text(encoding="utf-8"))

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            # Hàm nghiệp vụ trong quay_thuoc.py không được gọi input() hoặc print()
            if isinstance(node.func, ast.Name) and node.func.id in ("input", "print"):
                raise AssertionError(
                    f"quay_thuoc.py không được gọi {node.func.id}() (dòng {node.lineno})"
                )
            # Không được gọi append/insert trên _data hoặc new_data
            if isinstance(node.func, ast.Attribute) and node.func.attr in (
                "append",
                "insert",
            ):
                owner = node.func.value
                if (
                    isinstance(owner, ast.Attribute) and owner.attr == "_data"
                ) or (
                    isinstance(owner, ast.Name) and owner.id in ("_data", "new_data")
                ):
                    raise AssertionError(
                        f"Không được dùng {node.func.attr}() trên vùng lưu trữ (dòng {node.lineno})"
                    )


def test_3_find_and_checks_counter() -> None:
    """Mục 3: Kiểm tra find() và bộ đếm số lần so sánh checks."""
    shelf = make_shelf()

    # Tìm ở đầu
    assert shelf.find("LC101") == 0
    assert shelf.checks == 1, f"Tìm đầu mảng phải so sánh 1 lần, nhận {shelf.checks}"

    # Tìm ở giữa (không phân biệt hoa/thường và khoảng trắng)
    assert shelf.find("  lc102 ") == 1
    assert shelf.checks == 2, f"Tìm vị trí 1 phải so sánh 2 lần, nhận {shelf.checks}"

    # Tìm ở cuối
    assert shelf.find("LC103") == 2
    assert shelf.checks == 3, f"Tìm cuối mảng phải so sánh 3 lần, nhận {shelf.checks}"

    # Tìm không tồn tại
    assert shelf.find("LC999") == -1
    assert shelf.checks == 3, f"Tìm không thấy phải so sánh 3 lần, nhận {shelf.checks}"


def test_4_business_operations_valid() -> None:
    """Mục 4: Kiểm tra make_shelf() và 4 chức năng nghiệp vụ trong trường hợp hợp lệ."""
    shelf = make_shelf()

    # Chức năng 1 — Xem quầy
    view_output = format_shelf(shelf)
    expected_view = (
        "1. LC101 | Panadol Extra | 24 hộp\n"
        "2. LC102 | Berberin | 15 hộp\n"
        "3. LC103 | Vitamin C 500mg | 40 hộp\n"
        "Đang lưu 3/4 ô, đã chép 0 lần"
    )
    assert view_output == expected_view, f"Hiển thị quầy không khớp:\n{view_output}"

    # Chức năng 2 — Nhập thuốc mới (chưa cần gấp đôi vì 3/4 -> 4/4)
    ok, msg = import_drug(shelf, "LC104", "Men vi sinh Biolactyl", "30")
    assert ok and msg == "Đã thêm mới LC104: còn 30 hộp.", msg
    assert (shelf.size(), shelf.capacity(), shelf.copies) == (4, 4, 0)

    # Nhập thêm thuốc mới thứ 5 -> gấp đôi 4 -> 8, chép 4 phần tử
    ok, msg = import_drug(shelf, "LC105", "Efferalgan 500mg", 12)
    assert ok and msg == "Đã thêm mới LC105: còn 12 hộp.", msg
    assert (shelf.size(), shelf.capacity(), shelf.copies) == (5, 8, 4)

    # Nhập cộng dồn mã đã có (chữ thường, tên trống)
    ok, msg = import_drug(shelf, "lc102", "", "10")
    assert ok and msg == "Đã cộng thêm LC102: còn 25 hộp.", msg
    assert shelf.size() == 5 and shelf.get(1)[2] == 25

    # Chức năng 3 — Tra cứu có và không có
    ok, msg = lookup_drug(shelf, "lc102")
    assert ok and msg == "Vị trí 1: Berberin, còn 25 hộp (so sánh 2 mã).", msg

    ok, msg = lookup_drug(shelf, "LC999")
    assert (not ok) and msg == "Không có thuốc này (so sánh 5 mã).", msg

    # Chức năng 4 — Bán thuốc hợp lệ và bán hết về 0 hộp
    ok, msg = sell_drug(shelf, "LC101", "4")
    assert ok and msg == "Đã bán 4 hộp LC101: còn 20 hộp.", msg

    ok, msg = sell_drug(shelf, "LC101", 20)
    assert ok and msg == "Đã bán 20 hộp LC101: còn 0 hộp.", msg


def test_5_invalid_data_preserves_shelf() -> None:
    """Mục 5: Bẫy 3 — Dữ liệu sai trả đúng thông báo và giữ nguyên trạng thái quầy."""
    shelf = make_shelf()
    before = snapshot_shelf(shelf)

    # Mã sai dạng khi nhập, tra cứu, bán
    for bad_code in ("", "   ", "AB101", "LC12", "LC1234", "LC10A"):
        ok, msg = import_drug(shelf, bad_code, "Thuốc thử", "5")
        assert (not ok) and msg == MSG_INVALID_CODE, (bad_code, msg)

        ok, msg = lookup_drug(shelf, bad_code)
        assert (not ok) and msg == MSG_INVALID_CODE, (bad_code, msg)

        ok, msg = sell_drug(shelf, bad_code, "5")
        assert (not ok) and msg == MSG_INVALID_CODE, (bad_code, msg)

    # Số hộp không phải số nguyên dương
    for bad_qty in ("", "abc", "0", "-3", "2.5", 0, -1, True):
        ok, msg = import_drug(shelf, "LC101", "", bad_qty)
        assert (not ok) and msg == MSG_INVALID_QUANTITY, (bad_qty, msg)

        ok, msg = sell_drug(shelf, "LC101", bad_qty)
        assert (not ok) and msg == MSG_INVALID_QUANTITY, (bad_qty, msg)

    # Tên trống với mã mới
    ok, msg = import_drug(shelf, "LC200", "   ", "10")
    assert (not ok) and msg == MSG_EMPTY_NAME, msg

    # Mã không tồn tại khi bán
    ok, msg = sell_drug(shelf, "LC999", "2")
    assert (not ok) and msg == "Không có thuốc mã LC999 trên quầy.", msg

    # Bán quá số hộp hiện có
    ok, msg = sell_drug(shelf, "LC102", "16")
    assert (not ok) and msg == "Không đủ thuốc để bán: LC102 chỉ còn 15 hộp.", msg

    # Kiểm tra quầy giữ nguyên hoàn toàn
    after = snapshot_shelf(shelf)
    assert after == before, f"Quầy bị thay đổi sau dữ liệu sai!\nTrước: {before}\nSau: {after}"


def test_6_cli_end_to_end() -> None:
    """Mục 6: Chạy tự động main.py với chuỗi thao tác hợp lệ, dữ liệu sai và menu sai."""
    script_inputs = [
        # 1. Xem quầy ban đầu
        "1",
        # 2. Thêm mới LC104
        "2",
        "LC104",
        "Men vi sinh Biolactyl",
        "30",
        # 3. Cộng dồn lc102 với tên trống
        "2",
        "lc102",
        "",
        "10",
        # 4. Nhập dữ liệu sai: mã sai, tên trống với mã mới, số hộp âm
        "2",
        "SAI99",
        "Thuốc sai",
        "5",
        "2",
        "LC109",
        "",
        "5",
        "2",
        "LC109",
        "Thuốc mới",
        "-2",
        # 5. Tra cứu có và không có
        "3",
        "LC104",
        "3",
        "LC999",
        # 6. Bán hợp lệ, bán quá số hộp, bán mã không tồn tại
        "4",
        "LC101",
        "4",
        "4",
        "LC101",
        "999",
        "4",
        "LC888",
        "1",
        # 7. Bẫy 4: chọn menu sai
        "0",
        "9",
        "abc",
        # 8. Xem lại quầy cuối cùng
        "1",
        # 9. Thoát
        "5",
    ]

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"

    result = subprocess.run(
        [sys.executable, str(BASE_DIR / "main.py")],
        input="\n".join(script_inputs) + "\n",
        text=True,
        encoding="utf-8",
        capture_output=True,
        env=env,
        timeout=15,
        check=False,
    )

    assert result.returncode == 0, f"main.py thoát với mã {result.returncode}: {result.stderr}"
    assert not result.stderr.strip(), f"main.py có lỗi stderr:\n{result.stderr}"

    stdout = result.stdout
    expected_fragments = [
        "===== NHÀ THUỐC LONG CHÂU - QUẦY THUỐC =====",
        "1. LC101 | Panadol Extra | 24 hộp",
        "2. LC102 | Berberin | 15 hộp",
        "3. LC103 | Vitamin C 500mg | 40 hộp",
        "Đang lưu 3/4 ô, đã chép 0 lần",
        "Đã thêm mới LC104: còn 30 hộp.",
        "Đã cộng thêm LC102: còn 25 hộp.",
        MSG_INVALID_CODE,
        MSG_EMPTY_NAME,
        MSG_INVALID_QUANTITY,
        "Vị trí 3: Men vi sinh Biolactyl, còn 30 hộp (so sánh 4 mã).",
        "Không có thuốc này (so sánh 4 mã).",
        "Đã bán 4 hộp LC101: còn 20 hộp.",
        "Không đủ thuốc để bán: LC101 chỉ còn 20 hộp.",
        "Không có thuốc mã LC888 trên quầy.",
        MSG_INVALID_MENU,
        "4. LC104 | Men vi sinh Biolactyl | 30 hộp",
        "Đang lưu 4/4 ô, đã chép 0 lần",
        "Đã thoát chương trình. Hẹn gặp lại!",
    ]

    for fragment in expected_fragments:
        assert fragment in stdout, f"Thiếu thông báo kỳ vọng trong output CLI: {fragment!r}"

    # Đảm bảo thông báo menu sai xuất hiện đúng 3 lần (cho 0, 9, abc)
    menu_err_count = stdout.count(MSG_INVALID_MENU)
    assert menu_err_count == 3, f"Kỳ vọng 3 lần báo menu sai, nhận {menu_err_count}"


def main() -> int:
    """Chạy toàn bộ 6 mục kiểm thử và tổng kết kết quả."""
    configure_utf8_stdout()
    tests = [
        ("Mục 1 — Bẫy 1: Ô trống không phải thuốc & size/capacity/get/items", test_1_empty_slots_not_drugs),
        ("Mục 2 — Bẫy 2: Gấp đôi 1..9 thuốc & ràng buộc cài đặt", test_2_doubling_and_constraints),
        ("Mục 3 — Tra cứu find() và bộ đếm checks", test_3_find_and_checks_counter),
        ("Mục 4 — Nghiệp vụ xem/nhập/tra cứu/bán hợp lệ", test_4_business_operations_valid),
        ("Mục 5 — Bẫy 3: Dữ liệu sai & quầy giữ nguyên", test_5_invalid_data_preserves_shelf),
        ("Mục 6 — Chạy tự động main.py kiểm tra CLI đầu-cuối", test_6_cli_end_to_end),
    ]

    passed = 0
    for title, test_func in tests:
        try:
            test_func()
            print(f"[PASS] {title}")
            passed += 1
        except AssertionError as exc:
            print(f"[FAIL] {title}\n       Chi tiết: {exc}")
        except Exception as exc:
            print(f"[ERROR] {title}\n       Ngoại lệ: {type(exc).__name__}: {exc}")

    print(f"\nKết quả: {passed}/{len(tests)} mục đạt.")
    return 0 if passed == len(tests) else 1


if __name__ == "__main__":
    raise SystemExit(main())
