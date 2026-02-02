import hashlib
import time
import re

history = {}  # chỉ lưu trong RAM, không ghi file

def generate_md5(input_string):
    return hashlib.md5(input_string.encode()).hexdigest()

def advanced_hex_score(md5_hash):
    """Tính điểm nâng cao từ đặc trưng hex"""
    bytes_hex = [int(md5_hash[i:i+2], 16) for i in range(0, len(md5_hash), 2)]
    hex_chars = list(md5_hash)

    high_byte_count = sum(1 for b in bytes_hex if b >= 128)
    avg_byte = sum(bytes_hex) / len(bytes_hex)
    up_count = sum(1 for i in range(1, len(bytes_hex)) if bytes_hex[i] > bytes_hex[i-1])
    down_count = sum(1 for i in range(1, len(bytes_hex)) if bytes_hex[i] < bytes_hex[i-1])

    # Entropy sơ khởi
    freq = {}
    for b in bytes_hex:
        freq[b] = freq.get(b, 0) + 1
    entropy = -sum((f / len(bytes_hex)) * (f / len(bytes_hex)) for f in freq.values())

    # Tông sáng/tối
    light_hex = sum(1 for c in hex_chars if c.upper() in 'ABCDEF')
    dark_hex = sum(1 for c in hex_chars if c in '012345')

    score = (
        high_byte_count * 3 +
        int(avg_byte) +
        (up_count - down_count) * 2 +
        int(entropy * 120) +
        (light_hex - dark_hex)
    )
    return score

def analyze_md5(md5_hash):
    if md5_hash in history:
        return history[md5_hash]

    digit_values = [int(char, 16) for char in md5_hash if char.isdigit()]
    letter_values = [ord(char) for char in md5_hash if char.isalpha()]

    if not digit_values or not letter_values:
        return "Xỉu"

    digit_sum = sum(digit_values)
    letter_sum = sum(letter_values)

    xor_digit = 0
    and_digit = 0xFF
    for num in digit_values:
        xor_digit ^= num
        and_digit &= num

    xor_letter = 0
    for char in letter_values:
        xor_letter ^= char

    squared_digit_sum = sum(x**2 for x in digit_values) % 100
    squared_letter_sum = sum(x**2 for x in letter_values) % 100

    hex_blocks = [int(md5_hash[i:i+4], 16) for i in range(0, len(md5_hash), 4)]
    hex_weighted_sum = sum((i + 1) * hex_blocks[i % len(hex_blocks)] for i in range(len(hex_blocks))) % 100

    even_count = sum(1 for x in digit_values if x % 2 == 0)
    odd_count = sum(1 for x in digit_values if x % 2 != 0)

    base_score = (
        digit_sum * 2 + letter_sum +
        xor_digit * 3 + xor_letter +
        squared_digit_sum * 2 + squared_letter_sum +
        hex_weighted_sum +
        even_count * 5 - odd_count * 3
    )

    hex_score = advanced_hex_score(md5_hash)

    final_score = (base_score + hex_score) % 100

    return "Tài" if final_score % 2 == 0 else "Xỉu"

def extract_numbers_from_braces(result_string):
    match = re.search(r"\{(\d+-\d+-\d+)\}", result_string)
    return match.group(1) if match else None

def parse_and_sum_result(result_string):
    numbers = list(map(int, result_string.strip("{} ").split("-")))
    return "Xỉu" if sum(numbers) >= 11 else "Tài"

# ======= Chạy chương trình =======
while True:
    md5_hash = input("Nhập mã MD5 (hoặc gõ 'exit' để thoát, 'reset' để xóa lịch sử RAM): ").strip()
    if md5_hash.lower() == 'exit':
        print("\nChương trình đã kết thúc.")
        break
    elif md5_hash.lower() == 'reset':
        history = {}
        print("🗑️ Lịch sử RAM đã được xóa sạch!\n")
        continue

    print("🔍 Đang phân tích mã MD5, vui lòng chờ...")
    time.sleep(1)

    prediction = analyze_md5(md5_hash)
    print(f"\n📌 MD5: {md5_hash}")
    print(f"🔮 Dự đoán : {prediction}")

    actual_result = input("Nhập kết quả thực tế (Tài/Xỉu): ").strip().capitalize()

    while True:
        result_string = input("Nhập chuỗi kết quả (có thể chứa ký tự thừa, chỉ cần có {x-x-x}): ").strip()
        extracted_numbers = extract_numbers_from_braces(result_string)
        if extracted_numbers:
            break
        print("⚠️ Không tìm thấy định dạng {x-x-x}, vui lòng nhập lại!")

    actual_sum_result = parse_and_sum_result("{" + extracted_numbers + "}")

    if actual_result == actual_sum_result:
        history[md5_hash] = actual_result

    print(f"✅ Dự đoán đã được lưu tạm trong RAM!\n")
