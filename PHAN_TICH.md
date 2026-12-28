# Phân tích và thiết kế: thứ tự lên máy bay Vietjet

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem thứ tự lên máy bay** | `choice = "1"` (`str`) | Danh sách đánh số từ 1 theo thứ tự lên máy bay: `<stt>. <mã vé> \| <nhóm> \| ghế <ghế>` (không làm thay đổi danh sách gốc) | Nếu danh sách rỗng: `Không còn khách chờ` |
| **2. Check-in hành khách** | `choice = "2"` (`str`); `ticket` (`str`, dạng `VJ` + 4 số, không phân biệt hoa thường); `group` (`str`, `Hỗ trợ đặc biệt` / `SkyBoss` / `Thường`, không phân biệt hoa thường); `seat` (`str`, hàng `1`-`40` + chữ `A`-`F`, không phân biệt hoa thường) | `Đã check-in <MÃ VÉ>` (lưu dữ liệu đã chuẩn hóa hoa/thường vào danh sách chờ) | - Sai mã vé: `Lỗi: Mã vé phải có dạng VJ và 4 chữ số`<br>- Trùng mã vé: `Lỗi: Hành khách đã check-in: <MÃ VÉ>`<br>- Sai nhóm: `Lỗi: Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường`<br>- Sai ghế: `Lỗi: Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F`<br>- Trùng ghế: `Lỗi: Ghế <GHẾ> đã có người` |
| **3. Mời khách lên máy bay** | `choice = "3"` (`str`); `k_text` (`str` biểu diễn số nguyên `k` với `1 <= k <= n`) | `Mời lên máy bay: <mã 1>, <mã 2>, ...` (xóa `k` khách đầu theo thứ tự lên máy bay khỏi danh sách chờ) | - Danh sách rỗng: `Không còn khách chờ`<br>- `k <= 0`, `k > n`, hoặc không phải số nguyên: `Lỗi: Số khách phải từ 1 đến <n>` |
| **4. Thoát** | `choice = "4"` (`str`) | `Còn <n> khách chờ. Tạm biệt!` và kết thúc chương trình | (Không có) |
| **Lựa chọn menu khác** | `choice` khác `"1"`..`"4"` (`str`) | (Không có) | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình

1. Khởi tạo danh sách hành khách `passengers = make_passengers()` (6 khách mẫu theo thứ tự check-in).
2. Lặp vô hạn:
   - In menu chính bằng `show_menu()`.
   - Đọc `choice = input("Chọn chức năng (1-4): ").strip()`.
   - Nếu `choice == "1"`:
     - Nếu `passengers` rỗng, in `Không còn khách chờ`.
     - Ngược lại, gọi `boarding_order(passengers)` để nhận bản sao đã sắp xếp và in từng dòng.
   - Nếu `choice == "2"`:
     - Nhập `ticket`, `group`, `seat`.
     - Trong khối `try ... except ValueError`, gọi `check_in(passengers, ticket, group, seat)`. Hợp lệ thì in `Đã check-in <mã>`, có lỗi thì in `Lỗi: <thông báo>` và quay lại menu.
   - Nếu `choice == "3"`:
     - Nếu `passengers` rỗng, in `Không còn khách chờ`.
     - Ngược lại, nhập `k_text`. Trong `try ... except ValueError`, gọi `board(passengers, k_text)`. Hợp lệ thì in `Mời lên máy bay: ...`, có lỗi thì in `Lỗi: <thông báo>`.
   - Nếu `choice == "4"`:
     - In `Còn <n> khách chờ. Tạm biệt!` và thoát vòng lặp.
   - Trường hợp khác:
     - In `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.`.

## 3. Khóa so sánh ba tiêu chí

Mỗi hành khách `[mã_vé, nhóm, ghế]` được ánh xạ sang một bộ 3 giá trị (tuple) so sánh tăng dần:

```text
key(khách) = (group_rank(nhóm), -hàng, chữ_ghế)
```

- **Tiêu chí 1 — Nhóm (`group_rank`)**: `"Hỗ trợ đặc biệt"` = `0`, `"SkyBoss"` = `1`, `"Thường"` = `2`. Giá trị nhỏ hơn đứng trước nên ưu tiên đúng thứ tự nhóm.
- **Tiêu chí 2 — Hàng ghế (`-hàng`)**: Yêu cầu hàng **lớn** (cuối máy bay) lên trước. Bằng cách đổi dấu thành `-hàng` (ví dụ hàng `31` thành `-31`, hàng `12` thành `-12`), phép so sánh nhỏ hơn (`-31 < -12`) tự động đưa hàng lớn lên trước mà vẫn giữ nguyên chiều so sánh tăng dần của tuple.
- **Tiêu chí 3 — Chữ ghế (`chữ_ghế`)**: Ký tự `'A'`..`'F'` đã chuẩn hóa viết hoa, so sánh tăng dần theo bảng mã ASCII (`'A' < 'B' < ... < 'F'`).

