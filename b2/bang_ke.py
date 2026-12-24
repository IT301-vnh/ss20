"""Bảng kê bưu phẩm trong ngày của Viettel Post: trộn danh sách đã xếp của nhiều bưu cục thành một bảng kê."""


def make_offices():
    """Có sẵn. Dữ liệu mẫu: list các cặp (tên bưu cục, list (giờ nhận, mã bưu phẩm) đã xếp theo giờ)."""
    return [("Cầu Giấy", [("07:10", "VP1001"), ("08:40", "VP1004"), ("10:05", "VP1007")]),
            ("Hà Đông", [("07:10", "VP1002"), ("09:00", "VP1005")]),
            ("Long Biên", [("06:55", "VP1003"), ("08:40", "VP1006"), ("11:30", "VP1008")])]


def check_time(text):
    """Có sẵn. Giờ dạng HH:MM từ 06:00 đến 21:00; sai thì ValueError."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "06:00" <= t <= "21:00":
        raise ValueError("Giờ phải có dạng HH:MM từ 06:00 đến 21:00")
    return t


def add_parcel(offices, office_text, code, time_text):
    """Thêm bưu phẩm vào cuối bưu cục; kiểm tra dữ liệu theo đúng thứ tự yêu cầu."""
    # Kiểm tra bưu cục trước tất cả dữ liệu còn lại.
    office_value = office_text.strip()
    if not office_value.isdigit() or not 1 <= int(office_value) <= len(offices):
        raise ValueError("Bưu cục phải từ 1 đến %d" % len(offices))
    office_index = int(office_value) - 1

    # Chuẩn hóa mã rồi kiểm tra định dạng.
    parcel_code = code.strip().upper()
    if (len(parcel_code) != 6 or parcel_code[:2] != "VP"
            or not parcel_code[2:].isdigit()):
        raise ValueError("Mã bưu phẩm phải có dạng VP và 4 chữ số")

    # Mã không được trùng trong bất kỳ bưu cục nào.
    for _, parcels in offices:
        for _, old_code in parcels:
            if old_code.upper() == parcel_code:
                raise ValueError("Mã bưu phẩm đã có: %s" % parcel_code)

    # Kiểm tra giờ sau khi bưu cục và mã đã hợp lệ.
    parcel_time = check_time(time_text)
    parcels = offices[office_index][1]
    if parcels and parcel_time < parcels[-1][0]:
        raise ValueError(
            "Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (%s)"
            % parcels[-1][0]
        )

    parcels.append((parcel_time, parcel_code))
    return parcel_code, offices[office_index][0]


def merge_two(left, right):
    """Trộn hai list đã xếp theo giờ thành list mới; cùng giờ lấy left trước."""
    merged = []
    left_index = 0
    right_index = 0
    comparisons = 0

    # Chỉ đếm phép so sánh giữa hai phần tử còn lại của hai list.
    while left_index < len(left) and right_index < len(right):
        comparisons += 1
        if left[left_index][0] <= right[right_index][0]:
            merged.append(left[left_index])
            left_index += 1
        else:
            merged.append(right[right_index])
            right_index += 1

    # Phần còn lại đã có thứ tự nên chỉ cần chép nối.
    merged.extend(left[left_index:])
    merged.extend(right[right_index:])
    return merged, comparisons


def merge_all(offices):
    """Trộn lần lượt từng bưu cục; không sửa các danh sách đầu vào."""
    result = []
    total_comparisons = 0

    for _, parcels in offices:
        result, comparisons = merge_two(result, parcels)
        total_comparisons += comparisons

    return result, total_comparisons


def in_window(offices, start_text, end_text):
    """Lấy bảng kê chung trong khoảng giờ, tính cả hai đầu."""
    start_time = check_time(start_text)
    end_time = check_time(end_text)
    if start_time > end_time:
        raise ValueError("Giờ bắt đầu không được muộn hơn giờ kết thúc")

    rows, _ = merge_all(offices)
    return [row for row in rows if start_time <= row[0] <= end_time]
