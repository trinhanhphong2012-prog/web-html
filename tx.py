import re
import time
from collections import Counter, defaultdict

def is_md5(md5_input):
    return len(md5_input) == 32 and re.match(r"^[0-9a-fA-F]{32}$", md5_input)

# ===============================
# 🔮 1. Dự đoán theo MD5 thông minh
# ===============================
def predict_tai_xiu_from_md5(md5_input):
    if not is_md5(md5_input):
        return None

    x = int(md5_input, 16)
    bin_x = bin(x)[2:]
    tail_sum = sum(int(c, 16) for c in md5_input[-8:])
    ones_count = bin_x.count("1")
    middle = int(md5_input[15], 16)
    entropy = len(set(md5_input))  # độ đa dạng ký tự
    parity = (sum(int(c, 16) for c in md5_input[:8]) + entropy) % 2

    score = (tail_sum + ones_count + middle + parity * 3) % 18

    if score < 10:
        return "Xỉu"
    else:
        return "Tài"

# ===============================
# 📈 2. Dự đoán theo chuỗi (Markov + Xu hướng)
# ===============================
def predict_from_history(history):
    history = history.upper().replace(" ", "").replace(",", "")
    history = history.replace("TAI", "T").replace("XIU", "X")

    if len(history) < 4:
        return "⚠️ Cần ít nhất 4 kết quả để phân tích!"

    freq = Counter(history)
    p_tai = freq["T"] / len(history)
    p_xiu = freq["X"] / len(history)

    last = history[-1]
    streak = 1
    for i in range(len(history) - 2, -1, -1):
        if history[i] == last:
            streak += 1
        else:
            break

    # Markov bậc 2
    last3 = history[-3:]
    markov2 = defaultdict(Counter)
    for i in range(len(history) - 3):
        seq = history[i:i+3]
        markov2[seq[:2]][seq[2]] += 1

    next_guess = None
    if last3[:2] in markov2:
        next_guess = markov2[last3[:2]].most_common(1)[0][0]
    else:
        # fallback Markov bậc 1
        markov1 = defaultdict(Counter)
        for i in range(len(history) - 2):
            pair = history[i:i+2]
            markov1[pair[0]][pair[1]] += 1
        if last in markov1:
            next_guess = markov1[last].most_common(1)[0][0]

    # Nếu không có pattern → dựa vào tần suất và chuỗi
    if not next_guess:
        if streak >= 3:
            next_guess = "X" if last == "T" else "T"  # đảo chiều sau chuỗi dài
        else:
            next_guess = "T" if p_tai >= p_xiu else "X"

    return "Tài" if next_guess == "T" else "Xỉu"

# ===============================
# 🧩 3. Kết hợp đa thuật toán (ensemble)
# ===============================
def ensemble_predict(md5_input, history):
    votes = []

    if is_md5(md5_input):
        votes.append(predict_tai_xiu_from_md5(md5_input))

    if history:
        votes.append(predict_from_history(history))

    if len(votes) == 1:
        return votes[0]
    if len(votes) == 0:
        return "Không đủ dữ liệu"

    # Bình chọn đa số
    count = Counter(votes)
    if count["Tài"] == count["Xỉu"]:
        return votes[-1]  # ưu tiên dự đoán mới nhất
    return count.most_common(1)[0][0]

# ===============================
# 🚀 Giao diện người dùng CLI
# ===============================
def main():
    print("🎲 Tool AI Dự Đoán Tài/Xỉu Nâng Cấp")
    print("Nhập mã MD5 và/hoặc chuỗi lịch sử T/X để phân tích.")
    print("Gõ 'out' để thoát.\n")

    while True:
        user_input = input("@thanquanmst ➤ Nhập MD5 hoặc chuỗi: ").strip()
        if user_input.lower() == "out":
            print("👋 Kết thúc.")
            break

        time.sleep(0.2)
        if is_md5(user_input):
            result = predict_tai_xiu_from_md5(user_input)
            print(f"🔢 MD5 → Dự đoán: {result}\n")
        else:
            result = predict_from_history(user_input)
            print(f"📊 Chuỗi → Dự đoán tiếp theo: {result}\n")

if __name__ == "__main__":
    main()
