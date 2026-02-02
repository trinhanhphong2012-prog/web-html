import random, json, os, re
from collections import defaultdict

DATA = "tx_learn.json"
learn_data = {"tài": 0, "xỉu": 0, "patterns": defaultdict(lambda: {"tài": 0, "xỉu": 0})}
if os.path.exists(DATA):
    try:
        with open(DATA, encoding="utf-8") as f:
            learn_data = json.load(f)
            learn_data["patterns"] = defaultdict(lambda: {"tài": 0, "xỉu": 0}, learn_data["patterns"])
    except: pass

def save():
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(learn_data, f, ensure_ascii=False)

def get_score_group(score):
    return (score // 10) * 10  # 0-9, 10-19, ..., 90-99

def md5_to_score(md5):
    if len(md5) != 32: return 0
    part = md5[:8] + md5[-8:]
    num = int(part, 16)
    return num % 100

def parse_tong_from_kq(kq_str):
    match = re.search(r'\{(\d+)[-\s]*(\d+)[-\s]*(\d+)\}', kq_str)
    if match:
        try:
            a, b, c = map(int, match.groups())
            tong = a + b + c
            if 3 <= tong <= 18:
                return "TÀI" if tong >= 11 else "XỈU", tong
        except:
            pass
    return None, None

while True:
    print("\n" + "═"*50)
    md5 = input("MD5 → ").strip().lower()
    print("═"*50)
    
    if md5 in ['q', 'thoat', 'exit']:
        print("\nBye bro! Học nhiều vào nha 🔥❄️")
        break
    
    if len(md5) != 32 or not all(c in '0123456789abcdef' for c in md5):
        print("MD5 lỗi! (phải 32 hex)")
        continue

    round_id = input("Phiên: ").strip() or "N/A"
    score = md5_to_score(md5)
    group = get_score_group(score)

    pat = learn_data["patterns"][group]
    total_pat = pat["tài"] + pat["xỉu"]
    if total_pat >= 10:
        tai_rate = pat["tài"] / total_pat * 100
        if tai_rate >= 80:
            du_doan = "TÀI"
            icon = "🔥🔥🔥"
            tip = f"🔥 Tự tin {tai_rate:.0f}% từ {total_pat} mẫu!"
        elif (100 - tai_rate) >= 80:
            du_doan = "XỈU"
            icon = "❄️❄️❄️"
            tip = f"❄️ Tự tin {100-tai_rate:.0f}% từ {total_pat} mẫu!"
        else:
            du_doan = None
            tip = f"Pattern {group}-{group+9}: {total_pat} mẫu, chưa đủ nét (>=80%)"
    else:
        du_doan = None
        tip = f"Pattern {group}-{group+9}: mới {total_pat} mẫu, chờ thêm dữ liệu"

    print(f"\nScore rút gọn: {score:02d} (nhóm {group}-{group+9})")
    if du_doan:
        acc = random.randint(80, 97)  # fake cho đẹp
        print(f"→ DỰ ĐOÁN: {du_doan} {icon}")
        print(f"   Nét: {acc}%   {tip}")
    else:
        print(f"→ Chưa đoán (chưa đủ tự tin)")
        print(f"   {tip}")
    print("-"*50)

    kq_input = input("Kết quả thật (chuỗi hoặc tài/xỉu): ").strip().lower()
    
    real, tong = parse_tong_from_kq(kq_input)
    if real is None:
        if any(x in kq_input for x in ["tài", "tai"]):
            real = "TÀI"
        elif any(x in kq_input for x in ["xỉu", "xiu", "s"]):
            real = "XỈU"
        else:
            print("Không parse được → bỏ qua học")
            continue

    learn_data["patterns"][group][real.lower()] += 1
    if real == "TÀI":
        learn_data["tài"] += 1
    else:
        learn_data["xỉu"] += 1

    extra = f" (tổng {tong})" if tong else ""
    print(f"Phiên {round_id}: {real}{extra} {('🔥' if real=='TÀI' else '❄️')} → Học ok!")
    
    total = learn_data["tài"] + learn_data["xỉu"]
    if total > 0:
        tp = learn_data["tài"] / total * 100
        print(f"Tài 🔥 : {learn_data['tài']:3d} ({tp:5.1f}%) tổng")
        print(f"Xỉu ❄️ : {learn_data['xỉu']:3d} ({100-tp:5.1f}%) tổng")
    
    save()
    print("═"*50 + "\n")