# Phân tích và Thiết kế — Pharmacity Order Cleanup CLI

## 1. Cấu trúc dữ liệu & Dữ liệu mẫu

Mỗi đơn thuốc online được biểu diễn bởi một danh sách 3 phần tử theo thứ tự thời gian nhận:

```python
[ma_don, trang_thai, so_tien]
```

- `ma_don` (`str`): định dạng `PC` + 4 chữ số (ví dụ: `PC1001`), không phân biệt hoa/thường khi nhập, lưu chuẩn ở dạng in hoa.
- `trang_thai` (`str`): `"MOI"` hoặc `"HUY"`.
- `so_tien` (`int`): số nguyên dương (VNĐ).

Hàm `make_orders()` trả về 9 đơn mẫu (gồm 2 đơn hủy `PC1002`, `PC1004` và 2 nhóm đơn trùng liền nhau `PC1003` × 3, `PC1005` × 2):

| Chỉ số | Mã đơn | Trạng thái | Số tiền (VNĐ) |
| :---: | :---: | :---: | ---: |
| 0 | `PC1001` | `MOI` | 125,000 |
| 1 | `PC1002` | `HUY` | 85,000 |
| 2 | `PC1003` | `MOI` | 210,000 |
| 3 | `PC1003` | `MOI` | 210,000 |
| 4 | `PC1003` | `MOI` | 210,000 |
| 5 | `PC1004` | `HUY` | 150,000 |
| 6 | `PC1005` | `MOI` | 320,000 |
| 7 | `PC1005` | `MOI` | 320,000 |
| 8 | `PC1006` | `MOI` | 95,000 |

---

## 2. Input / Output của từng chức năng (thường và các bẫy dữ liệu)

### Chức năng 1 — Xem danh sách đơn (`format_orders`)
- **Input:** danh sách `orders`.
- **Output (thường):** bảng gồm STT, Mã đơn, Trạng thái, Số tiền và dòng `Tổng số đơn: <n>`.
- **Bẫy 3 (rỗng / 1 đơn):**
  - Danh sách rỗng `[]` → in `Danh sách đơn trống.` (không lỗi).
  - Danh sách 1 đơn → hiển thị bình thường bảng 1 dòng và `Tổng số đơn: 1`.

### Chức năng 2 — Nhận đơn (`add_order`)
- **Input:** `ma_don` (chuỗi từ người dùng), `so_tien` (chuỗi/số từ người dùng).
- **Output (thường):** chuẩn hóa `ma_don` (bỏ khoảng trắng, in hoa), thêm `[ma_don, "MOI", so_tien]` vào cuối `orders`; thông báo `Đã nhận đơn <MA_DON> với số tiền <so_tien> đ.`
- **Bẫy 5 (nhập sai):**
  - `ma_don` không đúng dạng `PC` + 4 chữ số (ví dụ `SAI12`, `PC123`, `PC12345`, `PC12A4`, rỗng) → không thêm, in `Mã đơn không hợp lệ. Vui lòng nhập dạng PC + 4 chữ số (ví dụ: PC1001).`
  - `so_tien` không phải số nguyên dương (ví dụ `0`, `-5000`, `12.5`, `abc`, rỗng) → không thêm, in `Số tiền không hợp lệ. Vui lòng nhập số nguyên dương.`

### Chức năng 3 — Hủy đơn (`cancel_order`)
- **Input:** `ma_don` (không phân biệt hoa/thường, ví dụ `pc1005`).
- **Output (thường):** đổi toàn bộ đơn có mã khớp đang ở trạng thái `"MOI"` sang `"HUY"`, đếm `k`; in `Đã hủy <k> đơn.`
- **Bẫy 3 (rỗng):** không có đơn khớp → in `Không tìm thấy đơn <MA_DON>.`
- **Bẫy 5 (nhập sai):**
  - `ma_don` sai dạng → in `Mã đơn không hợp lệ. Vui lòng nhập dạng PC + 4 chữ số (ví dụ: PC1001).`
  - `ma_don` đúng dạng nhưng không tồn tại trong danh sách → in `Không tìm thấy đơn <MA_DON>.`
  - `ma_don` tồn tại nhưng mọi đơn mã đó đều đã `"HUY"` → in `Đơn <MA_DON> đã ở trạng thái HUY.`

