import hashlib
import random
import math
import sys
import time


def slow(text, d=0.015):
    for c in text:
        sys.stdout.write(c)
        sys.stdout.flush()
        time.sleep(d)
    print()

def entropy(s):
    freq = {}
    for c in s:
        freq[c] = freq.get(c, 0) + 1
    ent = 0
    for k in freq:
        p = freq[k] / len(s)
        ent -= p * math.log2(p)
    return round(ent, 3)


def hash_seed_filter(h):
    seed = int(h[:16], 16)
    random.seed(seed)
    tai = random.uniform(50, 80)
    return tai, 100 - tai

def trend_bias_filter(tai, xiu):
    bias = random.uniform(-5, 5)
    tai = max(0, min(100, tai + bias))
    return tai, 100 - tai

def entropy_filter(h, tai, xiu):
    e = entropy(h)
    if e > 3.7:
        tai += 3
    else:
        xiu += 3
    s = tai + xiu
    return tai * 100 / s, xiu * 100 / s, e

def reverse_filter(tai, xiu):
    reverse = False
    if abs(tai - xiu) > 25:
        reverse = True
        tai, xiu = xiu, tai
    return tai, xiu, reverse

def score_range_filter(tai):
    if tai >= 60:
        return random.sample([15,16,17], 2)
    else:
        return random.sample([11,12,13], 2)

def analyze(hash_value, filters):
    tai, xiu = 50, 50
    confidence = 0
    reverse = False
    ent = None

    if filters["hash"]:
        tai, xiu = hash_seed_filter(hash_value)
        confidence += 25

    if filters["trend"]:
        tai, xiu = trend_bias_filter(tai, xiu)
        confidence += 15

    if filters["entropy"]:
        tai, xiu, ent = entropy_filter(hash_value, tai, xiu)
        confidence += 20

    if filters["reverse"]:
        tai, xiu, reverse = reverse_filter(tai, xiu)
        confidence += 15

    scores = score_range_filter(tai)
    confidence += 10

    suggest = "TÀI" if tai >= xiu else "XỈU"

    return {
        "tai": round(tai,1),
        "xiu": round(xiu,1),
        "suggest": suggest,
        "reverse": "ON" if reverse else "OFF",
        "entropy": ent,
        "scores": scores,
        "confidence": min(confidence, 95)
    }


def main():
    filters = {
        "hash": True,
        "trend": True,
        "entropy": True,
        "reverse": True
    }

    while True:
        print("\n" + "="*42)
        print("🔐 Nhập MD5 / SHA256 (hoặc 'exit')")
        print("⚙️ Filters:", ", ".join([k for k,v in filters.items() if v]))
        print("="*42)

        h = input(">>> Input: ").strip()
        if h.lower() == "exit":
            break
        if len(h) < 32:
            print("❌ Hash không hợp lệ")
            continue

        slow("\n⏳ Running Python...\n")

        r = analyze(h, filters)

        print("📊 KẾT QUẢ")
        print(f"🔵 TÀI : {r['tai']} %")
        print(f"🔴 XỈU : {r['xiu']} %")
        print(f"👉 Gợi ý : {r['suggest']}")
        print(f"🧠 Reverse : {r['reverse']}")
        if r["entropy"]:
            print(f"🧬 Entropy : {r['entropy']}")
        print(f"🎯 Tổng điểm : {', '.join(map(str, r['scores']))}")
        print(f"✅ Confidence : {r['confidence']} %")

if __name__ == "__main__":
    main()
