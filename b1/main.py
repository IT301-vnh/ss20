
"""Chương trình menu dòng lệnh lịch suất chiếu CGV. Chạy: python main.py"""
from suat_chieu import make_shows, sort_shows, book, still_open


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== CGV - LỊCH SUẤT CHIẾU =====")
    print("1. Xem lịch theo tiêu chí")
    print("2. Đặt vé")
    print("3. Xem suất còn vé")
    print("4. Thoát")


def show_rows(rows):
    """Có sẵn. In từng dòng "1. S02 | 09:15 | P1 | Doraemon | 120 ghế"."""
    for k, (code, film, time, room, seats) in enumerate(rows, 1):
        print("%d. %s | %s | P%d | %s | %d ghế" % (k, code, time, room, film, seats))


def main():
    """Vòng lặp menu: đọc lựa chọn 1-4; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    shows = make_shows()

    while True:
        show_menu()

        try:
            choice = input("Chọn chức năng (1-4): ").strip()

            if choice == "1":
                # Hiển thị menu tiêu chí sắp xếp.
                print("1. Theo giờ chiếu")
                print("2. Nhiều ghế trống nhất")
                print("3. Theo tên phim")

                criterion = input("Chọn tiêu chí (1-3): ")

                try:
                    result = sort_shows(shows, criterion)
                    show_rows(result)
                except ValueError as error:
                    print(f"Lỗi: {error}")

            elif choice == "2":
                # Nhập thông tin đặt vé.
                code = input("Mã suất: ")
                seats_text = input("Số vé: ")

                try:
                    booked_code, remaining = book(shows, code, seats_text)
                    print(f"Đã đặt vé suất {booked_code}, còn {remaining} ghế")
                except ValueError as error:
                    print(f"Lỗi: {error}")

            elif choice == "3":
                # Hiển thị các suất còn ghế trống.
                result = still_open(shows)
                show_rows(result)

            elif choice == "4":
                break

            else:
                print("Lỗi: Lựa chọn không hợp lệ")

        except (EOFError, KeyboardInterrupt):
            # Cho phép kết thúc an toàn khi không còn dữ liệu nhập.
            break


if __name__ == "__main__":
    main()