### Chức năng 4 — Dọn danh sách (Menu phụ)
- **Input:** lựa chọn thao tác (`1`, `2`, `3`).
- **Thao tác 1 — Bỏ đơn hủy (`compact` + `drop_cancelled`):**
  - **Output (thường):** bỏ tại chỗ mọi đơn `"HUY"`, giữ đúng thứ tự các đơn `"MOI"`; in `Đã bỏ <k> đơn hủy. Còn <n> đơn.`
  - **Bẫy 1 (giữ thứ tự):** hai con trỏ `read_idx`, `write_idx` cùng đi từ trái sang phải nên thứ tự tương đối của các đơn `"MOI"` được bảo toàn tuyệt đối.
  - **Bẫy 3 (rỗng / 1 đơn):** không lỗi; danh sách rỗng trả `k = 0, n = 0`; 1 đơn `"HUY"` trả `k = 1, n = 0`; 1 đơn `"MOI"` trả `k = 0, n = 1`.
  - **Bẫy 4 (200.000 đơn, bỏ 100.000 đơn hủy):** chạy một lượt $O(n)$, hoàn thành trong khoảng ~0,03 giây (dưới giới hạn 2 giây).
- **Thao tác 2 — Gộp đơn trùng liền nhau (`merge_duplicates`):**
  - **Output (thường):** giữ đơn đầu của mỗi nhóm liên tiếp có cùng mã đơn; in `Đã gộp <k> đơn trùng. Còn <n> đơn.`
  - **Bẫy 2 (chỉ gộp liền nhau):** chỉ so sánh `orders[read_idx][0]` với `orders[write_idx - 1][0]`. Chuỗi `A, B, A` có `B != A` và `A != B` nên không gộp gì (`k = 0`).
  - **Bẫy 3 (rỗng / 1 đơn):** `len(orders) <= 1` trả ngay `0`, không lỗi.
- **Thao tác 3 — Đảo thứ tự (`reverse_in_place`):**
  - **Output (thường):** đảo ngược danh sách tại chỗ bằng hai chỉ số `left_idx` và `right_idx`; in `Đã đảo thứ tự danh sách.`
  - **Bẫy 3 (rỗng / 1 đơn):** vòng lặp `left_idx < right_idx` không chạy, danh sách giữ nguyên, không lỗi.
- **Bẫy 5 (menu phụ sai):** nhập khác `1`, `2`, `3` → in `Thao tác không hợp lệ. Vui lòng chọn 1, 2 hoặc 3.`

### Chức năng 5 — Thoát & Menu chính sai
- **Input:** `5` → in `Tạm biệt!` và kết thúc chương trình sạch sẽ.
- **Bẫy 5 (menu chính sai):** nhập khác `1`–`5` → in `Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến 5.` và quay lại menu chính.

---

## 3. Luồng chương trình (Mã giả)

```text
KHỞI TẠO orders = make_orders()

LẶP VÔ HẠN:
    In menu chính (1..5)
    Đọc choice (nếu EOF / Ctrl+C thì in "Tạm biệt!" và THOÁT)

    NẾU choice == "1":
        In format_orders(orders)
    NGƯỢC LẠI NẾU choice == "2":
        Đọc ma_don
        NẾU không đúng dạng PC + 4 chữ số:
            In thông báo mã đơn không hợp lệ
            TIẾP TỤC vòng lặp
        Đọc so_tien
        Gọi (ok, thong_bao) = add_order(orders, ma_don, so_tien)
        In thong_bao
    NGƯỢC LẠI NẾU choice == "3":
        Đọc ma_don
        NẾU không đúng dạng PC + 4 chữ số:
            In thông báo mã đơn không hợp lệ
        NGƯỢC LẠI NẾU không có ma_don trong orders:
            In "Không tìm thấy đơn <MA_DON>."
        NGƯỢC LẠI:
            k = cancel_order(orders, ma_don)
            NẾU k == 0: In "Đơn <MA_DON> đã ở trạng thái HUY."
            NGƯỢC LẠI:  In "Đã hủy <k> đơn."
    NGƯỢC LẠI NẾU choice == "4":
        In menu phụ (1. Bỏ đơn hủy  2. Gộp đơn trùng liền nhau  3. Đảo thứ tự)
        Đọc sub_choice
        NẾU sub_choice == "1":
            k = drop_cancelled(orders)
            In "Đã bỏ <k> đơn hủy. Còn <len(orders)> đơn."
        NGƯỢC LẠI NẾU sub_choice == "2":
            k = merge_duplicates(orders)
            In "Đã gộp <k> đơn trùng. Còn <len(orders)> đơn."
        NGƯỢC LẠI NẾU sub_choice == "3":
            reverse_in_place(orders)
            In "Đã đảo thứ tự danh sách."
        NGƯỢC LẠI:
            In "Thao tác không hợp lệ. Vui lòng chọn 1, 2 hoặc 3."
    NGƯỢC LẠI NẾU choice == "5":
        In "Tạm biệt!"
        THOÁT vòng lặp
    NGƯỢC LẠI:
        In "Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến 5."
```

