"""Module quản lý quầy thuốc Nhà thuốc Long Châu theo mô hình mảng động.

Cung cấp lớp DrugArray tự cài đặt vùng lưu trữ cố định (gấp đôi khi đầy)
và các hàm nghiệp vụ thuần (không gọi input(), print()).
"""

import re

# Biểu thức chính quy kiểm tra định dạng mã thuốc: LC + 3 chữ số (vd: LC101)
DRUG_CODE_PATTERN = re.compile(r"^LC\d{3}$")

# Thông báo lỗi chuẩn dùng chung giữa nghiệp vụ, giao diện và kiểm thử
MSG_INVALID_CODE = (
    "Mã thuốc không hợp lệ (định dạng đúng: LC + 3 chữ số, ví dụ LC101)."
)
MSG_INVALID_QUANTITY = "Số hộp phải là số nguyên dương lớn hơn 0."
MSG_EMPTY_NAME = "Tên thuốc không được để trống khi thêm mã mới."
MSG_INVALID_MENU = "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."


class DrugArray:
    """Mảng động lưu danh sách thuốc dạng [mã_thuốc, tên_thuốc, số_hộp].

    Vùng lưu trữ nội bộ `_data` có dung lượng cố định và chỉ thao tác qua chỉ số
    (không dùng list.append hay list.insert trên `_data`). Khi đầy sẽ tạo vùng
    mới gấp đôi dung lượng và sao chép từng phần tử sang.
    """

    def __init__(self, initial_capacity: int = 1) -> None:
        """Khởi tạo mảng động với dung lượng ban đầu (mặc định là 1)."""
        if initial_capacity < 1:
            raise ValueError("Dung lượng ban đầu phải lớn hơn hoặc bằng 1.")
        self._capacity = initial_capacity
        self._size = 0
        self._data = [None] * self._capacity
        self.copies = 0
        self.checks = 0

    # --- Các phương thức có sẵn ---

    def size(self) -> int:
        """Trả về số lượng thuốc hiện đang lưu trên quầy."""
        return self._size

    def capacity(self) -> int:
        """Trả về tổng số ô đang được cấp phát trong vùng lưu trữ."""
        return self._capacity

    def get(self, index: int) -> list:
        """Trả về phần tử thuốc tại vị trí chỉ số `index` (0 <= index < size)."""
        if index < 0 or index >= self._size:
            raise IndexError(f"Chỉ số ngoài phạm vi: {index}")
        return self._data[index]

    def __len__(self) -> int:
        """Hỗ trợ hàm len() trả về số lượng thuốc hiện có."""
        return self._size

    # --- Các phương thức mảng động tự cài đặt ---

    def _resize(self, new_capacity: int) -> None:
        """Tạo vùng lưu trữ mới có `new_capacity` ô và chép dữ liệu cũ sang."""
        new_data = [None] * new_capacity
        for index in range(self._size):
            new_data[index] = self._data[index]
            self.copies += 1
        self._data = new_data
        self._capacity = new_capacity

    def append(self, drug: list) -> None:
        """Thêm một thuốc vào cuối mảng; gấp đôi vùng lưu trữ nếu đã đầy."""
        if self._size == self._capacity:
            self._resize(self._capacity * 2)
        self._data[self._size] = drug
        self._size += 1

    def find(self, code: str) -> int:
        """Tìm thuốc theo mã (không phân biệt hoa/thường), trả về chỉ số hoặc -1.

        Cập nhật `self.checks` bằng số lần so sánh mã thực hiện trong lần tìm này.
        """
        target_code = code.strip().upper()
        self.checks = 0
        for index in range(self._size):
            self.checks += 1
            if self._data[index][0] == target_code:
                return index
        return -1

    def items(self) -> list:
        """Trả về danh sách chứa đúng `size` thuốc đang lưu (bỏ qua ô None)."""
        result = [None] * self._size
        for index in range(self._size):
            result[index] = self._data[index]
        return result


# --- Dữ liệu mẫu (Có sẵn) ---


def make_shelf() -> DrugArray:
    """Tạo quầy thuốc mẫu với 3 thuốc LC101, LC102, LC103 (3/4 ô, 0 lần chép)."""
    shelf = DrugArray()
    shelf.append(["LC101", "Panadol Extra", 24])
    shelf.append(["LC102", "Berberin", 15])
    shelf.append(["LC103", "Vitamin C 500mg", 40])
    # Đặt lại bộ đếm về 0 cho phiên làm việc ban đầu của dược sĩ
    shelf.copies = 0
    shelf.checks = 0
    return shelf


# --- Các hàm kiểm tra dữ liệu đầu vào ---


def normalize_code(raw_code: str) -> str | None:
    """Chuẩn hóa mã thuốc (bỏ khoảng trắng, viết hoa) và kiểm tra định dạng.

    Trả về mã chuẩn (vd: 'LC101') nếu hợp lệ, ngược lại trả về None.
    """
    if not isinstance(raw_code, str):
        return None
    cleaned_code = raw_code.strip().upper()
    if not DRUG_CODE_PATTERN.match(cleaned_code):
        return None
    return cleaned_code


def parse_positive_int(raw_quantity) -> int | None:
    """Chuyển đổi và kiểm tra số hộp là số nguyên dương (> 0).

    Trả về số nguyên dương nếu hợp lệ, ngược lại trả về None.
    """
    if isinstance(raw_quantity, bool):
        return None
    if isinstance(raw_quantity, int):
        return raw_quantity if raw_quantity > 0 else None
    if isinstance(raw_quantity, str):
        stripped = raw_quantity.strip()
        if not stripped:
            return None
        try:
            value = int(stripped)
        except ValueError:
            return None
        return value if value > 0 else None
    return None


