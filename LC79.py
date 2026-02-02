import time
import sys

def phan_tich_md5(md5_hash):
    if len(md5_hash) != 32:
        return "Mã MD5 Sai"

    print("phân tích chuỗi hash....", end="")
    for i in range(3):
        time.sleep(0.3)
        print(".", end="", flush=True)
    print("\n")

    last_char = md5_hash[-1].lower()
    
    tai_chars = ['0', '2', '4', '6', '8', 'a', 'c', 'e']
    xiu_chars = ['1', '3', '5', '7', '9', 'b', 'd', 'f']

    if last_char in tai_chars:
        return "DỰ ĐOÁN: TÀI"
    else:
        return "DỰ ĐOÁN: XỈU"

while True:
    input_md5 = input("\nNhập mã MD5 phiên mới: ").strip()
    
    if not input_md5:
        print("không để trống")
        continue
        
    ket_qua = phan_tich_md5(input_md5)
    print(ket_qua)
    print("-" * 40)
