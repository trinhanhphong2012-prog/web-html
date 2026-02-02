import requests

url = "https://thuetoolvip.site/api_hitclub_proxy.php"

params = {
    "type": "md5_lichsu" 
}

headers = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Mobile Safari/537.36",
    "Accept": "*/*",
    "Accept-Language": "vi-VN,vi;q=0.9",
    "Referer": "https://thuetoolvip.site/?page=hitclub_prediction",
    "Cookie": "thuetoolvip_visited=true; PHPSESSID=95rj9t31ck2ernb406m71af7h0", # Copy từ DevTools của bạn
    "X-Requested-With": "XMLHttpRequest"
}

def fetch_data():
    try:
        response = requests.get(url, params=params, headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            print("Dữ liệu nhận được:")
            print(data)
        else:
            print(f"Lỗi HTTP: {response.status_code}")
            print("Nội dung phản hồi:", response.text)
            
    except Exception as e:
        print(f"Đã xảy ra lỗi khi kết nối: {e}")

if __name__ == "__main__":
    fetch_data()