# --- Các hàm nghiệp vụ (không gọi input(), print()) ---


def format_shelf(shelf: DrugArray) -> str:
    """Chức năng 1 — Định dạng danh sách thuốc trên quầy và thống kê bộ nhớ.

    Mỗi thuốc hiển thị một dòng dạng:
        `<stt>. <mã> | <tên> | <số_hộp> hộp`
    Dòng cuối luôn là:
        `Đang lưu <size>/<capacity> ô, đã chép <copies> lần`
    """
    lines = []
    drug_list = shelf.items()
    if len(drug_list) == 0:
        lines.append("Quầy thuốc hiện đang trống.")
    else:
        for position, drug in enumerate(drug_list, start=1):
            code, name, quantity = drug
            lines.append(f"{position}. {code} | {name} | {quantity} hộp")
    lines.append(
        f"Đang lưu {shelf.size()}/{shelf.capacity()} ô, đã chép {shelf.copies} lần"
    )
    return "\n".join(lines)


def import_drug(
    shelf: DrugArray, raw_code: str, raw_name: str, raw_quantity
) -> tuple[bool, str]:
    """Chức năng 2 — Nhập thuốc vào quầy.

    Quy tắc kiểm tra và thông báo:
    - Mã thuốc sai dạng:
        `Mã thuốc không hợp lệ (định dạng đúng: LC + 3 chữ số, ví dụ LC101).`
    - Số hộp không phải số nguyên dương:
        `Số hộp phải là số nguyên dương lớn hơn 0.`
    - Mã đã có trên quầy (cho phép tên trống): cộng dồn số hộp và trả về:
        `Đã cộng thêm <mã>: còn <n> hộp.`
    - Mã mới nhưng tên trống:
        `Tên thuốc không được để trống khi thêm mã mới.`
    - Mã mới hợp lệ: thêm vào cuối mảng và trả về:
        `Đã thêm mới <mã>: còn <n> hộp.`
    """
    code = normalize_code(raw_code)
    if code is None:
        return False, MSG_INVALID_CODE

    quantity = parse_positive_int(raw_quantity)
    if quantity is None:
        return False, MSG_INVALID_QUANTITY

    found_index = shelf.find(code)
    if found_index != -1:
        drug = shelf.get(found_index)
        drug[2] += quantity
        return True, f"Đã cộng thêm {code}: còn {drug[2]} hộp."

    cleaned_name = raw_name.strip() if isinstance(raw_name, str) else ""
    if not cleaned_name:
        return False, MSG_EMPTY_NAME

    shelf.append([code, cleaned_name, quantity])
    return True, f"Đã thêm mới {code}: còn {quantity} hộp."


def lookup_drug(shelf: DrugArray, raw_code: str) -> tuple[bool, str]:
    """Chức năng 3 — Tra cứu thuốc theo mã.

    Quy tắc kiểm tra và thông báo:
    - Mã thuốc sai dạng:
        `Mã thuốc không hợp lệ (định dạng đúng: LC + 3 chữ số, ví dụ LC101).`
    - Tìm thấy tại chỉ số `i` sau `k` lần so sánh:
        `Vị trí <i>: <tên>, còn <n> hộp (so sánh <k> mã).`
    - Không tìm thấy sau `k` lần so sánh:
        `Không có thuốc này (so sánh <k> mã).`
    """
    code = normalize_code(raw_code)
    if code is None:
        return False, MSG_INVALID_CODE

    found_index = shelf.find(code)
    comparisons = shelf.checks
    if found_index == -1:
        return False, f"Không có thuốc này (so sánh {comparisons} mã)."

    _, name, quantity = shelf.get(found_index)
    return (
        True,
        f"Vị trí {found_index}: {name}, còn {quantity} hộp (so sánh {comparisons} mã).",
    )


def sell_drug(shelf: DrugArray, raw_code: str, raw_quantity) -> tuple[bool, str]:
    """Chức năng 4 — Bán thuốc theo mã và số lượng hộp.

    Quy tắc kiểm tra và thông báo:
    - Mã thuốc sai dạng:
        `Mã thuốc không hợp lệ (định dạng đúng: LC + 3 chữ số, ví dụ LC101).`
    - Số hộp không phải số nguyên dương:
        `Số hộp phải là số nguyên dương lớn hơn 0.`
    - Mã thuốc không có trên quầy:
        `Không có thuốc mã <mã> trên quầy.`
    - Bán quá số hộp hiện có:
        `Không đủ thuốc để bán: <mã> chỉ còn <n> hộp.`
    - Bán thành công:
        `Đã bán <k> hộp <mã>: còn <n> hộp.`
    """
    code = normalize_code(raw_code)
    if code is None:
        return False, MSG_INVALID_CODE

    quantity = parse_positive_int(raw_quantity)
    if quantity is None:
        return False, MSG_INVALID_QUANTITY

    found_index = shelf.find(code)
    if found_index == -1:
        return False, f"Không có thuốc mã {code} trên quầy."

    drug = shelf.get(found_index)
    current_stock = drug[2]
    if quantity > current_stock:
        return (
            False,
            f"Không đủ thuốc để bán: {code} chỉ còn {current_stock} hộp.",
        )

    drug[2] = current_stock - quantity
    return True, f"Đã bán {quantity} hộp {code}: còn {drug[2]} hộp."
