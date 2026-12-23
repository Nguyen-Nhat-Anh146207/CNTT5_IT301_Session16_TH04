# Phân tích và thiết kế: thứ tự lên máy bay Vietjet

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem thứ tự lên máy bay | Chọn `"1"` (`str`) | In từng dòng `<stt>. <mã vé> \| <nhóm> \| ghế <ghế>` theo thứ tự ưu tiên; không sửa `passengers` | Không còn ai chờ: `Không còn khách chờ` |
| 2. Check-in hành khách | `ticket` (`str`), `group` (`str`), `seat` (`str`) | `Đã check-in <MÃ VÉ>` (chuẩn hóa mã vé viết hoa, nhóm đúng chính tả, ghế viết hoa) | Sai mã vé: `Lỗi: Mã vé phải có dạng VJ và 4 chữ số`; Trùng mã vé: `Lỗi: Hành khách đã check-in: <MÃ>`; Sai nhóm: `Lỗi: Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường`; Sai ghế: `Lỗi: Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F`; Trùng ghế: `Lỗi: Ghế <ghế> đã có người` |
| 3. Mời khách lên máy bay | `k_text` (`str`) | `Mời lên máy bay: <mã1>, <mã2>, ...` (xóa `k` khách đầu thứ tự khỏi `passengers`) | `k <= 0`, `k > n`, chữ, rỗng: `Lỗi: Số khách phải từ 1 đến <n>` |
| 4. Thoát | Chọn `"4"` (`str`) | `Còn <n> khách chờ. Tạm biệt!` và thoát vòng lặp | Nhập ngoài `1..4`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 2. Luồng chương trình

```text
Khởi tạo passengers = make_passengers() (6 hành khách theo thứ tự check-in)

Lặp vô hạn:
  1. Gọi show_menu() in menu 1-4
  2. Đọc choice = input("Chọn chức năng (1-4): ").strip()
  3. Nếu choice == "1":
       ordered = boarding_order(passengers)
       Nếu ordered rỗng -> in "Không còn khách chờ"
       Ngược lại -> duyệt ordered in "<stt>. <mã> | <nhóm> | ghế <ghế>"
     Ngược lại nếu choice == "2":
       Đọc ticket, group, seat
       Gọi check_in(passengers, ticket, group, seat) -> in "Đã check-in <mã>"
       (Nếu ValueError -> in "Lỗi: <thông báo>")
     Ngược lại nếu choice == "3":
       Đọc k_text
       Gọi board(passengers, k_text) -> in "Mời lên máy bay: <danh sách mã>"
       (Nếu ValueError -> in "Lỗi: <thông báo>")
     Ngược lại nếu choice == "4":
       In "Còn <len(passengers)> khách chờ. Tạm biệt!" và break
     Ngược lại:
       In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4."
```

## 3. Khóa so sánh ba tiêu chí

Để sắp xếp một lần bằng **Insertion Sort tăng dần** theo khóa `_boarding_key(passenger)`, ta biểu diễn mỗi hành khách bằng bộ 3 giá trị (tuple):

```python
(group_rank(nhóm), -hàng, chữ_ghế)
```

- **Tiêu chí 1 — `group_rank(nhóm)` (tăng dần):** `"Hỗ trợ đặc biệt"` = `0`, `"SkyBoss"` = `1`, `"Thường"` = `2` → nhóm ưu tiên cao hơn có số nhỏ hơn nên đứng trước.
- **Tiêu chí 2 — `-hàng` (đổi dấu để hàng lớn thành nhỏ hơn):** trong cùng nhóm, khách ngồi hàng lớn hơn (cuối máy bay, vd hàng `31`) cần lên trước khách ngồi hàng nhỏ hơn (vd hàng `12`). Khi lấy `-hàng`, `-31 < -12` nên Python so sánh tăng dần sẽ tự đưa hàng `31` lên trước hàng `12`.
- **Tiêu chí 3 — `chữ_ghế` (tăng dần):** khi cùng nhóm và cùng hàng, `'A' < 'B' < ... < 'F'` theo mã ASCII nên `'31A'` tự động đứng trước `'31F'`.

