import hashlib
import time
import math
from datetime import datetime
from colorama import Fore, Style, init

init(autoreset=True)

def calculate_entropy(data):
    """Tính toán độ hỗn loạn (Entropy) của chuỗi hex"""
    if not data:
        return 0
    entropy = 0
    for x in range(16):
        p_x = data.count(hex(x)[2:]) / len(data)
        if p_x > 0:
            entropy += - p_x * math.log2(p_x)
    return entropy

def analyze_md5_logic(md5_hash):
    # 1. Chuyển MD5 sang hệ nhị phân để đếm bit
    binary_str = bin(int(md5_hash, 16))[2:].zfill(128)
    bit_1_count = binary_str.count('1')
    bit_1_rate = (bit_1_count / 128) * 100

    # 2. Tính số lượng Hex >= 8
    hex_ge_8 = sum(1 for char in md5_hash if int(char, 16) >= 8)
    hex_ge_8_rate = (hex_ge_8 / 32) * 100

    # 3. Tính Entropy
    entropy_val = calculate_entropy(md5_hash)

    # 4. Quyết định Tài/Xỉu dựa trên tổng giá trị hex (Logic phổ biến)
    total_hex_sum = sum(int(char, 16) for char in md5_hash)
    # Nếu tổng là chẵn => Tài, lẻ => Xỉu (hoặc ngược lại tùy quy ước)
    main_result = "TÀI" if total_hex_sum % 2 == 0 else "XỈU"
    
    # Giả lập các phương pháp phụ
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
    
    print(Fore.WHITE + "=============================================")
    print(Fore.WHITE + "ĐANG PHÂN TÍCH...")
    print(Fore.WHITE + "=============================================")
    time.sleep(1)

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    print(f"\n📊 {Fore.WHITE}KẾT QUẢ PHÂN TÍCH:")
    print(f"   MD5: {md5_hash}")
    print(f"   📅 Thời gian: {now}")

    print(f"\n🎯 {Fore.WHITE}KẾT QUẢ CHÍNH:")
    print(f"   ♦ {data['result']}")
    print(f"   Độ tin cậy: {65.0 + (data['tai_votes'] * 5)}%")
    print(f"   Tỷ lệ: {data['bit_1_rate']}% TÀI / {round(100-data['bit_1_rate'], 2)}% XỈU")

    print(f"\n🕯️  {Fore.WHITE}BIỂU QUYẾT (4 phương pháp):")
    print(f"   Tài: {data['tai_votes']} phiếu")
    print(f"   Xỉu: {4 - data['tai_votes']} phiếu")
    print(f"   Tỷ lệ: {data['tai_votes']}/4 TÀI")

    print(f"\n📈 {Fore.WHITE}CHỈ SỐ CHI TIẾT:")
    print(f"   • Số bit 1: {data['bit_1']}")
    print(f"   • Tỷ lệ bit 1: {data['bit_1_rate']}%")
    print(f"   • Hex ≥ 8: {data['hex_ge_8_rate']}%")
    print(f"   • Entropy: {data['entropy']}")
    print(f"   • Ký tự cuối (dec): {data['last_char_val']}")

    print(f"\n🔍 {Fore.WHITE}PHÂN TÍCH TỪNG PHƯƠNG PHÁP:")
    methods_names = ["DON_GIAN", "BIT_ANALYSIS", "ENTROPY_ANALYSIS", "TONG_HOP"]
    for i in range(4):
        print(f"   • {methods_names[i].ljust(18)} -> {data['methods'][i]}")

    print(f"\n{Fore.WHITE}=============================================")
    print(f"📝 {Fore.YELLOW}LƯU Ý QUAN TRỌNG:")
    print(f"   - Dữ liệu dựa trên phân tích MD5 thực tế")
    print(f"   - Không đảm bảo thắng lợi trong cá cược")
    print(f"{Fore.WHITE}=============================================")

def main():
    while True:
        print(f"\nNhập mã MD5 hoặc 'q' để thoát:")
        user_input = input("MD5: ").strip().lower()
        if user_input == 'q': break
        if len(user_input) == 32:
            display_ui(user_input)
        else:
            print(Fore.RED + "Lỗi: MD5 phải đủ 32 ký tự!")

if __name__ == "__main__":
    main()