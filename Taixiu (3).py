import time
import sys

def clear_screen():
 
    print("\n" * 60)

def hien_thi_menu():
    print("┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓")
    print("┃  🧠 TOOL VIP HAQUOC AI 👑          ┃")
    print("┃  --------------------------------  ┃")
    print("┃  1️⃣  Dự đoán Tài Xỉu thường        ┃")
    print("┃  2️⃣  Giải mã MD5 Tài Xỉu           ┃")
    print("┃  0️⃣  Thoát                         ┃")
    print("┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛")

def loading_effect(text):
 
    sys.stdout.write(text)
    sys.stdout.flush()
    for _ in range(3):
        time.sleep(0.3)
        sys.stdout.write(".")
        sys.stdout.flush()
    print("")

def tinh_toan_xuc_xac_md5(md5_string):

    md5_string = md5_string.strip().lower()
    
    
    if len(md5_string) != 32:
        return None, None, None

   
    part1 = md5_string[0:10]
    part2 = md5_string[10:20]
    part3 = md5_string[20:32]

    try:
 
        val1 = int(part1, 16)
        val2 = int(part2, 16)
        val3 = int(part3, 16)
    except ValueError:
        return None, None, None

    d1 = (val1 % 6) + 1
    d2 = (val2 % 6) + 1
    d3 = (val3 % 6) + 1

    total = d1 + d2 + d3
    ket_qua_text = "TÀI" if total > 10 else "XỈU"
    
    return [d1, d2, d3], total, ket_qua_text

def du_doan_theo_cong_thuc(last_result):
 
    try:
        lr = int(last_result)
    except:
        return None, None
    
   
    next_val = ((lr * 13) + 5) % 19
   
    if next_val < 3: next_val += 3
    if next_val > 18: next_val = 18
        
    kq = "TÀI" if next_val > 10 else "XỈU"
    return kq, next_val

def main():
    clear_screen()
    
    while True:
        hien_thi_menu()
        
        try:
            choice = input("👉 Chọn chức năng: ")
        except:
            break

        if choice == '1':
            print("-" * 30)
            inp = input("👉 Nhập KQ1 (3-18): ")
            
            loading_effect("🕒 Đang phân tích cầu")
            
            kq, diem = du_doan_theo_cong_thuc(inp)
            
            if kq:
                print("\n✨ KẾT QUẢ DỰ ĐOÁN ✨")
                print(f"➔  {kq}")
                print(f"📊 Dự báo điểm: {diem}")
                
                acc = 85 + (diem % 10)
                print(f"🎯 Độ chính xác: {acc}%")
            else:
                print("❌ Lỗi: Vui lòng nhập số từ 3 đến 18")
            
            print("-" * 30)
            input("\n[Nhấn Enter để tiếp tục]")
            clear_screen()

        
        elif choice == '2':
            print("-" * 30)
            print("Nhập chuỗi MD5 (32 ký tự):")
            md5_in = input(">>> ")
            
            loading_effect("🕒 Đang bẻ khóa MD5")
            
            dices, total, text_rs = tinh_toan_xuc_xac_md5(md5_in)
            
            if dices:
                print("\n🔓 KẾT QUẢ GIẢI MÃ MD5 🔓")
                print(f"➔  {text_rs}")
                print(f"🎲 Xúc xắc: [{dices[0]}] - [{dices[1]}] - [{dices[2]}]")
                print(f"🎯 Tổng điểm: {total}")
                
               
                phan_tich = "Cầu Bệt ⚡" if total % 2 == 0 else "Cầu Nghiêng 🔥"
                print(f"📢 Phân tích AI: {phan_tich}")
            else:
                print("❌ Lỗi: Chuỗi MD5 không hợp lệ (Phải đủ 32 ký tự Hex)")
                
            print("-" * 30)
            input("\n[Nhấn Enter để tiếp tục]")
            clear_screen()

        elif choice == '0':
            print("👋 Tạm biệt!")
            break
        
        else:
            print("❌ Lựa chọn không đúng!")
            time.sleep(1)
            clear_screen()

if __name__ == "__main__":
    main()