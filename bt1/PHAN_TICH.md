# Phân tích & Thiết kế — Long Chau Counter CLI

Tài liệu này trình bày phân tích yêu cầu, thiết kế dữ liệu/luồng xử lý và đánh giá độ phức tạp cho module quản lý quầy thuốc **Nhà thuốc Long Châu** xây dựng trên mô hình mảng động `DrugArray`.

---

## 1. Cấu trúc dữ liệu & Nguyên tắc tổ chức

- Mỗi thuốc trên quầy được biểu diễn bằng một danh sách 3 phần tử: `[mã_thuốc, tên_thuốc, số_hộp]` (ví dụ: `["LC101", "Panadol Extra", 24]`).
- Lớp `DrugArray` ([quay_thuoc.py](file:///d:/Tài%20liệu/dữ%20liệu%20&%20giải%20thuật/buổi%207/bt1/quay_thuoc.py)):
  - `_data = [None] * _capacity`: vùng lưu trữ có số ô cố định, chỉ đọc/ghi bằng chỉ số (`_data[i]`), **không** dùng `append` hay `insert` trên `_data`.
  - `_capacity`: tổng số ô đã cấp phát (ban đầu là `1`, khi đầy gấp đôi lên `2 * _capacity`).
  - `_size`: số thuốc thực tế đang lưu (`0 <= _size <= _capacity`).
  - `copies`: bộ đếm tích lũy số phần tử đã phải sao chép sang vùng mới mỗi lần đổi vùng.
  - `checks`: bộ đếm số lần so sánh mã trong lần gọi `find(code)` gần nhất.
- Tách bạch tầng nghiệp vụ và tầng giao diện:
  - `quay_thuoc.py`: chỉ chứa cấu trúc dữ liệu và hàm nghiệp vụ thuần, trả về kết quả/thông báo, không gọi `input()` hay `print()`.
  - `main.py`: quản lý vòng lặp menu, đọc bàn phím, gọi hàm nghiệp vụ và in kết quả.

---

## 2. Input / Output của từng chức năng (Trường hợp thường & Các bẫy)

### Chức năng 1 — Xem quầy thuốc (`format_shelf`)
- **Input:** Quầy thuốc `shelf: DrugArray`.
- **Output (trường hợp thường):**
  - Danh sách từng thuốc theo định dạng `<stt>. <mã> | <tên> | <số_hộp> hộp` (đánh số từ 1).
  - Dòng cuối cùng: `Đang lưu <size>/<capacity> ô, đã chép <copies> lần`.
  - Nếu quầy trống (`size == 0`): in `Quầy thuốc hiện đang trống.` rồi dòng thống kê ô và số lần chép.
- **Xử lý Bẫy 1 (Ô trống không phải thuốc):**
  - Khi quầy có 5 thuốc nhưng vùng lưu trữ có 8 ô (3 ô cuối chứa `None`), `items()` chỉ duyệt `0 .. size - 1` và trả đúng 5 thuốc. Không in hay xử lý các ô `None`.

### Chức năng 2 — Nhập thuốc (`import_drug`)
- **Input:** `mã thuốc` (chuỗi), `tên thuốc` (chuỗi), `số hộp` (chuỗi hoặc số).
- **Output (trường hợp thường):**
  - Mã thuốc được chuẩn hóa bỏ khoảng trắng đầu/cuối và viết hoa (vd: `lc102` -> `LC102`).
  - Nếu **mã đã có trên quầy** (cho phép tên thuốc để trống): cộng dồn số hộp vào phần tử hiện có và trả về:
    `Đã cộng thêm <mã>: còn <n> hộp.`
  - Nếu **mã chưa có trên quầy** và tên không trống: gọi `shelf.append([mã, tên, số_hộp])` (tự động gấp đôi vùng nhớ nếu `_size == _capacity`) và trả về:
    `Đã thêm mới <mã>: còn <n> hộp.`
- **Xử lý Bẫy 2 (Gấp đôi đúng lúc):**
  - Chỉ cấp phát lại và chép khi `_size == _capacity` ngay trước khi ghi phần tử mới.
- **Xử lý Bẫy 3 (Dữ liệu sai — giữ nguyên trạng thái quầy):**
  - Mã không khớp định dạng `LC` + 3 chữ số (vd: `""`, `"AB101"`, `"LC12"`, `"LC10A"`):
    `Mã thuốc không hợp lệ (định dạng đúng: LC + 3 chữ số, ví dụ LC101).`
  - Số hộp không phải số nguyên dương (vd: `"0"`, `"-5"`, `"3.5"`, `"abc"`, `""`):
    `Số hộp phải là số nguyên dương lớn hơn 0.`
  - Mã mới nhưng tên trống hoặc toàn khoảng trắng:
    `Tên thuốc không được để trống khi thêm mã mới.`

### Chức năng 3 — Tra cứu thuốc (`lookup_drug`)
- **Input:** `mã thuốc` (chuỗi).
- **Output (trường hợp thường):**
  - Tìm thấy tại chỉ số mảng `i` (0-based) sau `k` lần so sánh:
    `Vị trí <i>: <tên>, còn <n> hộp (so sánh <k> mã).`
  - Không tìm thấy sau `k` lần so sánh (`k = size`):
    `Không có thuốc này (so sánh <k> mã).`
- **Xử lý Bẫy 3 (Dữ liệu sai):**
  - Mã sai dạng -> `Mã thuốc không hợp lệ (định dạng đúng: LC + 3 chữ số, ví dụ LC101).` (quầy giữ nguyên).

### Chức năng 4 — Bán thuốc (`sell_drug`)
- **Input:** `mã thuốc` (chuỗi), `số hộp` (chuỗi hoặc số).
- **Output (trường hợp thường):**
  - Nếu mã có trên quầy và `0 < số_hộp <= tồn_kho`: trừ tồn kho và trả về:
    `Đã bán <k> hộp <mã>: còn <n> hộp.`
- **Xử lý Bẫy 3 (Dữ liệu sai — giữ nguyên trạng thái quầy):**
  - Mã sai dạng -> `Mã thuốc không hợp lệ (định dạng đúng: LC + 3 chữ số, ví dụ LC101).`
  - Số hộp không phải số nguyên dương -> `Số hộp phải là số nguyên dương lớn hơn 0.`
  - Mã không tồn tại trên quầy -> `Không có thuốc mã <mã> trên quầy.`
  - Số hộp cần bán lớn hơn tồn kho hiện có -> `Không đủ thuốc để bán: <mã> chỉ còn <n> hộp.`

### Chức năng 5 — Thoát & Bẫy 4 (Menu sai)
- **Input:** Lựa chọn menu từ người dùng (`1` đến `5`).
- **Output:**
  - Chọn `5`: in `Đã thoát chương trình. Hẹn gặp lại!` và kết thúc vòng lặp an toàn.
  - **Bẫy 4 (Menu sai):** Nhập ngoài khoảng `1..5` (vd: `0`, `6`, `-1`, `abc`, rỗng) -> in đúng:
    `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`
    rồi hiển thị lại menu, không dừng chương trình vì lỗi.

---

## 3. Luồng chương trình (Mã giả)

### 3.1. Luồng các thao tác cốt lõi của `DrugArray`

```text
THỦ TỤC _resize(new_capacity):
    new_data ← mảng mới kích thước new_capacity chứa toàn None
    VỚI i từ 0 đến _size - 1:
        new_data[i] ← _data[i]
        copies ← copies + 1
    _data ← new_data
    _capacity ← new_capacity

THỦ TỤC append(drug):
    NẾU _size == _capacity:
        _resize(_capacity * 2)
    _data[_size] ← drug
    _size ← _size + 1

HÀM find(code):
    target ← chuẩn_hóa_chữ_hoa(code)
    checks ← 0
    VỚI i từ 0 đến _size - 1:
        checks ← checks + 1
        NẾU _data[i][0] == target:
            TRẢ VỀ i
    TRẢ VỀ -1

HÀM items():
    result ← mảng kích thước _size
    VỚI i từ 0 đến _size - 1:
        result[i] ← _data[i]
    TRẢ VỀ result
```

### 3.2. Luồng vòng lặp CLI trong `main.py`

```text
BẮT ĐẦU:
    shelf ← make_shelf()   // 3 thuốc LC101, LC102, LC103; 3/4 ô; copies = 0
    LẶP VÔ HẠN:
        In menu 1..5
        choice ← đọc lựa chọn người dùng (an toàn với EOF / Ctrl+C)
        NẾU choice == "1":
            In format_shelf(shelf)
        NGƯỢC LẠI NẾU choice == "2":
            Đọc mã, tên, số hộp
            (_, msg) ← import_drug(shelf, mã, tên, số hộp)
            In msg
        NGƯỢC LẠI NẾU choice == "3":
            Đọc mã
            (_, msg) ← lookup_drug(shelf, mã)
            In msg
        NGƯỢC LẠI NẾU choice == "4":
            Đọc mã, số hộp
            (_, msg) ← sell_drug(shelf, mã, số hộp)
            In msg
        NGƯỢC LẠI NẾU choice == "5":
            In "Đã thoát chương trình. Hẹn gặp lại!"
            THOÁT VÒNG LẶP
        NGƯỢC LẠI:
            In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
KẾT THÚC
```

---

## 4. Phân tích mở rộng mảng động từ 1 đến 9 thuốc

Khởi tạo quầy trống: `size = 0`, `capacity = 1`, `copies = 0`.

### 4.1. Bảng theo dõi `size`, `capacity`, `copies`

| Lần thêm | Đổi vùng lưu trữ? | Số phần tử chép ở bước này | `size` sau thêm | `capacity` sau thêm | `copies` tích lũy |
| :---: | :---: | :---: | :---: | :---: | :---: |
| Khởi tạo | — | 0 | 0 | 1 | 0 |
| 1 | Không (`0 < 1`) | 0 | 1 | 1 | 0 |
| 2 | Có (`1 == 1`: `1 -> 2`) | 1 | 2 | 2 | 1 |
| 3 | Có (`2 == 2`: `2 -> 4`) | 2 | 3 | 4 | 3 (`1 + 2`) |
| 4 | Không (`3 < 4`) | 0 | 4 | 4 | 3 |
| 5 | Có (`4 == 4`: `4 -> 8`) | 4 | 5 | 8 | 7 (`1 + 2 + 4`) |
| 6 | Không (`5 < 8`) | 0 | 6 | 8 | 7 |
| 7 | Không (`6 < 8`) | 0 | 7 | 8 | 7 |
| 8 | Không (`7 < 8`) | 0 | 8 | 8 | 7 |
| 9 | Có (`8 == 8`: `8 -> 16`) | 8 | 9 | 16 | **15** (`1 + 2 + 4 + 8`) |

Sau 9 lần thêm: `size = 9`, `capacity = 16`, và `copies = 1 + 2 + 4 + 8 = 15`.

### 4.2. Tổng số lần chép khi thêm $n$ thuốc & Lý do `append` nhanh tính trung bình

- Khi thêm lần lượt $n$ thuốc ($n \ge 1$) vào mảng ban đầu có `capacity = 1`, mảng chỉ đổi vùng tại các thời điểm `size` đạt các lũy thừa của $2$: $1, 2, 4, \dots, 2^{m-1}$, với $2^{m-1} < n \le 2^m$.
- Tổng số lần sao chép là tổng cấp số nhân:
  $$\text{copies}(n) = 1 + 2 + 4 + \dots + 2^{m-1} = 2^m - 1$$
- Vì $2^{m-1} < n \Rightarrow 2^m < 2n$, nên tổng số lần chép luôn thỏa:
  $$n - 1 \le \text{copies}(n) < 2n$$
  (tức là khoảng **dưới $2n$** lần chép cho toàn bộ $n$ lần thêm).
- **Vì sao thêm vào cuối vẫn nhanh tính trung bình (phân tích khấu hao — amortized analysis):**
  - Tổng công cho $n$ lần `append` gồm $n$ phép gán phần tử mới vào cuối mảng và tối đa $2n - 1$ phép sao chép khi đổi vùng, tức tổng cộng nhỏ hơn $3n$ thao tác cơ bản.
  - Chia đều cho $n$ lần thêm, chi phí trung bình mỗi lần `append` chỉ khoảng **$< 3$ thao tác**, là hằng số độc lập với $n$ (**$O(1)$ khấu hao**).
  - Về mặt trực giác: tuy một bước đổi vùng ở kích thước $k$ tốn $k$ phép chép, nhưng ngay sau đó mảng có thêm $k$ ô trống để $k$ lần thêm kế tiếp đều chỉ tốn đúng $1$ phép gán (không chép). Chi phí chép được "san đều" (khấu hao) cho các lần thêm rẻ tiền đó.

---

## 5. Phân tích `find` và độ phức tạp Big-O

### 5.1. Số lần so sánh của `find` (với quầy có $n$ thuốc)

`find(code)` duyệt tuyến tính từ chỉ số `0` đến `n - 1`:

| Trường hợp | Vị trí trả về | Số lần so sánh (`checks`) |
| :--- | :---: | :---: |
| Mã nằm ở **đầu** danh sách | `0` | $1$ |
| Mã nằm ở **cuối** danh sách | `n - 1` | $n$ |
| Mã **không có** trên quầy | `-1` | $n$ |

### 5.2. Bảng độ phức tạp Big-O

| Thao tác | Trường hợp | Thời gian (Time) | Bộ nhớ phụ (Space) | Giải thích ngắn gọn |
| :--- | :--- | :---: | :---: | :--- |
| `append` | Không đổi vùng (`size < capacity`) | $O(1)$ | $O(1)$ | Gán trực tiếp vào `_data[_size]` và tăng `_size`. |
| `append` | Đổi vùng (`size == capacity`) | $O(n)$ | $O(n)$ | Cấp phát mảng mới kích thước $2n$ và chép toàn bộ $n$ phần tử cũ sang. |
| `append` | Trung bình / Khấu hao (chuỗi $n$ lần) | $O(1)$ amortized | $O(1)$ trung bình | Tổng số lần chép $< 2n$, chia đều cho $n$ lần thêm là hằng số. |
| `find` | Tốt nhất (ở đầu) | $O(1)$ | $O(1)$ | Khớp ngay ở chỉ số `0` sau 1 lần so sánh. |
| `find` | Trung bình & Xấu nhất (ở cuối / không có) | $O(n)$ | $O(1)$ | Duyệt tuyến tính tối đa qua toàn bộ $n$ phần tử. |
| `items` | Mọi trường hợp | $O(n)$ | $O(n)$ | Tạo danh sách mới kích thước $n$ và chép từng phần tử `0..n-1` (bỏ qua ô `None`). |
