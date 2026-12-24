## 1. Input / Output

Mỗi suất chiếu gồm các thông tin:

`[mã suất, tên phim, giờ chiếu, phòng, ghế trống]`

| Chức năng | Input | Output |
|---|---|---|
| 1. Xem lịch | Chọn tiêu chí 1, 2 hoặc 3 | In danh sách suất chiếu đã sắp xếp |
| 2. Đặt vé | Mã suất và số vé muốn đặt | Báo đặt vé thành công và số ghế còn lại |
| 3. Xem suất còn vé | Không cần nhập thêm | In các suất còn ghế, xếp theo giờ |
| 4. Thoát | Chọn số 4 | Kết thúc chương trình |

### Một số trường hợp cần kiểm tra

| Trường hợp | Kết quả |
|---|---|
| Nhập tiêu chí khác 1, 2, 3 | `Lỗi: Tiêu chí phải là 1, 2 hoặc 3` |
| Nhập mã suất không tồn tại | `Lỗi: Không có suất <mã>` |
| Đặt vé suất đã hết ghế | `Lỗi: Suất <mã> đã hết vé` |
| Số vé nhỏ hơn 1 hoặc lớn hơn ghế trống | `Lỗi: Số vé phải từ 1 đến <ghế trống>` |
| Nhập mã suất chữ thường | Vẫn tìm được mã suất |
| Đặt hết số ghế còn lại | Số ghế trở về 0, suất không còn xuất hiện ở chức năng 3 |

## 2. Luồng chương trình

- Bước 1: Tạo danh sách 6 suất chiếu ban đầu bằng `make_shows()`.
- Bước 2: Hiển thị menu chính.
- Bước 3: Người dùng chọn chức năng.
- Bước 4: Chương trình thực hiện chức năng tương ứng.
- Bước 5: Nếu có lỗi thì in thông báo và quay lại menu.
- Bước 6: Nếu chọn 4 thì kết thúc chương trình.

### Mã giả

```text
Bắt đầu
    Tạo danh sách suất chiếu

    Lặp:
        Hiển thị menu
        Nhập lựa chọn

        Nếu chọn 1:
            Nhập tiêu chí
            Kiểm tra tiêu chí
            Sắp xếp và hiển thị lịch

        Nếu chọn 2:
            Nhập mã suất và số vé
            Kiểm tra thông tin
            Cập nhật số ghế nếu hợp lệ

        Nếu chọn 3:
            Lọc các suất