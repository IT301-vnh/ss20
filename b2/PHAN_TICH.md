# Phân tích và thiết kế: Viettel Post Manifest CLI

## 1. Input / Output

Dữ liệu của một bưu phẩm là tuple `(giờ nhận, mã)`. Mỗi bưu cục gồm tên và một list bưu phẩm đã được xếp tăng dần theo giờ nhận.

| Chức năng | Input | Output khi hợp lệ | Trường hợp đặc biệt / lỗi |
|---|---|---|---|
| 1. Xem các bưu cục | Không có | In số thứ tự, tên bưu cục và số bưu phẩm của từng bưu cục | Bưu cục rỗng vẫn được in với số lượng 0 |
| 2. Nhận bưu phẩm | Số bưu cục (chuỗi), mã bưu phẩm (chuỗi), giờ nhận (chuỗi HH:MM) | Thêm tuple vào cuối list bưu cục; in mã đã chuẩn hóa chữ hoa và tên bưu cục | Kiểm tra lần lượt: số bưu cục; định dạng mã; mã trùng; định dạng/miền giờ; giờ không sớm hơn phần tử cuối. Lỗi được in sau `Lỗi:` và không thêm dữ liệu |
| 3. Xem bảng kê chung | Không có | In các bưu phẩm theo giờ và tổng số bưu phẩm, số phép so sánh | Không có bưu cục hoặc mọi list rỗng: không có dòng bưu phẩm, tổng 0 bưu phẩm và 0 phép so sánh |
| 4. Xem trong khung giờ | Giờ bắt đầu, giờ kết thúc (HH:MM) | In các bưu phẩm có `bắt đầu <= giờ <= kết thúc` | Khung giờ ngược: `Giờ bắt đầu không được muộn hơn giờ kết thúc`. Không có kết quả: `Không có bưu phẩm trong khung giờ này` |
| 5. Thoát | Không có | In `Tạm biệt!` và kết thúc vòng lặp | Lựa chọn ngoài 1–5 hoặc không phải số hợp lệ: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

### Các thông báo lỗi của chức năng 2

1. Số bưu cục không phải số nguyên hợp lệ hoặc nằm ngoài 1 đến k: `Bưu cục phải từ 1 đến <k>`.
2. Mã sau khi bỏ khoảng trắng và chuyển chữ hoa không có dạng `VP` + 4 chữ số: `Mã bưu phẩm phải có dạng VP và 4 chữ số`.
3. Mã đã xuất hiện ở bất kỳ bưu cục nào: `Mã bưu phẩm đã có: <mã>`.
4. Giờ không đúng dạng HH:MM hoặc nằm ngoài 06:00–21:00: `Giờ phải có dạng HH:MM từ 06:00 đến 21:00`.
5. Giờ mới nhỏ hơn giờ của bưu phẩm cuối bưu cục: `Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (<giờ>)`.

Thứ tự trên là bắt buộc. Ví dụ, số bưu cục sai được báo trước dù mã và giờ cũng sai. Mã được chuẩn hóa thành chữ hoa trước khi kiểm tra trùng và lưu vào danh sách.

## 2. Luồng chương trình

### Mã giả

```text
Tạo danh sách bưu cục bằng make_offices()
Lặp vô hạn:
    In menu và nhận lựa chọn
    Nếu lựa chọn = 1:
        Duyệt các bưu cục, in tên và số bưu phẩm
    Nếu lựa chọn = 2:
        Nhập số bưu cục, mã, giờ
        Gọi add_parcel()
        Nếu ValueError: in "Lỗi: " + nội dung lỗi
    Nếu lựa chọn = 3:
        Gọi merge_all()
        In các dòng kết quả và tổng số phần tử/phép so sánh
    Nếu lựa chọn = 4:
        Nhập giờ bắt đầu và kết thúc
        Gọi in_window()
        In kết quả hoặc thông báo không có bưu phẩm
        Nếu ValueError: in "Lỗi: " + nội dung lỗi
    Nếu lựa chọn = 5:
        In "Tạm biệt!" và thoát vòng lặp
    Ngược lại:
        In thông báo lựa chọn không hợp lệ
```