Python so sánh hai tuple từ trái sang phải, gặp phần tử đầu tiên khác nhau thì quyết định ngay thứ tự, rất gọn và không cần viết nhiều nhánh `if/elif` phức tạp.

## 4. Insertion sort: giải thuật, lưu đồ, chạy tay

### Giải thuật từng bước
- **B1:** Tạo bản chép sâu từng khách: `result = [p[:] for p in passengers]`.
- **B2:** Cho `i` chạy từ `1` đến `len(result) - 1`:
  - **B2.1:** Lưu `key_item = result[i]` và khóa `key_val = _boarding_key(key_item)`, đặt `j = i - 1`.
  - **B2.2:** Trong khi `j >= 0` và `_boarding_key(result[j]) > key_val`:
    - Dịch `result[j + 1] = result[j]` và giảm `j -= 1`.
  - **B2.3:** Đặt `result[j + 1] = key_item`.
- **B3:** Trả về `result`.

### Lưu đồ

```mermaid
flowchart TD
    A["Bắt đầu: result = [p[:] for p in passengers]"] --> B["i = 1"]
    B --> C{"i < len(result)?"}
    C -- "Sai" --> H["Trả về result"]
    C -- "Đúng" --> D["key_item = result[i], key_val = _boarding_key(key_item), j = i - 1"]
    D --> E{"j >= 0 và _boarding_key(result[j]) > key_val?"}
    E -- "Đúng" --> F["result[j + 1] = result[j]; j = j - 1"]
    F --> E
    E -- "Sai" --> G["result[j + 1] = key_item; i = i + 1"]
    G --> C
```

### Chạy tay trên 6 khách mẫu
Ban đầu (`(hạng, -hàng, chữ)`):
`[VJ1001 (2,-12,C), VJ1002 (1,-2,A), VJ1003 (2,-31,F), VJ1004 (0,-18,B), VJ1005 (2,-31,A), VJ1006 (1,-1,C)]`

- **Lượt `i = 1` (`VJ1002`, khóa `(1,-2,A)`):** nhỏ hơn `VJ1001 (2,-12,C)` → chèn lên đầu:
  `[VJ1002, VJ1001, VJ1003, VJ1004, VJ1005, VJ1006]`
- **Lượt `i = 2` (`VJ1003`, khóa `(2,-31,F)`):** nhỏ hơn `VJ1001 (2,-12,C)`, lớn hơn `VJ1002 (1,-2,A)` → chèn vào ô `1`:
  `[VJ1002, VJ1003, VJ1001, VJ1004, VJ1005, VJ1006]`
- **Lượt `i = 3` (`VJ1004`, khóa `(0,-18,B)`):** nhỏ hơn cả 3 khách trước → dịch 3 khách và chèn lên đầu (ô `0`):
  `[VJ1004, VJ1002, VJ1003, VJ1001, VJ1005, VJ1006]`
- **Lượt `i = 4` (`VJ1005`, khóa `(2,-31,A)`):** nhỏ hơn `VJ1001 (2,-12,C)` và `VJ1003 (2,-31,F)`, lớn hơn `VJ1002 (1,-2,A)` → chèn vào ô `2`:
  `[VJ1004, VJ1002, VJ1005, VJ1003, VJ1001, VJ1006]`
- **Lượt `i = 5` (`VJ1006`, khóa `(1,-1,C)`):** nhỏ hơn `VJ1001`, `VJ1003`, `VJ1005`, lớn hơn `VJ1002 (1,-2,A)` → chèn vào ô `2`:
  `[VJ1004, VJ1002, VJ1006, VJ1005, VJ1003, VJ1001]`
