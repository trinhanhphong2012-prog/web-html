# =================================================
# QUANTUM MD5 – by @hahakk123
# =================================================

import math
import time
import sys

DICE_FACES = ['⚀','⚁','⚂','⚃','⚄','⚅']

# ---------- EFFECT ----------

def slow_print(text, delay=0.015):
    for c in text:
        sys.stdout.write(c)
        sys.stdout.flush()
        time.sleep(delay)
    print()

# ---------- VALIDATION ----------

def is_valid_md5(s):
    return len(s) == 32 and all(c in '0123456789abcdefABCDEF' for c in s)

# ---------- CORE LOGIC (FROM HTML) ----------

def md5_to_dice(md5):
    d1 = int(md5[0:2], 16) % 6 + 1
    d2 = int(md5[2:4], 16) % 6 + 1
    d3 = int(md5[4:6], 16) % 6 + 1
    return d1, d2, d3

def detect_pattern(d1, d2, d3):
    dice = sorted([d1, d2, d3])
    if d1 == d2 == d3:
        return "BÃO"
    if dice[0] + 1 == dice[1] and dice[1] + 1 == dice[2]:
        return "SẢNH"
    if len({d1, d2, d3}) == 2:
        return "CẶP"
    return "KHÔNG"

def shannon_entropy(md5):
    freq = {}
    for c in md5:
        freq[c] = freq.get(c, 0) + 1
    ent = 0
    for v in freq.values():
        p = v / len(md5)
        ent -= p * math.log2(p)
    return ent

def chaos_percent(entropy):
    return (entropy / 4) * 100

def energy_value(md5, entropy):
    hex_sum = sum(int(c, 16) for c in md5)
    return round(hex_sum * entropy)

def ai_probability(md5, is_tai):
    checksum = int(md5[-4:], 16)
    confidence = 60 + (checksum % 35)  # 60–95%
    if is_tai:
        return confidence, 100 - confidence
    else:
        return 100 - confidence, confidence

# ---------- MAIN PROGRAM ----------

def analyze_md5(md5):
    slow_print("🔌 Kết nối Quantum Core...")
    time.sleep(0.3)
    slow_print("📦 Trích xuất Hex Blocks...")
    time.sleep(0.3)

    d1, d2, d3 = md5_to_dice(md5)
    total = d1 + d2 + d3

    result = "TÀI" if total >= 11 else "XỈU"
    is_tai = total >= 11

    pattern = detect_pattern(d1, d2, d3)

    ent = shannon_entropy(md5)
    chaos = chaos_percent(ent)
    energy = energy_value(md5, ent)

    tai_p, xiu_p = ai_probability(md5, is_tai)

    # ---------- OUTPUT ----------
    print("\n================ QUANTUM RESULT ================\n")
    print("XÚC XẮC:", DICE_FACES[d1-1], DICE_FACES[d2-1], DICE_FACES[d3-1])
    print("GIÁ TRỊ :", d1, d2, d3)
    print("TỔNG    :", total)
    print("KẾT QUẢ :", result)
    print("MẪU     :", pattern)
    print("-----------------------------------------------")
    print("ENTROPY :", round(ent, 4))
    print("CHAOS   :", f"{chaos:.2f}%")
    print("ENERGY  :", f"{energy} kEq")
    print("-----------------------------------------------")
    print("AI → TÀI:", f"{tai_p}%")
    print("AI → XỈU:", f"{xiu_p}%")
    print("-----------------------------------------------")
    print("HASH    :", md5)
    print("\n================================================\n")

# ---------- RUN ----------

if __name__ == "__main__":
    print("===== QUANTUM MD5 – by haquoc =====")
    md5 = input("Nhập MD5 (32 ký tự): ").strip()

    if not is_valid_md5(md5):
        print("❌ LỖI: MD5 không hợp lệ")
        sys.exit(1)

    analyze_md5(md5)