### Lưu đồ

```mermaid
flowchart TD
    A([Bắt đầu]) --> B[Tạo danh sách bưu cục]
    B --> C[In menu, nhập lựa chọn]
    C --> D{Lựa chọn}
    D -->|1| E[In tên và số bưu phẩm]
    D -->|2| F[Nhập bưu cục, mã, giờ; gọi add_parcel]
    D -->|3| G[Gọi merge_all; in bảng kê và số so sánh]
    D -->|4| H[Nhập khoảng giờ; gọi in_window]
    D -->|5| I[In Tạm biệt]
    D -->|Khác| J[In lựa chọn không hợp lệ]
    E --> C
    F --> C
    G --> C
    H --> C
    J --> C
    I --> K([Kết thúc])
```

Các hàm nghiệp vụ chỉ nhận tham số và trả kết quả hoặc ném `ValueError`; không gọi `input()` hay `print()`. Phần menu chịu trách nhiệm nhập/xuất và bắt lỗi để chương trình tiếp tục chạy.

## 3. Trộn lần lượt: giải thuật, lưu đồ, chạy tay

### Giải thuật `merge_two(left, right)`

- Tạo list kết quả mới, hai chỉ số bắt đầu từ 0 và bộ đếm phép so sánh bằng 0.
- Khi cả hai list còn phần tử, tăng bộ đếm đúng 1 rồi so sánh giờ ở hai vị trí hiện tại.
- Nếu giờ bên trái nhỏ hơn hoặc bằng bên phải, chép phần tử bên trái; ngược lại chép phần tử bên phải.
- Khi một list hết, nối phần còn lại của list kia. Phần nối này không cần so sánh giữa hai list.
- Trả về `(list_mới, số_phép_so_sánh)`.

### Giải thuật `merge_all(offices)`

1. Khởi tạo `result = []`, `total_comparisons = 0`.
2. Duyệt các bưu cục theo đúng thứ tự trong `offices`.
3. Với mỗi bưu cục, gọi `merge_two(result, danh_sách_bưu_phẩm_của_bưu_cục)`.
4. Gán list trả về thành `result`, cộng số so sánh vào tổng.
5. Trả `(result, total_comparisons)`.

### Lưu đồ trộn

```mermaid
flowchart TD
    A([Bắt đầu]) --> B[result = []; tổng so sánh = 0; i = 0]
    B --> C{i còn nhỏ hơn số bưu cục?}
    C -->|Có| D[Trộn result với list bưu phẩm bưu cục i]
    D --> E[Cập nhật result và cộng số so sánh]
    E --> F[i = i + 1]
    F --> C
    C -->|Không| G[Trả result và tổng so sánh]
    G --> H([Kết thúc])
```

### Chạy tay trên dữ liệu mẫu

**Sau bưu cục 1 – Cầu Giấy**

Trộn `[]` với `[07:10 VP1001, 08:40 VP1004, 10:05 VP1007]`.

Kết quả: `[07:10 VP1001, 08:40 VP1004, 10:05 VP1007]`.

Không có hai phần tử ở hai list để so sánh, nên số so sánh ở lượt này là **0**. Tổng tích lũy: **0**.

**Sau bưu cục 2 – Hà Đông**

Trộn kết quả hiện tại với `[07:10 VP1002, 09:00 VP1005]`.

| Lần so sánh | Bên trái | Bên phải | Chọn |
|---:|---|---|---|
| 1 | 07:10 VP1001 | 07:10 VP1002 | Bên trái |
| 2 | 08:40 VP1004 | 07:10 VP1002 | Bên phải |
| 3 | 08:40 VP1004 | 09:00 VP1005 | Bên trái |
| 4 | 10:05 VP1007 | 09:00 VP1005 | Bên phải |

