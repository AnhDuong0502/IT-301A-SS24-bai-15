# Phản biện mã do AI viết: gộp danh sách khách của hai đại lý

## 1. Bộ dữ liệu thử

| STT | Dữ liệu | Kết quả đúng (dự đoán trước) | Kết quả mã AI | Lỗi nào lộ ra | Sau khi sửa |
|---|---|---|---|---|---|
| 1 | `first = [' kh11', 'KH07']`, `second = ['KH11 ', 'kh07']` | `merge = ['KH11', 'KH07']`, `shared = 2` | `merge = [' kh11', 'KH07', 'KH11 ', 'kh07']`, `shared = 0` | Lỗi 1 (không chuẩn hóa) | `merge = ['KH11', 'KH07']`, `shared = 2` |
| 2 | `first = ['KH07', 'KH07', 'KH11']`, `second = ['KH07', 'KH11']` | `merge = ['KH07', 'KH11']`, `shared = 2` | `merge = ['KH07', 'KH11']`, `shared = 3` | Lỗi 2 (đếm trùng mã chung) | `merge = ['KH07', 'KH11']`, `shared = 2` |
| 3 | `first = ['KH01', 'KH01', 'KH02']`, `second = ['KH03']` | `merge = ['KH01', 'KH02', 'KH03']`, `shared = 0` | `merge = ['KH01', 'KH02', 'KH03']`, `shared = 0` | Không lỗi (mã lặp không nằm ở `second`) | `merge = ['KH01', 'KH02', 'KH03']`, `shared = 0` |
| 4 | `first = [' kh05 ', 'KH05']`, `second = ['kh05', 'KH05']` | `merge = ['KH05']`, `shared = 1` | `merge = [' kh05 ', 'KH05', 'kh05']`, `shared = 1` | Lỗi 1 (cùng khách ra 3 dòng; `shared` chỉ vô tình bằng `1` vì `' kh05 '` không khớp) | `merge = ['KH05']`, `shared = 1` |
| 5 | `first = []`, `second = [' kh01 ']` | `merge = ['KH01']`, `shared = 0` | `merge = [' kh01 ']`, `shared = 0` | Lỗi 1 | `merge = ['KH01']`, `shared = 0` |
| 6 | `first = ['KH01', 'KH02']`, `second = ['kh03', 'KH04']` | `merge = ['KH01', 'KH02', 'KH03', 'KH04']`, `shared = 0` | `merge = ['KH01', 'KH02', 'kh03', 'KH04']`, `shared = 0` | Lỗi 1 | `merge = ['KH01', 'KH02', 'KH03', 'KH04']`, `shared = 0` |
| 7 | `first = ['kh07', 'KH07', 'KH11']`, `second = ['KH11', 'kh07', 'KH35']` | `merge = ['KH07', 'KH11', 'KH35']`, `shared = 2` | `merge = ['kh07', 'KH07', 'KH11', 'KH35']`, `shared = 2` | Lỗi 1 | `merge = ['KH07', 'KH11', 'KH35']`, `shared = 2` |

## 2. Phân tích từng lỗi

### Lỗi 1
- **Dòng lệnh gây lỗi:** trong `merge_guests` (`if code not in result: result.append(code)`) và `count_shared` (`if code in second:`).
- **Nguyên nhân:** so sánh trực tiếp chuỗi gốc, không gọi `.strip().upper()` nên coi `" kh11"`, `"KH11 "`, `"kh11"` là các khách khác nhau.
- **Dữ liệu ngắn nhất làm lộ lỗi:** `first = [' kh11']`, `second = ['KH11']` (trả `[' kh11', 'KH11']`, `shared = 0` thay vì `['KH11']`, `shared = 1`).

### Lỗi 2
- **Dòng lệnh gây lỗi:** trong `count_shared`:
  ```python
  for code in first:
      if code in second:
          count += 1
  ```
- **Nguyên nhân:** mỗi lần một mã trong `first` có mặt ở `second`, hàm đều cộng `1` mà không kiểm tra xem mã đó **đã được đếm trước đó chưa**.
- **Dữ liệu ngắn nhất làm lộ lỗi:** `first = ['KH07', 'KH07']`, `second = ['KH07']` (trả `2` thay vì `1`).

### Lỗi 3 (hiệu năng)
- **Dòng lệnh gây lỗi:** `if code not in result:` trong `merge_guests` và `if code in second:` trong `count_shared` (`result` và `second` đều là `list`).
- **Nguyên nhân:** toán tử `in` trên `list` thực hiện **tìm kiếm tuyến tính** $O(m)$, nằm bên trong vòng lặp $O(n)$ nên cả hai hàm thực chất có độ phức tạp **$O(n^2)$**, không phải $O(n)$. Ngoài ra `first + second` trong `merge_guests` còn cấp phát thêm một list trung gian kích thước `2n`.
- **Dữ liệu ngắn nhất làm lộ lỗi:** đo `n = 2.000, 4.000, 8.000` mã phân biệt mỗi danh sách — khi `n` gấp đôi, thời gian tăng khoảng **3,6–4,5 lần** (khớp quy luật $O(n^2)$).

