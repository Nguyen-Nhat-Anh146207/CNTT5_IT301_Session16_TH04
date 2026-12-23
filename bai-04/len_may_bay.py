"""Thứ tự lên máy bay của Vietjet Air: theo nhóm ưu tiên, rồi hàng ghế từ cuối máy bay lên."""

GROUPS = ["Hỗ trợ đặc biệt", "SkyBoss", "Thường"]


def make_passengers():
    """Có sẵn. Dữ liệu mẫu: list hành khách [mã vé, nhóm, ghế] theo thứ tự check-in."""
    return [["VJ1001", "Thường", "12C"], ["VJ1002", "SkyBoss", "2A"], ["VJ1003", "Thường", "31F"],
            ["VJ1004", "Hỗ trợ đặc biệt", "18B"], ["VJ1005", "Thường", "31A"], ["VJ1006", "SkyBoss", "1C"]]


def parse_seat(text):
    """Ghế dạng <hàng 1-40><chữ A-F>, ví dụ 31F; trả (hàng, chữ); sai thì ValueError."""
    s = text.strip().upper()
    if len(s) < 2 or s[-1] not in "ABCDEF" or not s[:-1].isdigit():
        raise ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")
    row = int(s[:-1])
    if not (1 <= row <= 40):
        raise ValueError("Ghế phải gồm hàng 1-40 và chữ A-F, ví dụ 31F")
    return row, s[-1]


def group_rank(name):
    """Hạng của nhóm (0, 1, 2), không phân biệt hoa thường; sai thì ValueError."""
    target = name.strip().lower()
    for idx, group in enumerate(GROUPS):
        if group.lower() == target:
            return idx
    raise ValueError("Nhóm phải là một trong: Hỗ trợ đặc biệt, SkyBoss, Thường")


def check_in(passengers, ticket, group, seat):
    """Thêm hành khách; trả mã vé đã viết hoa."""
    code = ticket.strip().upper()
    if len(code) != 6 or not code.startswith("VJ") or not code[2:].isdigit():
        raise ValueError("Mã vé phải có dạng VJ và 4 chữ số")
    if any(p[0] == code for p in passengers):
        raise ValueError(f"Hành khách đã check-in: {code}")
    rank = group_rank(group)
    std_group = GROUPS[rank]
    row, letter = parse_seat(seat)
    std_seat = f"{row}{letter}"
    if any(p[2] == std_seat for p in passengers):
        raise ValueError(f"Ghế {std_seat} đã có người")
    passengers.append([code, std_group, std_seat])
    return code


def _boarding_key(passenger):
    """Khóa so sánh 3 tiêu chí: (hạng nhóm tăng, -hàng để giảm dần, chữ ghế tăng)."""
    row, letter = parse_seat(passenger[2])
    return group_rank(passenger[1]), -row, letter


def boarding_order(passengers):
    """List MỚI theo thứ tự lên máy bay; Insertion sort, không sửa passengers."""
    result = [p[:] for p in passengers]
    for i in range(1, len(result)):
        key_item = result[i]
        key_val = _boarding_key(key_item)
        j = i - 1
        while j >= 0 and _boarding_key(result[j]) > key_val:
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = key_item
    return result


def board(passengers, k_text):
    """Mời k khách đầu theo thứ tự lên máy bay (k từ 1 đến số khách đang chờ); xóa họ khỏi danh sách; trả list mã vé."""
    n = len(passengers)
    try:
        k = int(k_text.strip())
    except ValueError:
        raise ValueError(f"Số khách phải từ 1 đến {n}")
    if not (1 <= k <= n):
        raise ValueError(f"Số khách phải từ 1 đến {n}")
    invited = boarding_order(passengers)[:k]
    invited_codes = {p[0] for p in invited}
    passengers[:] = [p for p in passengers if p[0] not in invited_codes]
    return [p[0] for p in invited]