Sau đó chép phần còn lại `10:05 VP1007`.

Kết quả: `[07:10 VP1001, 07:10 VP1002, 08:40 VP1004, 09:00 VP1005, 10:05 VP1007]`.

Lượt này có **4** phép so sánh; tổng tích lũy: **4**.

**Sau bưu cục 3 – Long Biên**

Trộn kết quả 5 phần tử với `[06:55 VP1003, 08:40 VP1006, 11:30 VP1008]`.

| Lần so sánh | Bên trái | Bên phải | Chọn |
|---:|---|---|---|
| 1 | 07:10 VP1001 | 06:55 VP1003 | Bên phải |
| 2 | 07:10 VP1001 | 08:40 VP1006 | Bên trái |
| 3 | 07:10 VP1002 | 08:40 VP1006 | Bên trái |
| 4 | 08:40 VP1004 | 08:40 VP1006 | Bên trái |
| 5 | 09:00 VP1005 | 08:40 VP1006 | Bên phải |
| 6 | 09:00 VP1005 | 11:30 VP1008 | Bên trái |
| 7 | 10:05 VP1007 | 11:30 VP1008 | Bên trái |

Sau đó chép phần còn lại `11:30 VP1008`.

Kết quả cuối:

1. 06:55 | VP1003
2. 07:10 | VP1001
3. 07:10 | VP1002
4. 08:40 | VP1004
5. 08:40 | VP1006
6. 09:00 | VP1005
7. 10:05 | VP1007
8. 11:30 | VP1008

Lượt này có **7** phép so sánh; tổng tích lũy: **0 + 4 + 7 = 11**.

## 4. Quy định cùng giờ

Trong `merge_two`, điều kiện chọn phần tử là `left[i][0] <= right[j][0]`. Khi hai giờ bằng nhau, phần tử bên trái được lấy trước.

`merge_all` trộn lần lượt theo thứ tự bưu cục: bưu cục đứng trước đã nằm trong `result`, còn bưu cục đứng sau là `right`. Vì vậy khi giờ bằng nhau, phần tử của bưu cục trước được giữ trước phần tử của bưu cục sau. Thứ tự này được duy trì qua các lượt trộn tiếp theo.

Dùng `<` thay cho `<=` sẽ lấy phần tử bên phải trước khi bằng giờ, làm sai yêu cầu ổn định theo thứ tự bưu cục.

## 5. Chi phí khi có k bưu cục

Giả sử có k bưu cục, mỗi bưu cục có m bưu phẩm. Ở lượt trộn thứ nhất, kết quả rỗng được trộn với m phần tử nên chép khoảng m phần tử. Lượt thứ hai chép khoảng 2m phần tử; lượt thứ ba khoảng 3m; ...; lượt thứ k khoảng km.

Tổng số phần tử được chép xấp xỉ:

`m + 2m + 3m + ... + km = m * k * (k + 1) / 2`

Do đó chi phí chép dữ liệu có cỡ `O(k² * m)` (hay cỡ `k²·m/2` theo cách ước lượng đề bài). Với 20 bưu cục và 2.000 bưu phẩm mỗi bưu cục, cách trộn lần lượt vẫn đáp ứng bài kiểm tra thời gian.

Một cách trộn ít tốn công hơn là **trộn theo cặp (balanced pairwise merge)**: ghép các bưu cục thành từng cặp, trộn mỗi cặp; sau đó tiếp tục trộn các kết quả theo từng cặp ở vòng tiếp theo cho đến khi còn một list. Mỗi vòng chỉ chép tổng số phần tử xấp xỉ `k*m`, và số vòng khoảng `log₂(k)`, nên tổng chi phí chép giảm còn cỡ `O(k*m*log k)`. Cách này cần giữ thông tin thứ tự bưu cục khi xử lý trường hợp cùng giờ.
