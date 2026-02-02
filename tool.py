import hashlib
from collections import deque
import os
import time
import sys

# === Cấu hình ===
ACCESS_PASSWORD = "1235679"
history = deque(maxlen=100)
correct_predictions = {"Tài": 0, "Xỉu": 0}
total_predictions = {"Tài": 0, "Xỉu": 0}


# === Giao diện ===
def clear_screen():
    try:
        os.system("cls" if os.name == "nt" else "clear")
    except:
        pass


def supports_ansi():
    return sys.stdout.isatty() and os.name != "nt"


USE_COLOR = supports_ansi()


def colored(text, color_code):
    return f"\033[{color_code}m{text}\033[0m" if USE_COLOR else text


def banner():
    print("=" * 50)
    print("🎯  DỰ ĐOÁN TÀI XỈU TỪ MÃ MD5 - by @kewmeomeo")
    print("=" * 50)


# === Dự đoán Tài/Xỉu ===
def md5_to_number(md5_hash: str) -> int:
    return int(md5_hash, 16)


def determine_result(md5_hash: str) -> str:
    number = md5_to_number(md5_hash)
    dice = [(number >> (i * 8)) % 6 + 1 for i in range(3)]
    return "Tài" if sum(dice) >= 11 else "Xỉu"


def update_accuracy(predicted, actual):
    if predicted == actual:
        correct_predictions[predicted] += 1
    total_predictions[predicted] += 1
    history.append((predicted, actual))


def get_accuracy():
    acc = {}
    for key in ["Tài", "Xỉu"]:
        total = total_predictions[key]
        correct = correct_predictions[key]
        acc[key] = round((correct / total) * 100, 2) if total else 0.0
    return acc


def print_stats():
    acc = get_accuracy()
    print(colored("\n📊 Thống kê độ chính xác:", "94"))
    for key in ["Tài", "Xỉu"]:
        line = f"   - {key}: {acc[key]}% ({correct_predictions[key]}/{total_predictions[key]})"
        print(colored(line, "96"))


def print_recent_history():
    if not history:
        return
    print(colored("\n🕒 Lịch sử gần nhất:", "93"))
    for i, (pred, act) in enumerate(list(history)[-5:], 1):
        icon = "✅" if pred == act else "❌"
        color = "92" if pred == act else "91"
        print(colored(f"   {i}. Dự đoán: {pred} | Thực tế: {act} {icon}", color))


# === Chương trình chính ===
def main():
    clear_screen()
    banner()
    print("🔐 Vui lòng nhập key để sử dụng tool!")
    user_key = input("🔑 Nhập key: ").strip()

    if user_key != ACCESS_PASSWORD:
        print(colored("❌ Key không đúng. Truy cập bị từ chối!", "91"))
        return

    print(colored("\n✅ Đăng nhập thành công! Chào mừng bạn!", "92"))
    time.sleep(1)

    while True:
        clear_screen()
        banner()
        md5 = (
            input(colored("🔹 Nhập mã MD5 (hoặc 'exit' để thoát): ", "96"))
            .strip()
            .lower()
        )

        if md5 == "exit":
            print(colored("🚪 Thoát tool. Hẹn gặp lại!", "90"))
            break

        if len(md5) != 32 or not all(c in "0123456789abcdef" for c in md5):
            print(colored("⚠️ Mã MD5 không hợp lệ! Vui lòng nhập lại.", "91"))
            time.sleep(2)
            continue

        predicted = determine_result(md5)
        print(colored(f"🎲 Dự đoán: {predicted}", "95"))

        actual = (
            input(colored("✅ Kết quả thực tế (Tài/Xỉu hoặc Enter để bỏ qua): ", "94"))
            .strip()
            .capitalize()
        )
        if actual in ["Tài", "Xỉu"]:
            update_accuracy(predicted, actual)
            print_stats()
            print_recent_history()
        else:
            print(colored("ℹ️ Bỏ qua cập nhật kết quả.", "90"))

        # Dừng nhẹ để người dùng đọc, sau đó tự chạy tiếp
        time.sleep(3)


if __name__ == "__main__":
    main()