# ===============================
# ===============================

import hashlib
import json
import os
import random

HISTORY_FILE = "history.json"
BIAS_FILE = "bias.txt"

# ---------- LOAD DATA ----------
def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as f:
            return json.load(f)
    return []

def save_history(h):
    with open(HISTORY_FILE, "w") as f:
        json.dump(h, f, indent=2)

def load_bias():
    if os.path.exists(BIAS_FILE):
        return int(open(BIAS_FILE).read())
    return 0

def save_bias(b):
    open(BIAS_FILE, "w").write(str(b))

history = load_history()
bias = load_bias()
last_result = None

# ---------- CORE LOGIC ----------
def gen_md5(text):
    return hashlib.md5(text.encode()).hexdigest()

def md5_to_bits(md5):
    bits = ""
    for c in md5:
        bits += bin(int(c, 16))[2:].zfill(4)
    return bits

def scan_bits(bits):
    ones = bits.count("1")
    zeros = bits.count("0")
    return ones, zeros

def roll_by_result(result):
    while True:
        d1 = random.randint(1, 6)
        d2 = random.randint(1, 6)
        d3 = random.randint(1, 6)
        t = d1 + d2 + d3
        if (result == "TÀI" and t >= 11) or (result == "XỈU" and t <= 10):
            return d1, d2, d3, t

# ---------- MAIN ----------
def predict(md5):
    global last_result, history

    bits = md5_to_bits(md5)
    ones, zeros = scan_bits(bits)
    score = ones - zeros + bias
    result = "TÀI" if score >= 0 else "XỈU"

    d1, d2, d3, total = roll_by_result(result)

    print("\n====== KẾT QUẢ ======")
    print(f"BIT1: {ones} | BIT0: {zeros} | bias: {bias}")
    print(f"XÚC XẮC: {d1} {d2} {d3} = {total}")
    print(f"➡️  KẾT QUẢ: {result}")

    last_result = result

    history.insert(0, {
        "md5": md5,
        "ones": ones,
        "zeros": zeros,
        "total": total,
        "result": result
    })
    history[:] = history[:8]
    save_history(history)

def feedback(ok):
    global bias
    if not last_result:
        return
    if ok:
        bias += 1 if last_result == "TÀI" else -1
    else:
        bias -= 1 if last_result == "TÀI" else -1
    bias = max(-6, min(6, bias))
    save_bias(bias)
    print(f"🤖 AI đã học → bias = {bias}")

def show_history():
    print("\n===== LỊCH SỬ =====")
    for i in history:
        print(f"MD5: {i['md5']}")
        print(f"Bit1:{i['ones']} | Bit0:{i['zeros']}")
        print(f"Tổng:{i['total']} → {i['result']}")
        print("-" * 20)

# ---------- UI LOOP ----------
while True:
    print("\n===== HA QUOC TOOL VIP =====")
    print("1. Nhập MÃ PHIÊN → sinh MD5")
    print("2. Nhập MD5 → Dự đoán")
    print("3. Đánh giá ĐÚNG")
    print("4. Đánh giá SAI")
    print("5. Xem lịch sử")
    print("0. Thoát")

    c = input("Chọn: ")

    if c == "1":
        s = input("Nhập mã phiên: ")
        print("MD5 =", gen_md5(s))

    elif c == "2":
        md5 = input("Nhập MD5: ").strip()
        if len(md5) != 32:
            print("❌ MD5 không hợp lệ")
        else:
            predict(md5)

    elif c == "3":
        feedback(True)

    elif c == "4":
        feedback(False)

    elif c == "5":
        show_history()

    elif c == "0":
        break