## 3. Số đo timeit (phiên bản Python, máy đo: Python 3.14.7, Windows 11, Intel Core i5-12450H)

Mỗi danh sách gồm `n` mã phân biệt (`first = KH000000..KH{n-1}`, `second = KH{n//2}..KH{n+n//2-1}`).

| Số mã mỗi danh sách | Mã AI `merge` (ms) | Tỉ lệ `merge` | Mã AI `count` (ms) | Tỉ lệ `count` | Sau sửa `merge` (ms) | Tỉ lệ `merge` | Sau sửa `count` (ms) | Tỉ lệ `count` |
|---|---|---|---|---|---|---|---|---|
| `2.000` | `45.55` | — | `17.20` | — | `0.54` | — | `0.36` | — |
| `4.000` | `195.03` | `4.28×` | `69.97` | `4.07×` | `1.17` | `2.17×` | `0.83` | `2.33×` |
| `8.000` | `698.72` | `3.58×` | `315.62` | `4.51×` | `2.01` | `1.71×` | `1.66` | `1.99×` |
| `60.000` | `~39.300 ms` *(ước lượng ~39,30 s)* | — | `~17.750 ms` *(ước lượng ~17,75 s)* | — | **`18.96`** | `9.44×` *(so với 8k, tuyến tính ≈ 7,5×)* | **`18.10`** | `10.93×` *(so với 8k)* |

- Sau khi sửa bằng `set`, cả hai hàm với **`60.000` mã mỗi danh sách** chạy chỉ **`18.96 ms`** và **`18.10 ms`** (đạt yêu cầu `< 2 s`, nhanh hơn ước lượng mã AI khoảng **2.070×** ở `merge_guests` và **980×** ở `count_shared`).
- `py -m pytest -q`: **`3 passed in 0.01s`**.

## 4. Đánh giá lời giải thích của AI

1. **"Toán tử `in` của Python được tối ưu sẵn nên tra rất nhanh."** → **Sai ngữ cảnh / gây hiểu nhầm.** `in` chỉ tra trung bình $O(1)$ trên `set`/`dict` (bảng băm); trên `list`, dù viết bằng C thì vẫn là quét tuần tự $O(n)$.
2. **"Mỗi hàm chỉ có một vòng lặp, vì vậy độ phức tạp là O(n)."** → **Sai.** Độ phức tạp phụ thuộc vào tổng công việc bên trong vòng lặp; vì `in` trên `list` tốn $O(n)$, tổng chi phí là $O(n^2)$ (số đo thực tế tăng ~**4×** mỗi khi `n` tăng đôi).
3. **"Mã khách do hệ thống sinh nên luôn đúng định dạng, không cần xử lý thêm."** → **Sai so với yêu cầu nghiệp vụ.** Đề bài nêu rõ dữ liệu chép từ Excel, có thể dính khoảng trắng hai đầu và viết hoa/thường không đồng nhất.

**Vì sao cả 3 test ban đầu đều xanh?**
- `test_gop_co_ban` và `test_dem_khach_chung` chỉ dùng mảng rất nhỏ (3–4 phần tử) nên không lộ lỗi $O(n^2)$.
- Toàn bộ mã trong test đều viết hoa sạch sẽ, không có khoảng trắng nên không lộ Lỗi 1.
- Trong `test_dem_khach_chung`, `first` không có mã lặp (chỉ `test_gop_co_ban` lặp `KH07` nhưng lại không gọi `count_shared` trên đầu vào đó) nên không lộ Lỗi 2.

## 5. Nhật ký giữ – sửa – loại bỏ

| Phần mã | Giữ / Sửa / Bỏ | Lý do |
|---|---|---|
| Chữ ký hàm `merge_guests`, `count_shared`, `summary` và đoạn `__main__` | **Giữ** | Giữ nguyên giao diện và định dạng dòng tổng kết theo yêu cầu. |
| Hàm `summary(first, second)` | **Giữ** | Gọi đúng hai hàm nghiệp vụ và định dạng đúng chuỗi yêu cầu. |
| Chuẩn hóa mã bằng `.strip().upper()` (thêm hàm phụ `normalize_code`) | **Sửa (bổ sung)** | Khắc phục Lỗi 1 cho dữ liệu chép từ Excel. |
| Kiểm tra `code not in result` và ghép `first + second` trong `merge_guests` | **Bỏ → Sửa** | Dùng `seen = set()` và duyệt lần lượt `first`, `second` để đạt $O(n)$ và tránh tạo list trung gian. |
| Vòng lặp đếm trực tiếp `if code in second: count += 1` trong `count_shared` | **Sửa** | Dùng `second_set = {normalize_code(c) for c in second}` và `counted = set()` để đạt $O(n)$ và mỗi khách chung chỉ đếm đúng 1 lần (sửa Lỗi 2 & Lỗi 3). |