## 4. Insertion sort: giải thuật, lưu đồ, chạy tay

### Giải thuật

1. Tạo bản sao `ordered = [p[:] for p in passengers]` để không làm thay đổi danh sách check-in gốc.
2. Duyệt `i` từ `1` đến `len(ordered) - 1`:
   - Lưu phần tử đang xét `current = ordered[i]` và khóa `current_key = _boarding_key(current)`.
   - Đặt `pos = i - 1`.
   - Trong khi `pos >= 0` và `_boarding_key(ordered[pos]) > current_key`:
     - Dịch phải: `ordered[pos + 1] = ordered[pos]`.
     - Giảm `pos = pos - 1`.
   - Chèn `ordered[pos + 1] = current`.
3. Trả về `ordered`.

### Lưu đồ

```mermaid
flowchart TD
    A["Bắt đầu: sao chép passengers -> ordered"] --> B["i = 1"]
    B --> C{"i < len(ordered)?"}
    C -- "Sai" --> D["Trả về ordered"]
    C -- "Đúng" --> E["current = ordered[i], pos = i - 1"]
    E --> F{"pos >= 0 và key(ordered[pos]) > key(current)?"}
    F -- "Đúng" --> G["ordered[pos + 1] = ordered[pos]; pos = pos - 1"]
    G --> F
    F -- "Sai" --> H["ordered[pos + 1] = current; i = i + 1"]
    H --> C
```

### Chạy tay trên 6 khách mẫu

Danh sách ban đầu (`make_passengers()`):

- `VJ1001` (`Thường`, `12C`) -> khóa `(2, -12, 'C')`
- `VJ1002` (`SkyBoss`, `2A`) -> khóa `(1, -2, 'A')`
- `VJ1003` (`Thường`, `31F`) -> khóa `(2, -31, 'F')`
- `VJ1004` (`Hỗ trợ đặc biệt`, `18B`) -> khóa `(0, -18, 'B')`
- `VJ1005` (`Thường`, `31A`) -> khóa `(2, -31, 'A')`
- `VJ1006` (`SkyBoss`, `1C`) -> khóa `(1, -1, 'C')`

Các bước Insertion sort:

1. **i = 1 (`VJ1002`, khóa `(1, -2, 'A')`)**: So với `VJ1001` `(2, -12, 'C')` -> nhỏ hơn, dịch `VJ1001` sang phải, chèn `VJ1002` vào vị trí 0.
   - Kết quả: `[VJ1002, VJ1001, VJ1003, VJ1004, VJ1005, VJ1006]`
2. **i = 2 (`VJ1003`, khóa `(2, -31, 'F')`)**: So với `VJ1001` `(2, -12, 'C')` -> nhỏ hơn (`-31 < -12`), dịch `VJ1001`; so với `VJ1002` `(1, -2, 'A')` -> lớn hơn, dừng và chèn vào vị trí 1.
   - Kết quả: `[VJ1002, VJ1003, VJ1001, VJ1004, VJ1005, VJ1006]`
3. **i = 3 (`VJ1004`, khóa `(0, -18, 'B')`)**: Nhỏ hơn cả `VJ1001`, `VJ1003`, `VJ1002` -> dịch cả 3 sang phải, chèn `VJ1004` vào vị trí 0.
   - Kết quả: `[VJ1004, VJ1002, VJ1003, VJ1001, VJ1005, VJ1006]`
4. **i = 4 (`VJ1005`, khóa `(2, -31, 'A')`)**: Nhỏ hơn `VJ1001` `(2, -12, 'C')` và `VJ1003` `(2, -31, 'F')` (vì `'A' < 'F'`), lớn hơn `VJ1002` `(1, -2, 'A')` -> chèn vào vị trí 2.
   - Kết quả: `[VJ1004, VJ1002, VJ1005, VJ1003, VJ1001, VJ1006]`
5. **i = 5 (`VJ1006`, khóa `(1, -1, 'C')`)**: Nhỏ hơn `VJ1001`, `VJ1003`, `VJ1005` (đều nhóm `2`), lớn hơn `VJ1002` `(1, -2, 'A')` (vì `-1 > -2`) -> chèn vào vị trí 2.
   - Kết quả cuối: `[VJ1004, VJ1002, VJ1006, VJ1005, VJ1003, VJ1001]`
