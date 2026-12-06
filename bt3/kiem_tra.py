"""Bộ kiểm thử tự động 7 mục cho Pharmacity Order Cleanup CLI."""

import ast
import os
import subprocess
import sys
import time
from pathlib import Path

from don_thuoc import (
    STATUS_CANCELLED,
    STATUS_NEW,
    add_order,
    cancel_order,
    compact,
    drop_cancelled,
    format_orders,
    make_orders,
    merge_duplicates,
    reverse_in_place,
)

BASE_DIR = Path(__file__).resolve().parent


def configure_utf8_stdout():
    """Đảm bảo in tiếng Việt UTF-8 trên Windows."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")


def test_1_sample_add_cancel():
    """Mục 1: Kiểm tra dữ liệu mẫu, nhận đơn và hủy đơn."""
    orders = make_orders()
    assert len(orders) == 9, f"Kỳ vọng 9 đơn mẫu, nhận được {len(orders)}"
    cancelled_initial = sum(1 for order in orders if order[1] == STATUS_CANCELLED)
    assert cancelled_initial == 2, f"Kỳ vọng 2 đơn hủy, nhận được {cancelled_initial}"

    # Kiểm tra PC1003 và PC1005 có trùng liền nhau
    codes = [order[0] for order in orders]
    assert "PC1003" in codes and "PC1005" in codes

    # Nhận đơn hợp lệ (không phân biệt hoa/thường)
    ok, msg = add_order(orders, " pc2001 ", "150000")
    assert ok is True and "PC2001" in msg
    assert orders[-1] == ["PC2001", STATUS_NEW, 150000]

    # Nhận đơn sai định dạng mã hoặc số tiền không hợp lệ
    for bad_code in ["", "PC123", "PC12345", "AB1001", "PC12A4"]:
        ok, _ = add_order(orders, bad_code, 50000)
        assert ok is False, f"Mã sai '{bad_code}' đáng lẽ phải bị từ chối"

    for bad_amount in [0, -100, "0", "-50", "12.5", "abc", True, None]:
        ok, _ = add_order(orders, "PC2002", bad_amount)
        assert ok is False, f"Số tiền sai '{bad_amount}' đáng lẽ phải bị từ chối"

    # Hủy đơn có nhiều bản trùng liền nhau
    cancelled = cancel_order(orders, "pc1003")
    assert cancelled == 3, f"Kỳ vọng hủy 3 đơn PC1003, nhận được {cancelled}"
    assert cancel_order(orders, "PC1003") == 0
    assert cancel_order(orders, "PC9999") == 0


def test_2_compact_and_drop_cancelled():
    """Mục 2: Kiểm tra compact và drop_cancelled (Bẫy 1 - giữ thứ tự, tại chỗ)."""
    orders = make_orders()
    original_id = id(orders)
    expected_new_orders = [order[:] for order in orders if order[1] == STATUS_NEW]

    kept_count, assign_count = compact(orders)
    assert id(orders) == original_id, "compact phải xử lý tại chỗ trên cùng list"
    assert kept_count == 7, f"Kỳ vọng 7 đơn MOI, nhận được {kept_count}"
    assert assign_count == 6, f"Kỳ vọng 6 lần gán, nhận được {assign_count}"
    assert orders[:kept_count] == expected_new_orders

    # Kiểm tra drop_cancelled
    orders2 = make_orders()
    original_id2 = id(orders2)
    removed = drop_cancelled(orders2)
    assert id(orders2) == original_id2, "drop_cancelled phải xử lý tại chỗ"
    assert removed == 2
    assert orders2 == expected_new_orders


def test_3_merge_duplicates():
    """Mục 3: Kiểm tra merge_duplicates (Bẫy 2 - chỉ gộp đơn liền nhau, giữ đơn đầu)."""
    orders = make_orders()
    original_id = id(orders)
    # Đánh dấu đơn đầu của mỗi nhóm trùng bằng số tiền riêng để kiểm tra giữ đơn đầu
    orders[2][2] = 211111
    orders[6][2] = 322222

    merged = merge_duplicates(orders)
    assert id(orders) == original_id, "merge_duplicates phải xử lý tại chỗ"
    assert merged == 3, f"Kỳ vọng gộp 3 đơn trùng, nhận được {merged}"
    assert len(orders) == 6
    assert [order[0] for order in orders] == [
        "PC1001",
        "PC1002",
        "PC1003",
        "PC1004",
        "PC1005",
        "PC1006",
    ]
    assert orders[2][2] == 211111, "Phải giữ đơn đầu của nhóm PC1003"
    assert orders[4][2] == 322222, "Phải giữ đơn đầu của nhóm PC1005"

    # Bẫy 2: A, B, A không gộp gì
    non_adjacent = [
        ["PC3001", STATUS_NEW, 10000],
        ["PC3002", STATUS_NEW, 20000],
        ["PC3001", STATUS_NEW, 30000],
    ]
    snapshot = [item[:] for item in non_adjacent]
    assert merge_duplicates(non_adjacent) == 0
    assert non_adjacent == snapshot


def test_4_reverse_in_place():
    """Mục 4: Kiểm tra reverse_in_place bằng hai chỉ số tại chỗ."""
    odd_orders = [
        ["PC1001", STATUS_NEW, 10000],
        ["PC1002", STATUS_NEW, 20000],
        ["PC1003", STATUS_NEW, 30000],
    ]
    odd_id = id(odd_orders)
    reverse_in_place(odd_orders)
    assert id(odd_orders) == odd_id
    assert [o[0] for o in odd_orders] == ["PC1003", "PC1002", "PC1001"]

    even_orders = [
        ["PC1001", STATUS_NEW, 10000],
        ["PC1002", STATUS_NEW, 20000],
        ["PC1003", STATUS_NEW, 30000],
        ["PC1004", STATUS_NEW, 40000],
    ]
    even_id = id(even_orders)
    reverse_in_place(even_orders)
    assert id(even_orders) == even_id
    assert [o[0] for o in even_orders] == ["PC1004", "PC1003", "PC1002", "PC1001"]

    # Đảo 2 lần trở về ban đầu
    reverse_in_place(even_orders)
    assert [o[0] for o in even_orders] == ["PC1001", "PC1002", "PC1003", "PC1004"]


def test_5_edge_cases_and_code_constraints():
    """Mục 5: Kiểm tra Bẫy 3 (rỗng, 1 đơn) và ràng buộc kỹ thuật trong don_thuoc.py."""
    # Danh sách rỗng
    empty = []
    assert compact(empty) == (0, 0)
    assert drop_cancelled(empty) == 0
    assert merge_duplicates(empty) == 0
    reverse_in_place(empty)
    assert empty == []
    assert format_orders(empty) == "Danh sách đơn trống."
    assert cancel_order(empty, "PC1001") == 0

    # Danh sách 1 đơn MOI
    single_new = [["PC1001", STATUS_NEW, 50000]]
    assert compact(single_new) == (1, 0)
    assert drop_cancelled(single_new) == 0
    assert merge_duplicates(single_new) == 0
    reverse_in_place(single_new)
    assert single_new == [["PC1001", STATUS_NEW, 50000]]

    # Danh sách 1 đơn HUY
    single_cancelled = [["PC1002", STATUS_CANCELLED, 50000]]
    assert drop_cancelled(single_cancelled) == 1
    assert single_cancelled == []

    # Kiểm tra AST don_thuoc.py: không gọi input/print; không dùng phương thức cấm
    source_path = BASE_DIR / "don_thuoc.py"
    tree = ast.parse(source_path.read_text(encoding="utf-8"))

    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            assert node.func.id not in {"input", "print"}, (
                f"don_thuoc.py không được gọi {node.func.id}()"
            )

    in_place_funcs = {"compact", "drop_cancelled", "merge_duplicates", "reverse_in_place"}
    forbidden_methods = {"pop", "remove", "insert"}

    for func_node in tree.body:
        if isinstance(func_node, ast.FunctionDef) and func_node.name in in_place_funcs:
            for sub in ast.walk(func_node):
                if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Attribute):
                    assert sub.func.attr not in forbidden_methods, (
                        f"{func_node.name} không được gọi .{sub.func.attr}()"
                    )
                    if func_node.name == "reverse_in_place":
                        assert sub.func.attr != "reverse", (
                            "reverse_in_place không được gọi .reverse()"
                        )
                if func_node.name == "reverse_in_place":
                    if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name):
                        assert sub.func.id != "reversed", (
                            "reverse_in_place không được gọi reversed()"
                        )
                    if isinstance(sub, ast.Slice) and sub.step is not None:
                        raise AssertionError(
                            "reverse_in_place không được dùng slice có bước nhảy như [::-1]"
                        )


def test_6_performance_200k():
    """Mục 6: Bẫy 4 - Bỏ 100.000 đơn hủy trong 200.000 đơn dưới 2 giây."""
    total_orders = 200_000
    orders = [
        [f"PC{1000 + (i % 9000)}", STATUS_NEW if i % 2 == 0 else STATUS_CANCELLED, 100000 + i]
        for i in range(total_orders)
    ]

    start_time = time.perf_counter()
    removed = drop_cancelled(orders)
    elapsed = time.perf_counter() - start_time

    assert removed == 100_000, f"Kỳ vọng bỏ 100.000 đơn hủy, nhận được {removed}"
    assert len(orders) == 100_000
    assert orders[0][2] == 100000
    assert orders[-1][2] == 100000 + total_orders - 2
    assert elapsed < 2.0, f"Quá chậm: {elapsed:.3f}s (giới hạn 2.0s)"
    print(f"    (Hiệu năng 200.000 đơn: {elapsed:.4f}s)")


def test_7_cli_end_to_end():
    """Mục 7: Tự chạy main.py với kịch bản mẫu và dữ liệu sai (Bẫy 5)."""
    scripted_inputs = "\n".join(
        [
            # Luồng màn hình mẫu
            "4",
            "2",          # Gộp đơn trùng liền nhau -> 3 đơn, còn 6
            "3",
            "pc1005",     # Hủy PC1005 -> Đã hủy 1 đơn.
            "4",
            "1",          # Bỏ đơn hủy -> Đã bỏ 3 đơn hủy. Còn 3 đơn.
            # Đảo thứ tự và xem danh sách
            "4",
            "3",          # Đã đảo thứ tự danh sách.
            "1",          # Xem 3 đơn còn lại
            # Nhận đơn hợp lệ
            "2",
            "pc2001",
            "180000",
            # Bẫy 5: các trường hợp nhập sai
            "2",
            "SAI12",      # Mã đơn sai dạng khi nhận
            "2",
            "PC2002",
            "-5000",      # Số tiền âm
            "2",
            "PC2002",
            "abc",        # Số tiền không phải số
            "3",
            "BAD",        # Mã đơn sai dạng khi hủy
            "3",
            "PC9999",     # Hủy đơn không có
            "3",
            "PC2001",     # Hủy đơn vừa thêm -> Đã hủy 1 đơn.
            "3",
            "PC2001",     # Hủy lại đơn đã hủy
            "4",
            "9",          # Menu phụ sai
            "9",          # Menu chính sai
            # Thoát
            "5",
        ]
    ) + "\n"

    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"

    result = subprocess.run(
        [sys.executable, str(BASE_DIR / "main.py")],
        input=scripted_inputs,
        text=True,
        capture_output=True,
        encoding="utf-8",
        env=env,
        timeout=10,
        check=False,
    )

    assert result.returncode == 0, f"main.py thoát lỗi {result.returncode}: {result.stderr}"
    output = result.stdout

    expected_snippets = [
        "===== PHARMACITY - ĐƠN ONLINE TRONG NGÀY =====",
        "1. Bỏ đơn hủy  2. Gộp đơn trùng liền nhau  3. Đảo thứ tự",
        "Đã gộp 3 đơn trùng. Còn 6 đơn.",
        "Đã hủy 1 đơn.",
        "Đã bỏ 3 đơn hủy. Còn 3 đơn.",
        "Đã đảo thứ tự danh sách.",
        "Đã nhận đơn PC2001 với số tiền 180,000 đ.",
        "Mã đơn không hợp lệ. Vui lòng nhập dạng PC + 4 chữ số (ví dụ: PC1001).",
        "Số tiền không hợp lệ. Vui lòng nhập số nguyên dương.",
        "Không tìm thấy đơn PC9999.",
        "Đơn PC2001 đã ở trạng thái HUY.",
        "Thao tác không hợp lệ. Vui lòng chọn 1, 2 hoặc 3.",
        "Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến 5.",
        "Tạm biệt!",
    ]
    for snippet in expected_snippets:
        assert snippet in output, f"Thiếu thông báo kỳ vọng trong CLI output: {snippet!r}"


def main():
    """Chạy toàn bộ 7 mục kiểm thử và in kết quả."""
    configure_utf8_stdout()
    tests = [
        ("Mục 1 - Dữ liệu mẫu, nhận đơn & hủy đơn", test_1_sample_add_cancel),
        ("Mục 2 - compact & drop_cancelled (Bẫy 1)", test_2_compact_and_drop_cancelled),
        ("Mục 3 - merge_duplicates (Bẫy 2)", test_3_merge_duplicates),
        ("Mục 4 - reverse_in_place", test_4_reverse_in_place),
        ("Mục 5 - Bẫy 3 (rỗng, 1 đơn) & ràng buộc code", test_5_edge_cases_and_code_constraints),
        ("Mục 6 - Bẫy 4 (200.000 đơn < 2 giây)", test_6_performance_200k),
        ("Mục 7 - Kiểm thử CLI main.py & Bẫy 5", test_7_cli_end_to_end),
    ]

    passed_count = 0
    for title, test_func in tests:
        try:
            test_func()
            print(f"[ĐẠT] {title}")
            passed_count += 1
        except AssertionError as err:
            print(f"[TRƯỢT] {title}: {err}")
        except Exception as err:
            print(f"[LỖI] {title}: {type(err).__name__}: {err}")

    print(f"\nKết quả: {passed_count}/{len(tests)} mục đạt.")
    if passed_count != len(tests):
        sys.exit(1)


if __name__ == "__main__":
    main()
