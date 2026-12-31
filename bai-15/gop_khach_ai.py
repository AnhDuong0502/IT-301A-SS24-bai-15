def normalize_code(code):
    return code.strip().upper()


def merge_guests(first, second):
    seen = set()
    result = []
    for code in first:
        norm = normalize_code(code)
        if norm not in seen:
            seen.add(norm)
            result.append(norm)
    for code in second:
        norm = normalize_code(code)
        if norm not in seen:
            seen.add(norm)
            result.append(norm)
    return result


def count_shared(first, second):
    second_set = {normalize_code(code) for code in second}
    counted = set()
    for code in first:
        norm = normalize_code(code)
        if norm in second_set:
            counted.add(norm)
    return len(counted)


def summary(first, second):
    return f"Gộp: {len(merge_guests(first, second))} khách | Trùng giữa hai đại lý: {count_shared(first, second)}"


if __name__ == "__main__":
    first = ["KH07", "KH11", "KH20", "KH07"]
    second = ["KH11", "KH35", "KH20"]
    print(merge_guests(first, second))
    print(count_shared(first, second))
    print(summary(first, second))
