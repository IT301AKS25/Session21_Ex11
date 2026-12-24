
"""Tra cứu bảng cước vận chuyển GHN."""

from bisect import bisect_left


TABLES = {
    "nội thành": ([500, 1000, 2000, 5000], [22000, 27000, 33000, 45000, 60000]),
    "ngoại thành": ([500, 1000, 3000], [30000, 35000, 42000, 65000]),
    "liên tỉnh": ([500, 1000, 2000, 3000, 5000], [32000, 37000, 45000, 52000, 68000, 90000]),
}


def normalize(text):
    """Chuẩn hóa tên vùng."""
    return text.strip().lower()


def table_error(limits, fees):
    """Kiểm tra tính hợp lệ của bảng cước."""

    if len(fees) != len(limits) + 1:
        return "số mức cước phải nhiều hơn số ngưỡng một"

    for i in range(len(limits)):
        if limits[i] <= 0:
            return "ngưỡng phải dương và tăng dần"

        if i > 0 and limits[i] <= limits[i - 1]:
            return "ngưỡng phải dương và tăng dần"

    return None


def quote(zone, weight, tables):
    """Tra cứu cước vận chuyển theo vùng và khối lượng."""

    zone = normalize(zone)

    if zone not in tables:
        return f"Vùng không hợp lệ: {zone}"

    if weight <= 0:
        return f"Khối lượng không hợp lệ: {weight}"

    limits, fees = tables[zone]

    error = table_error(limits, fees)
    if error is not None:
        return f"Bảng cước lỗi ({zone}): {error}"

    index = bisect_left(limits, weight)

    return fees[index]


def quote_many(orders, tables):
    """Tra cứu cước nhiều đơn hàng và tính tổng cước."""

    results = []
    total = 0

    # Kiểm tra bảng cước một lần cho mỗi vùng.
    checked_tables = {}

    for order_id, zone, weight in orders:
        normalized_zone = normalize(zone)

        if normalized_zone not in tables:
            error = f"Vùng không hợp lệ: {normalized_zone}"
            results.append(f"{order_id} | lỗi: {error}")
            continue

        if weight <= 0:
            error = f"Khối lượng không hợp lệ: {weight}"
            results.append(f"{order_id} | lỗi: {error}")
            continue

        if normalized_zone not in checked_tables:
            limits, fees = tables[normalized_zone]
            error = table_error(limits, fees)
            checked_tables[normalized_zone] = (limits, fees, error)

        limits, fees, error = checked_tables[normalized_zone]

        if error is not None:
            message = f"Bảng cước lỗi ({normalized_zone}): {error}"
            results.append(f"{order_id} | lỗi: {message}")
            continue

        index = bisect_left(limits, weight)
        fee = fees[index]

        results.append(
            f"{order_id} | {normalized_zone} | {weight} g | {fee}"
        )
        total += fee

    results.append(f"Tổng cước: {total}")

    return results


if __name__ == "__main__":
    orders = [
        ("GH101", "Nội thành", 500),
        ("GH102", " ngoại thành ", 3000),
        ("GH103", "liên tỉnh", 3001),
        ("GH104", "LIÊN TỈNH", 120),
        ("GH105", "hải đảo", 800),
        ("GH106", "nội thành", 0),
    ]

    for line in quote_many(orders, TABLES):
        print(line)

    broken_tables = {
        "nội thành": ([500, 500, 2000], [22000, 27000, 33000, 45000])
    }

    print(
        quote("nội thành", 700, broken_tables)
    )

    broken_tables = {
        "nội thành": ([500, 1000], [22000, 27000])
    }

    print(
        quote("nội thành", 700, broken_tables)
    )
