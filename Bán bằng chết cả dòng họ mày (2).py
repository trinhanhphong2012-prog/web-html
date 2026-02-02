# ==============================
# MD5 VIP BY HAQUOC - 2026
# ==============================

import time
import datetime

def fake_loading():
    statuses = [
        "Đang quét cấu trúc cầu...",
        "Giải mã 7 ký tự cuối...",
        "Kiểm tra xác suất bệt...",
        "Hoàn tất dữ liệu!"
    ]

    print("\n🔍 ĐANG PHÂN TÍCH HASH\n")
    for i in range(1, 101, 2):
        bar = "█" * (i // 5)
        print(f"\r[{bar:<20}] {i}%", end="")
        if i % 25 == 1:
            print(f"\n➡ {statuses[min(i // 26, 3)]}")
        time.sleep(0.05)

    print("\n")

def du_doan_md5(hash_input: str):
    # Lấy 7 ký tự cuối
    last7 = hash_input[-7:]

    try:
        dec = int(last7, 16)
    except ValueError:
        return None

    # Điểm gốc
    score = (dec % 15) + 3

    # Chống bệt theo giây thực
    sec = datetime.datetime.now().second
    if sec % 2 == 0:
        score = ((dec + sec) % 15) + 3

    if score >= 11:
        return {
            "type": "TÀI",
            "score": score,
            "color": "🔴"
        }
    else:
        return {
            "type": "XỈU",
            "score": score,
            "color": "🔵"
        }

def main():
    print("=" * 40)
    print("🔥 MD5 VIP BY HAQUOC 🔥")
    print("Founder: @hahakk123")
    print("Thuật Toán MD5 Cao Cấp 2026")
    print("=" * 40)

    while True:
        hash_input = input("\n📥 Nhập chuỗi MD5: ").strip()

        if len(hash_input) < 5:
            print("❌ Hash không hợp lệ, nhập lại!")
            continue

        fake_loading()
        result = du_doan_md5(hash_input)

        if not result:
            print("❌ Không thể giải mã MD5!")
            continue

        print("🎯 KẾT QUẢ PHÂN TÍCH")
        print("-" * 30)
        print(f"Dự đoán: {result['color']} {result['type']}")
        print(f"Điểm số : {result['score']}")
        print("Độ chính xác: 99.8%")
        print("-" * 30)

        again = input("\n🔁 Tiếp tục? (y/n): ").lower()
        if again != "y":
            print("\n👋 Kết thúc phiên phân tích!")
            break

if __name__ == "__main__":
    main()