---

## 4. Chạy tay thuật toán `compact` trên 9 đơn mẫu

Ký hiệu ngắn gọn trong bảng: mỗi đơn chỉ ghi mã đơn, kèm dấu `*` cho đơn đang có trạng thái `HUY` (ví dụ `PC1002*`).
Thuật toán `compact(orders)` chỉ thực hiện phép gán `orders[write_idx] = orders[read_idx]` khi `write_idx != read_idx` để tránh tự gán dư thừa.

- **Trạng thái ban đầu:** `write_idx = 0`, `assign_count = 0`
- `orders = [PC1001, PC1002*, PC1003, PC1003, PC1003, PC1004*, PC1005, PC1005, PC1006]`

| Bước | `read_idx` | Phần tử đọc | Trạng thái | Hành động | `write_idx` sau bước | `orders` sau bước | Số lần gán tích lũy |
| :---: | :---: | :---: | :---: | :--- | :---: | :--- | :---: |
| 1 | 0 | `PC1001` | `MOI` | `write_idx == read_idx` (0 == 0), giữ nguyên vị trí, tăng `write_idx` | 1 | `[PC1001, PC1002*, PC1003, PC1003, PC1003, PC1004*, PC1005, PC1005, PC1006]` | 0 |
| 2 | 1 | `PC1002*` | `HUY` | Bỏ qua | 1 | `[PC1001, PC1002*, PC1003, PC1003, PC1003, PC1004*, PC1005, PC1005, PC1006]` | 0 |
| 3 | 2 | `PC1003` | `MOI` | Gán `orders[1] = orders[2]`, tăng `write_idx` | 2 | `[PC1001, PC1003, PC1003, PC1003, PC1003, PC1004*, PC1005, PC1005, PC1006]` | 1 |
| 4 | 3 | `PC1003` | `MOI` | Gán `orders[2] = orders[3]`, tăng `write_idx` | 3 | `[PC1001, PC1003, PC1003, PC1003, PC1003, PC1004*, PC1005, PC1005, PC1006]` | 2 |
| 5 | 4 | `PC1003` | `MOI` | Gán `orders[3] = orders[4]`, tăng `write_idx` | 4 | `[PC1001, PC1003, PC1003, PC1003, PC1003, PC1004*, PC1005, PC1005, PC1006]` | 3 |
| 6 | 5 | `PC1004*` | `HUY` | Bỏ qua | 4 | `[PC1001, PC1003, PC1003, PC1003, PC1003, PC1004*, PC1005, PC1005, PC1006]` | 3 |
| 7 | 6 | `PC1005` | `MOI` | Gán `orders[4] = orders[6]`, tăng `write_idx` | 5 | `[PC1001, PC1003, PC1003, PC1003, PC1005, PC1004*, PC1005, PC1005, PC1006]` | 4 |
| 8 | 7 | `PC1005` | `MOI` | Gán `orders[5] = orders[7]`, tăng `write_idx` | 6 | `[PC1001, PC1003, PC1003, PC1003, PC1005, PC1005, PC1005, PC1005, PC1006]` | 5 |
| 9 | 8 | `PC1006` | `MOI` | Gán `orders[6] = orders[8]`, tăng `write_idx` | 7 | `[PC1001, PC1003, PC1003, PC1003, PC1005, PC1005, PC1006, PC1005, PC1006]` | 6 |

