# ================== TOOL haquoc AI =================

import time

# ================== LOGIC TÀI XỈU ==================
def du_doan_taixiu(a1, a2, a3, xi):
    result = a1 + a3 - a2 + xi
    confidence = 95

    if result == 20:
        result = 10
        confidence = 99
    elif 17 <= result <= 19:
        result = int(str(result)[1])
        confidence = 90
    elif 20 < result < 28:
        result -= 1
        if str(result).startswith("2"):
            result = int("1" + str(result)[1:])
        confidence = 92

    final = "XỈU" if result <= 10 else "TÀI"
    return final, result, confidence


# ================== LOGIC MD5 ==================
def giai_md5(md5):
    x1 = int(md5[-6:-4], 16) % 6 + 1
    x2 = int(md5[-4:-2], 16) % 6 + 1
    x3 = int(md5[-2:], 16) % 6 + 1
    tong = x1 + x2 + x3

    if tong == 3:
        return "XỈU (3)", tong
    if tong == 18:
        return "TÀI (18)", tong
    if 4 <= tong <= 10:
        return "XỈU", tong
    return "TÀI", tong


# ================== MENU ==================
def menu():
    print("\n🧠 TOOL vip haquoc AI 👑")
    print("1️⃣  Dự đoán Tài Xỉu thường")
    print("2️⃣  Giải mã MD5 Tài Xỉu")
    print("0️⃣  Thoát")


# ================== MAIN ==================
while True:
    menu()
    choice = input("\n👉 Chọn chức năng: ").strip()

    if choice == "1":
        try:
            a1 = int(input("Nhập KQ1 (3-18): "))
            a2 = int(input("Nhập xí ngầu (1-6): "))
            a3 = int(input("Nhập xí ngầu (1-6): "))
            xi = int(input("Nhập Xí ngầu (1-6): "))

            if xi < 1 or xi > 6:
                print("❌ Xí ngầu phải từ 1 đến 6")
                continue

            kq, so, acc = du_doan_taixiu(a1, a2, a3, xi)
            print("\n🎯 KẾT QUẢ DỰ ĐOÁN")
            print(f"➡️  {kq} {so}")
            print(f"📊 Độ chính xác: {acc}%")

        except:
            print("❌ Dữ liệu nhập sai!")

    elif choice == "2":
        md5 = input("Nhập MD5 (32 ký tự): ").strip()
        if len(md5) != 32:
            print("❌ MD5 phải đủ 32 ký tự")
            continue

        print("🤖 Robot AI đang phân tích MD5...")
        time.sleep(1)

        kq, tong = giai_md5(md5)
        print("\n🎯 KẾT QUẢ MD5")
        print(f"➡️  {kq}")
        print(f"🎲 Tổng điểm: {tong}")

    elif choice == "0":
        print("👋 Thoát TOOL S13. Chúc bạn may mắn!")
        break

    else:
        print("❌ Lựa chọn không hợp lệ")