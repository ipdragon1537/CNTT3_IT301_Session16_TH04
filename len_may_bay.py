"""Thứ tự lên máy bay của Vietjet Air: theo nhóm ưu tiên, rồi hàng ghế từ cuối máy bay lên."""

GROUPS = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]


def make_passengers():
    """Có sẵn. Dữ liệu mẫu: list hành khách [mã vé, nhóm, ghế] theo thứ tự check-in."""
    return [["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
            ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]


def parse_seat(text):
    """Ghế dạng <hàng 1-40><chữ A-F>, ví dụ 31F; trả (hàng, chữ); sai thì ValueError."""
    seat_error = "Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F"
    if not isinstance(text, str):
        raise ValueError(seat_error)
    cleaned = text.strip().upper()
    if len(cleaned) < 2:
        raise ValueError(seat_error)

    row_part = cleaned[:-1]
    seat_letter = cleaned[-1]
    # Kiểm tra chữ ghế A-F và hàng là số nguyên dương 1-40
    if seat_letter not in "ABCDEF" or not (row_part.isascii() and row_part.isdigit()):
        raise ValueError(seat_error)

    row_number = int(row_part)
    if not (1 <= row_number <= 40):
        raise ValueError(seat_error)
    return (row_number, seat_letter)


def group_rank(name):
    """Hạng của nhóm (0, 1, 2), không phân biệt hoa thường; sai thì ValueError."""
    group_error = "Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường"
    if not isinstance(name, str):
        raise ValueError(group_error)
    normalized = name.strip().lower()
    for rank, group_name in enumerate(GROUPS):
        if normalized == group_name.lower():
            return rank
    raise ValueError(group_error)


def check_in(passengers, ticket, group, seat):
    """Thêm hành khách; trả mã vé đã viết hoa."""
    ticket_error = "Mã vé phải có dạng VJ và 4 chữ số"
    if not isinstance(ticket, str):
        raise ValueError(ticket_error)

    ticket_code = ticket.strip().upper()
    # Mã vé hợp lệ gồm tiền tố VJ và đúng 4 chữ số ASCII
    if len(ticket_code) != 6 or not ticket_code.startswith("VJ") or not (ticket_code[2:].isascii() and ticket_code[2:].isdigit()):
        raise ValueError(ticket_error)

    # Kiểm tra trùng mã vé trong danh sách đã check-in
    for passenger in passengers:
        if passenger[0] == ticket_code:
            raise ValueError(f"Hành khách đã check-in: {ticket_code}")

    rank = group_rank(group)
    standard_group = GROUPS[rank]

    row_number, seat_letter = parse_seat(seat)
    standard_seat = f"{row_number}{seat_letter}"

    # Kiểm tra trùng ghế trong danh sách đã check-in
    for passenger in passengers:
        if passenger[2] == standard_seat:
            raise ValueError(f"Ghế {standard_seat} đã có người")

    passengers.append([ticket_code, standard_group, standard_seat])
    return ticket_code


def _boarding_key(passenger):
    """Tạo khóa so sánh (hạng nhóm tăng, -hàng để hàng lớn trước, chữ ghế tăng)."""
    row_number, seat_letter = parse_seat(passenger[2])
    return (group_rank(passenger[1]), -row_number, seat_letter)


def boarding_order(passengers):
    """List MỚI theo thứ tự lên máy bay; Insertion sort, không sửa passengers."""
    # Sao chép nông từng bản ghi để không làm thay đổi danh sách gốc
    ordered = [passenger[:] for passenger in passengers]
    for idx in range(1, len(ordered)):
        current_passenger = ordered[idx]
        current_key = _boarding_key(current_passenger)
        pos = idx - 1
        while pos >= 0 and _boarding_key(ordered[pos]) > current_key:
            ordered[pos + 1] = ordered[pos]
            pos -= 1
        ordered[pos + 1] = current_passenger
    return ordered


def board(passengers, k_text):
    """Mời k khách đầu theo thứ tự lên máy bay (k từ 1 đến số khách đang chờ); xóa họ khỏi danh sách; trả list mã vé."""
    waiting_count = len(passengers)
    count_error = f"Số khách phải từ 1 đến {waiting_count}"
    try:
        k_value = int(str(k_text).strip())
    except ValueError as exc:
        raise ValueError(count_error) from exc

    if not (1 <= k_value <= waiting_count):
        raise ValueError(count_error)

    ordered = boarding_order(passengers)
    boarded_tickets = [passenger[0] for passenger in ordered[:k_value]]
    boarded_set = set(boarded_tickets)

    # Xóa các hành khách đã lên máy bay khỏi danh sách gốc (giữ nguyên tham chiếu list)
    passengers[:] = [passenger for passenger in passengers if passenger[0] not in boarded_set]
    return boarded_tickets
