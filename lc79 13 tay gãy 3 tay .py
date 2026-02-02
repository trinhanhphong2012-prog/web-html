import sys, math, hashlib, random
from collections import Counter, deque

# =========================
# TIỆN ÍCH
# =========================

def valid_md5(md5):
    return len(md5)==32 and all(c in "0123456789abcdef" for c in md5)

def entropy_hex(h):
    f=Counter(h)
    n=len(h)
    return -sum((v/n)*math.log2(v/n) for v in f.values())

def bit_density(md5):
    bits=bin(int(md5,16))[2:].zfill(128)
    return bits.count("1")/128

def hex_energy(md5):
    return sum(int(c,16) for c in md5)

# =========================
# MD5 FORMULA MỚI
# =========================

def f2(md5):
    a=int(md5[:8],16); b=int(md5[8:16],16)
    c=int(md5[16:24],16); d=int(md5[24:],16)
    return ((a^b)+(c&d)-(a|d)) ^ ((b+c)<<(a&3))

def f3(md5):
    x=int(md5[:16],16); y=int(md5[16:],16)
    return (x*y + (x^y) + (x&y)) & 0xffffffff

def f4(md5):
    h=hashlib.sha256(md5.encode()).hexdigest()
    return int(h[:16],16) ^ int(md5[8:24],16)

def f5(md5):
    h=hashlib.sha1(md5.encode()).hexdigest()
    return int(h[:12],16) + int(md5[12:20],16)

def f6(md5):
    return int(md5[:8],16) ^ int(md5[24:],16)

def f7(md5):
    return sum(int(c,16)**2 for c in md5)

# =========================
# THUẬT TOÁN PHÂN TÍCH
# =========================

def odd_even(md5):
    return sum(int(c,16)%2 for c in md5)-16

def runlen(md5):
    r=m=1
    for i in range(1,32):
        if md5[i]==md5[i-1]:
            r+=1; m=max(m,r)
        else: r=1
    return m

def gradient(md5):
    v=[int(c,16) for c in md5]
    return sum(v[i+1]-v[i] for i in range(31))

def byte_xor(md5):
    b=[int(md5[i:i+2],16) for i in range(0,32,2)]
    x=0
    for i in b: x^=i
    return x

def high_low(md5):
    return sum(c in "89abcdef" for c in md5)-16

def mirror(md5):
    return int(md5[:16],16)^int(md5[16:],16)

def prime_sum(md5):
    return sum(int(c,16) for c in md5 if int(c,16) in [2,3,5,7,11,13])

# =========================
# ADAPTIVE AI CORE
# =========================

history = deque(maxlen=40)

def vote(val, weight):
    return ("TÀI",weight) if val%2==0 else ("XỈU",weight)

def predict(md5):
    tai=xiu=0

    features=[
        (int(entropy_hex(md5)*100),3),
        (int(bit_density(md5)*100),3),
        (hex_energy(md5),3),

        (f2(md5),4),(f3(md5),4),(f4(md5),5),
        (f5(md5),4),(f6(md5),4),(f7(md5),3),

        (odd_even(md5),3),
        (runlen(md5),2),
        (gradient(md5),3),
        (byte_xor(md5),4),
        (high_low(md5),3),
        (mirror(md5),4),
        (prime_sum(md5),3)
    ]

    for v,w in features:
        side,wt = vote(abs(v),w)
        if side=="TÀI": tai+=wt
        else: xiu+=wt

    # === CHỐNG THIÊN LỆCH ===
    recent=list(history)
    if recent.count("TÀI") > recent.count("XỈU")+5:
        xiu+=6
    if recent.count("XỈU") > recent.count("TÀI")+5:
        tai+=6

    # === NHIỄU NGẪU NHIÊN NHẸ ===
    tai+=random.uniform(-1.5,1.5)
    xiu+=random.uniform(-1.5,1.5)

    total=tai+xiu
    tai_pct=round(tai/total*100,1)
    xiu_pct=round(100-tai_pct,1)

    side="TÀI" if tai_pct>xiu_pct else "XỈU"
    history.append(side)

    return side,tai_pct,xiu_pct

# =========================
# MAIN
# =========================

def main():
    print("🔥 MD5 SICBO SMART ENGINE V5 🔥")
    while True:
        md5=input("Nhập MD5 (-1 thoát): ").strip().lower()
        if md5=="-1": sys.exit()
        if not valid_md5(md5):
            print("❌ MD5 sai!\n"); continue

        side,tai,xiu=predict(md5)
        print(f"\nTÀI: {tai}% | XỈU: {xiu}%")
        print(f"👉 Gợi ý: {side}\n")

if __name__=="__main__":
    main()