- **Kết quả trả về của `compact(orders)`:** `(7, 6)` — gồm **7 đơn `MOI`** nằm gọn ở `orders[0:7]` theo đúng thứ tự nhận ban đầu, và tổng cộng **6 lần gán** (nếu không kiểm tra `write_idx != read_idx` thì thêm 1 lần tự gán ở bước 1 thành 7 lần gán).
- **Sau đó trong `drop_cancelled(orders)`:** thực hiện `del orders[7:]` một lần duy nhất để loại bỏ 2 phần tử thừa ở cuối (`orders[7:9]`), còn lại đúng 7 đơn `MOI`.

---

## 5. So sánh `remove` trong vòng lặp vs. Dồn tại chỗ (Two Pointers)

Giả sử danh sách có $n$ đơn, trong đó có $k$ đơn trạng thái `"HUY"` (trường hợp tiêu biểu trong Bẫy 4: $n = 200{,}000$, $k = 100{,}000$ đơn hủy xen kẽ hoặc nằm ở nửa đầu).

| Tiêu chí | Cách cũ: `remove` trong vòng lặp | Cách mới: Dồn tại chỗ (`compact` + `del orders[k:]`) |
| :--- | :--- | :--- |
| **Cơ chế** | Mỗi lần xóa 1 đơn hủy, tìm phần tử rồi dịch trái toàn bộ phần đứng sau nó đi 1 ô. | Duyệt 1 lượt với 2 chỉ số (`read_idx`, `write_idx`), chép thẳng mỗi đơn `"MOI"` đúng 1 lần vào vị trí đích; cuối vòng lặp cắt phần đuôi. |
| **Số phần tử bị dịch / ghi** | Nếu $k$ đơn hủy ở nửa đầu: mỗi lần dịch tối thiểu $n - k$ đến $n - 1$ phần tử → tổng khoảng $k \cdot (n - \frac{k}{2})$ lần dịch. Với $n = 200{,}000, k = 100{,}000$: **~15 tỷ phép dịch** (xen kẽ: **~10 tỷ phép dịch**). | Tối đa $n - k$ lần gán (mỗi đơn `"MOI"` ghi đúng 0 hoặc 1 lần). Với $n = 200{,}000, k = 100{,}000$: **tối đa 100.000 phép gán** (ít hơn ~100.000 lần). |
| **Độ phức tạp thời gian** | $O(n \cdot k)$, trường hợp xấu nhất $O(n^2)$ | **$O(n)$** (một lượt duy nhất) |
| **Độ phức tạp không gian phụ** | $O(1)$ | **$O(1)$** (xử lý tại chỗ, không tạo danh sách mới) |
| **Thời gian chạy thực tế (200.000 đơn)** | Treo hàng chục giây đến hàng phút | **~0,03 giây** (đo thực tế qua `kiem_tra.py`: `0.0261s`) |

### Vì sao `del orders[k:]` ở cuối chỉ chạy một lần là chấp nhận được?

1. **Không dịch chuyển bất kỳ phần tử nào:** Trong Python, `list` là mảng động liên tiếp trong bộ nhớ. Khi xóa ở giữa mảng (`remove`, `pop(i)`, `del orders[i]`), Python phải dịch toàn bộ các phần tử từ `i + 1` đến cuối mảng sang trái để lấp chỗ trống → tốn $O(n - i)$ cho **mỗi lần xóa**. Ngược lại, `orders[k:]` nằm hoàn toàn ở **phần đuôi** danh sách — không có phần tử nào đứng phía sau cần phải dịch chuyển.
2. **Chỉ cắt kích thước và giảm refcount một lần:** `del orders[k:]` chỉ giải phóng tham chiếu của $n - k$ phần tử cuối và cập nhật lại độ dài mảng từ $n$ xuống $k$ (và có thể thu gọn buffer nếu cần). Chi phí là $O(n - k) \le O(n)$ và chỉ chạy **đúng 1 lần** sau khi vòng lặp kết thúc.
3. **Không làm tăng độ phức tạp tổng thể:** Tổng độ phức tạp của `drop_cancelled` là $O(n) + O(n - k) = O(n)$ về thời gian và $O(1)$ về bộ nhớ phụ, đáp ứng trọn vẹn yêu cầu chạy tại chỗ trong một lượt trên hàng trăm nghìn đơn.
