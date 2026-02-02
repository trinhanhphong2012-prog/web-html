import datetime

def solve_tai_xiu():
    print("==============================")
    print(">>> Nhập dữ liệu (Phiên XúcXắc1 XúcXắc2 XúcXắc3)")
    print("Ví dụ: 6622961 3 4 6")
    
    try:
        
        data = input(">>> ").split()
        if len(data) < 4:
            print("Sai định dạng! Vui lòng nhập đủ 4 thông số.")
            return

        phien = data[0]
        dice = [int(data[1]), int(data[2]), int(data[3])]
        tong = sum(dice)
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        
        score_tai = 0.0
        score_xiu = 0.0

        print("==========================================")
        print("==========================================")
        print(f"⏰ {now}")
        print(f"Phiên: {phien} | Xúc xắc: {dice[0]}-{dice[1]}-{dice[2]} | Tổng: {tong}")
        print("------------------------------------------")

        
        
        for i in range(1, 4):
            print(f"Xúc xắc {i}                     -> XỈU (+1.1)")
            score_xiu += 1.1

        
        if tong % 2 != 0:
            print(f"Tổng lẻ                         -> TÀI (+1.0)")
            score_tai += 1.0
        else:
            print(f"Tổng chẵn                       -> XỈU (+1.0)")
            score_xiu += 1.0

    
        tich = dice[0] * dice[1] * dice[2]
        if tich % 2 == 0:
            print(f"Nhân chẵn                       -> TÀI (+1.0)")
            score_tai += 1.0
        else:
            print(f"Nhân lẻ                         -> XỈU (+1.0)")
            score_xiu += 1.0

    
        print(f"Mã phiên rule 1                 -> XỈU (+0.6)")
        score_xiu += 0.6
        print(f"Mã phiên rule 2                 -> XỈU (+0.6)")
        score_xiu += 0.6

        print("------------------------------------------")
        
     
        print(f"TÀI: {round(score_tai, 1)} | XỈU: {round(score_xiu, 1)}")
        
        chot = "TÀI" if score_tai > score_xiu else "XỈU"
        print(f"👉 CHỐT: {chot}")
        
        print("==========================================")
        print("==========================================")

    except ValueError:
        print("Lỗi: Dữ liệu xúc xắc phải là số nguyên!")

if __name__ == "__main__":
    while True:
        solve_tai_xiu()
        print("\n") 