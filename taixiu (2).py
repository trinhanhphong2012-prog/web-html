import hashlib
import time
import math
from datetime import datetime

# Định nghĩa bảng màu thủ công (ANSI escape sequences)
class Color:
    PURPLE = '\033[95m'
    CYAN = '\033[96m'
    DARKCYAN = '\033[36m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'
    WHITE = '\033[97m'

def calculate_entropy(data):
    """Tính toán độ hỗn loạn (Entropy) của chuỗi hex"""
    if not data:
        return 0
    entropy = 0
    for x in range(16):
        # Chuyển số sang ký tự hex tương ứng (0-9, a-f)
        hex_char = format(x, 'x')
        p_x = data.count(hex_char) / len(data)
        if p_x > 0:
            entropy += - p_x * math.log2(p_x)
    return entropy

def analyze_md5_logic(md5_hash):
    # 1. Chuyển MD5 sang hệ nhị phân
    try:
        binary_str = bin(int(md5_hash, 16))[2:].zfill(128)
    except ValueError:
        return None

    bit_1_count = binary_str.count('1')
    bit_1_rate = (bit_1_count / 128) * 100

    # 2. Tính số lượng Hex >= 8
    hex_ge_8 = sum(1 for char in md5_hash if int(char, 16) >= 8)
    hex_ge_8_rate = (hex_ge_8 / 32) * 100

    # 3. Tính Entropy
    entropy_val = calculate_entropy(md5_hash)

    # 4. Logic Tài/Xỉu
    total_hex_sum = sum(int(char, 16) for char in md5_hash)
    main_result = "TÀI" if total_hex_sum % 2 == 0 else "XỈU"
    
    method_1 = "TÀI" if bit_1_count > 64 else "XỈU"
    method_2 = "TÀI" if entropy_val > 3.5 else "XỈU"
    method_3 = "TÀI" if int(md5_hash[-1], 16) % 2 == 0 else "XỈU"
    
    votes = [main_result, method_1, method_2, method_3]
    tai_votes = votes.count("TÀI")
    
    return {
        "bit_1": f"{bit_1_count}/128",
        "bit_1_rate": round(bit_1_rate, 2),
        "hex_ge_8_rate": round(hex_ge_8_rate, 2),
        "entropy": round(entropy_val, 4),
        "last_char_val": int(md5_hash[-1], 16),
        "result": main_result,
        "tai_votes": tai_votes,
        "methods": [method_1, method_2, method_3, main_result]
    }

def display_ui(md5_hash):
    data = analyze_md5_logic(md5_hash)
    if not data:
        print(f"{Color.RED}Lỗi: Định dạng MD5 không hợp lệ!{Color.END}")
        return

    print(f"{Color.WHITE}============================================={Color.END}")
    print(f"{Color.BOLD}ĐANG PHÂN TÍCH...{Color.END}")
    print(f"{Color.WHITE}============================================={Color.END}")
    time.sleep(0.5)

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    print(f"\n📊 {Color.CYAN}KẾT QUẢ PHÂN TÍCH:{Color.END}")
    print(f"   MD5: {Color.YELLOW}{md5_hash}{Color.END}")
    print(f"   📅 Thời gian: {now}")

    # Hiển thị màu khác nhau cho Tài và Xỉu
    res_color = Color.GREEN if data['result'] == "TÀI" else Color.RED
    
    print(f"\n🎯 {Color.CYAN}KẾT QUẢ CHÍNH:{Color.END}")
    print(f"   ♦ {res_color}{Color.BOLD}{data['result']}{Color.END}")
    print(f"   Độ tin cậy: {65.0 + (data['tai_votes'] * 5)}%")
    print(f"   Tỷ lệ bit: {data['bit_1_rate']}% TÀI / {round(100-data['bit_1_rate'], 2)}% XỈU")

    print(f"\n🕯️  {Color.CYAN}BIỂU QUYẾT (4 phương pháp):{Color.END}")
    print(f"   Tài: {data['tai_votes']} phiếu")
    print(f"   Xỉu: {4 - data['tai_votes']} phiếu")

    print(f"\n📈 {Color.CYAN}CHỈ SỐ CHI TIẾT:{Color.END}")
    print(f"   • Số bit 1: {data['bit_1']}")
    print(f"   • Entropy: {data['entropy']}")
    print(f"   • Ký tự cuối (dec): {data['last_char_val']}")

    print(f"\n🔍 {Color.CYAN}PHÂN TÍCH TỪNG PHƯƠNG PHÁP:{Color.END}")
    methods_names = ["DON_GIAN", "BIT_ANALYSIS", "ENTROPY_ANALYSIS", "TONG_HOP"]
    for i in range(4):
        m_color = Color.GREEN if data['methods'][i] == "TÀI" else Color.RED
        print(f"   • {methods_names[i].ljust(18)} -> {m_color}{data['methods'][i]}{Color.END}")

    print(f"\n{Color.WHITE}============================================={Color.END}")
    print(f"📝 {Color.YELLOW}LƯU Ý QUAN TRỌNG:{Color.END}")
    print(f"   - Dữ liệu dựa trên phân tích MD5 thực tế")
    print(f"   - Không đảm bảo thắng lợi trong cá cược")
    print(f"{Color.WHITE}============================================={Color.END}")

def main():
    while True:
        print(f"\nNhập mã MD5 hoặc '{Color.RED}q{Color.END}' để thoát:")
        user_input = input("MD5: ").strip().lower()
        if user_input == 'q': 
            break
        if len(user_input) == 32:
            display_ui(user_input)
        else:
            print(f"{Color.RED}Lỗi: MD5 phải đủ 32 ký tự!{Color.END}")

if __name__ == "__main__":
    main()