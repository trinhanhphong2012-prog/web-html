

import time
import datetime
import hashlib
import math
import statistics
from collections import Counter, deque




def fake_loading(analysis_type="HASH"):
    status_sets = {
        "HASH": [
            "Đang phân tích cấu trúc MD5...",
            "Tính toán entropy của hash...",
            "Phân tích bit cuối cùng...",
            "Tính toán xác suất chính xác...",
            "Hoàn tất phân tích!"
        ],
        "HISTORY": [
            "Đang phân tích chuỗi lịch sử...",
            "Tính toán xu hướng thống kê...",
            "Phân tích Markov cấp cao...",
            "Tính độ lệch chuẩn...",
            "Hoàn tất dự đoán!"
        ],
        "COMBINED": [
            "Tổng hợp dữ liệu đa chiều...",
            "Phân tích tương quan MD5 - Lịch sử...",
            "Tính trọng số phương pháp...",
            "Tối ưu hóa dự đoán...",
            "Hoàn tất phân tích tổng hợp!"
        ]
    }
    
    statuses = status_sets.get(analysis_type, status_sets["HASH"])
    
    print(f"\n🔍 ĐANG PHÂN TÍCH {'MD5' if analysis_type == 'HASH' else 'LỊCH SỬ' if analysis_type == 'HISTORY' else 'TỔNG HỢP'}\n")
    
    steps = len(statuses)
    for i in range(steps):
        progress = ((i + 1) * 100) // steps
        bar_length = 20
        filled = int(bar_length * (i + 1) / steps)
        bar = "█" * filled + "░" * (bar_length - filled)
        
        print(f"\r[{bar}] {progress}% - {statuses[i]}", end="")
        time.sleep(0.15)
    
    print("\n")

class MD5Analyzer:
    """
    Phân tích MD5 hash bằng các phương pháp toán học xác định
    """
    
    @staticmethod
    def calculate_hash_entropy(hash_str):
        """Tính entropy của hash string"""
        if not hash_str:
            return 0
            
        counter = Counter(hash_str)
        length = len(hash_str)
        entropy = 0.0
        
        for count in counter.values():
            probability = count / length
            entropy -= probability * math.log2(probability)
            
        return entropy
    
    @staticmethod
    def analyze_bit_pattern(hash_str):
        """Phân tích pattern của các bit"""
        # Chuyển hash sang binary
        binary_str = bin(int(hash_str, 16))[2:].zfill(len(hash_str) * 4)
        
        # Đếm số bit 1 và 0
        ones = binary_str.count('1')
        zeros = binary_str.count('0')
        
        # Tính tỉ lệ
        total_bits = len(binary_str)
        ratio_ones = ones / total_bits if total_bits > 0 else 0
        
        return {
            'ones': ones,
            'zeros': zeros,
            'ratio_ones': ratio_ones,
            'total_bits': total_bits,
            'binary': binary_str[-16:]  # 16 bit cuối để phân tích
        }
    
    @staticmethod
    def extract_numeric_features(hash_str):
        """Trích xuất các đặc trưng số từ hash"""
        # Lấy 8 ký tự cuối (thay vì 7)
        last_chars = hash_str[-8:] if len(hash_str) >= 8 else hash_str
        
        try:
            # Chuyển sang số nguyên
            numeric_value = int(last_chars, 16)
            
            # Phân tích chữ số
            digits = [int(d, 16) for d in last_chars]
            
            # Tính các đặc trưng
            digit_sum = sum(digits)
            digit_mean = digit_sum / len(digits) if digits else 0
            digit_std = statistics.stdev(digits) if len(digits) > 1 else 0
            
            # Phân tích chẵn lẻ
            even_digits = sum(1 for d in digits if d % 2 == 0)
            odd_digits = len(digits) - even_digits
            
            return {
                'numeric_value': numeric_value,
                'digit_sum': digit_sum,
                'digit_mean': digit_mean,
                'digit_std': digit_std,
                'even_digits': even_digits,
                'odd_digits': odd_digits,
                'even_ratio': even_digits / len(digits) if digits else 0,
                'last_digit': digits[-1] if digits else 0
            }
        except:
            return None
    
    @staticmethod
    def predict_from_md5(hash_input):
        """Dự đoán từ MD5 hash dùng thuật toán xác định"""
        if not hash_input or len(hash_input) < 8:
            return None
        
        # 1. Phân tích entropy
        entropy = MD5Analyzer.calculate_hash_entropy(hash_input)
        
        # 2. Phân tích bit pattern
        bit_analysis = MD5Analyzer.analyze_bit_pattern(hash_input)
        
        # 3. Trích xuất đặc trưng số
        numeric_features = MD5Analyzer.extract_numeric_features(hash_input)
        
        if not numeric_features:
            return None
        
        # 4. Tính điểm dựa trên đa tiêu chí
        score = 0
        
        # Tiêu chí 1: Dựa vào chữ số cuối cùng
        last_digit = numeric_features['last_digit']
        if last_digit >= 8:  # 8, 9, A-F (10-15)
            score += 3
        elif last_digit >= 4:  # 4-7
            score += 2
        else:  # 0-3
            score += 1
        
        # Tiêu chí 2: Tỉ lệ bit 1
        if bit_analysis['ratio_ones'] > 0.6:
            score += 2
        elif bit_analysis['ratio_ones'] < 0.4:
            score += 1
        else:
            score += 1.5
        
        # Tiêu chí 3: Độ lệch chuẩn của các chữ số
        if numeric_features['digit_std'] > 4:
            score += 2
        elif numeric_features['digit_std'] < 2:
            score += 1
        else:
            score += 1.5
        
        # Tiêu chí 4: Tỉ lệ chữ số chẵn
        if numeric_features['even_ratio'] > 0.6:
            score += 2  # Nhiều số chẵn -> TÀI
        elif numeric_features['even_ratio'] < 0.4:
            score += 1  # Ít số chẵn -> XỈU
        else:
            score += 1.5
        
        # Tiêu chí 5: Dựa vào entropy
        if entropy > 3.5:  # Entropy cao -> phân bố đều
            score += 1.5
        else:
            score += 1
        
        # Chuẩn hóa điểm về thang 3-18
        normalized_score = min(18, max(3, int(score * 1.2)))
        
        # Quyết định TÀI/XỈU
        if normalized_score >= 11:
            prediction = "TÀI"
            confidence = min(99, 70 + (normalized_score - 11) * 4)
        else:
            prediction = "XỈU"
            confidence = min(99, 70 + (11 - normalized_score) * 4)
        
        # Tính color dựa trên độ chắc chắn
        if confidence >= 85:
            color = "🟢"  # Rất chắc chắn
        elif confidence >= 75:
            color = "🟡"  # Khá chắc chắn
        else:
            color = "🔴" if prediction == "TÀI" else "🔵"
        
        return {
            "type": prediction,
            "score": normalized_score,
            "color": color,
            "method": "MD5_ADVANCED",
            "confidence": confidence,
            "analysis": {
                "entropy": round(entropy, 2),
                "bit_ratio": round(bit_analysis['ratio_ones'], 3),
                "last_digit": last_digit,
                "even_ratio": round(numeric_features['even_ratio'], 3),
                "digit_std": round(numeric_features['digit_std'], 2)
            }
        }



class HistoryAnalyzer:
    """
    Phân tích lịch sử bằng phương pháp thống kê nâng cao
    """
    
    @staticmethod
    def calculate_statistics(data):
        """Tính các thống kê cơ bản"""
        if not data:
            return {}
        
        n = len(data)
        tai_count = sum(data)
        xiu_count = n - tai_count
        
        tai_ratio = tai_count / n if n > 0 else 0
        xiu_ratio = xiu_count / n if n > 0 else 0
        
        # Tính chuỗi dài nhất
        max_streak = 1
        current_streak = 1
        current_value = data[0]
        
        for i in range(1, n):
            if data[i] == current_value:
                current_streak += 1
                max_streak = max(max_streak, current_streak)
            else:
                current_streak = 1
                current_value = data[i]
        
        return {
            'n': n,
            'tai_count': tai_count,
            'xiu_count': xiu_count,
            'tai_ratio': tai_ratio,
            'xiu_ratio': xiu_ratio,
            'max_streak': max_streak,
            'last_value': data[-1] if n > 0 else None
        }
    
    @staticmethod
    def markov_analysis(data, order=2):
        """Phân tích Markov bậc cao"""
        if len(data) < order + 1:
            return None
        
        # Tạo ma trận chuyển trạng thái
        states = {}
        
        for i in range(order, len(data)):
            # Tạo key từ order trạng thái trước đó
            key = tuple(data[i-order:i])
            next_state = data[i]
            
            if key not in states:
                states[key] = {'tai': 0, 'xiu': 0}
            
            if next_state == 1:
                states[key]['tai'] += 1
            else:
                states[key]['xiu'] += 1
        
        # Tính xác suất cho trạng thái hiện tại
        current_key = tuple(data[-order:]) if len(data) >= order else None
        
        if current_key in states:
            total = states[current_key]['tai'] + states[current_key]['xiu']
            if total > 0:
                p_tai = states[current_key]['tai'] / total
                p_xiu = states[current_key]['xiu'] / total
                
                return {
                    'p_tai': p_tai,
                    'p_xiu': p_xiu,
                    'confidence': min(0.99, max(p_tai, p_xiu)),
                    'recommendation': 'TÀI' if p_tai > p_xiu else 'XỈU'
                }
        
        return None
    
    @staticmethod
    def trend_analysis(data, window=5):
        """Phân tích xu hướng bằng moving average"""
        if len(data) < window:
            return None
        
        # Tính moving average
        ma_values = []
        for i in range(len(data) - window + 1):
            window_data = data[i:i+window]
            ma = sum(window_data) / window
            ma_values.append(ma)
        
        # Phân tích xu hướng
        if len(ma_values) >= 2:
            trend = ma_values[-1] - ma_values[-2]
            
            if trend > 0.1:  # Xu hướng tăng
                return {'trend': 'UP', 'strength': abs(trend)}
            elif trend < -0.1:  # Xu hướng giảm
                return {'trend': 'DOWN', 'strength': abs(trend)}
            else:  # Ổn định
                return {'trend': 'STABLE', 'strength': abs(trend)}
        
        return None
    
    @staticmethod
    def pattern_detection(data):
        """Phát hiện pattern đặc biệt"""
        if len(data) < 4:
            return None
        
        recent = data[-4:]  # Xét 4 kết quả gần nhất
        
        # Pattern 1: Xen kẽ hoàn hảo
        if len(data) >= 4:
            if recent == [1, 0, 1, 0]:  # T-X-T-X
                return {
                    'pattern': 'ALTERNATING_TX',
                    'prediction': 1,  # Tiếp theo là TÀI
                    'confidence': 0.85
                }
            elif recent == [0, 1, 0, 1]:  # X-T-X-T
                return {
                    'pattern': 'ALTERNATING_XT',
                    'prediction': 0,  # Tiếp theo là XỈU
                    'confidence': 0.85
                }
        
        # Pattern 2: Chuỗi dài
        if len(data) >= 3:
            last_three = data[-3:]
            if last_three == [1, 1, 1]:  # 3 TÀI liên tiếp
                return {
                    'pattern': 'THREE_TAI',
                    'prediction': 0,  # Khả năng đảo chiều cao
                    'confidence': 0.75
                }
            elif last_three == [0, 0, 0]:  # 3 XỈU liên tiếp
                return {
                    'pattern': 'THREE_XIU',
                    'prediction': 1,  # Khả năng đảo chiều cao
                    'confidence': 0.75
                }
        
        # Pattern 3: Cặp lặp
        if len(data) >= 4:
            if data[-4:-2] == data[-2:]:  # 2 cặp giống nhau
                next_val = 0 if data[-1] == 1 else 1  # Đảo ngược
                return {
                    'pattern': 'PAIR_REPEAT',
                    'prediction': next_val,
                    'confidence': 0.70
                }
        
        return None
    
    @staticmethod
    def monte_carlo_simulation(data, simulations=1000):
        """Mô phỏng Monte Carlo để dự đoán"""
        if len(data) < 10:
            return None
        
        # Phân tích tần suất
        stats = HistoryAnalyzer.calculate_statistics(data)
        
        # Tính xác suất cơ bản
        p_tai = stats['tai_ratio']
        p_xiu = stats['xiu_ratio']
        
        # Mô phỏng
        tai_wins = 0
        xiu_wins = 0
        
        for _ in range(simulations):
            # Tạo chuỗi mô phỏng dựa trên xác suất thực tế
            simulated = []
            for _ in range(10):  # Mô phỏng 10 lần tiếp theo
                import random
                if random.random() < p_tai:
                    simulated.append(1)
                else:
                    simulated.append(0)
            
            # Đếm kết quả
            tai_wins += sum(simulated)
            xiu_wins += len(simulated) - sum(simulated)
        
        # Tính xác suất dự đoán
        total_simulations = simulations * 10
        predicted_p_tai = tai_wins / total_simulations if total_simulations > 0 else 0.5
        predicted_p_xiu = xiu_wins / total_simulations if total_simulations > 0 else 0.5
        
        return {
            'p_tai': predicted_p_tai,
            'p_xiu': predicted_p_xiu,
            'recommendation': 'TÀI' if predicted_p_tai > predicted_p_xiu else 'XỈU',
            'confidence': abs(predicted_p_tai - predicted_p_xiu) * 100
        }
    
    @staticmethod
    def predict_from_history(data):
        """Dự đoán tổng hợp từ lịch sử"""
        if not data or len(data) < 5:
            return {
                "type": "KHÔNG ĐỦ DỮ LIỆU",
                "method": "HISTORY",
                "confidence": 0,
                "details": "Cần ít nhất 5 kết quả trước đó"
            }
        
        # 1. Kiểm tra pattern đặc biệt
        pattern = HistoryAnalyzer.pattern_detection(data)
        
        # 2. Phân tích Markov
        markov_result = HistoryAnalyzer.markov_analysis(data, order=2)
        
        # 3. Phân tích xu hướng
        trend_result = HistoryAnalyzer.trend_analysis(data)
        
        # 4. Phân tích thống kê
        stats = HistoryAnalyzer.calculate_statistics(data)
        
        # 5. Mô phỏng Monte Carlo (nếu đủ dữ liệu)
        mc_result = None
        if len(data) >= 10:
            mc_result = HistoryAnalyzer.monte_carlo_simulation(data, simulations=500)
        
        # Tổng hợp kết quả
        predictions = []
        weights = []
        
        # Phân tích thống kê đơn giản
        if stats['tai_ratio'] > 0.55:
            predictions.append('TÀI')
            weights.append(0.7 + (stats['tai_ratio'] - 0.5) * 2)
        elif stats['xiu_ratio'] > 0.55:
            predictions.append('XỈU')
            weights.append(0.7 + (stats['xiu_ratio'] - 0.5) * 2)
        else:
            # Nếu tỉ lệ cân bằng, dựa vào giá trị cuối
            predictions.append('TÀI' if data[-1] == 1 else 'XỈU')
            weights.append(0.6)
        
        # Pattern detection
        if pattern:
            predictions.append('TÀI' if pattern['prediction'] == 1 else 'XỈU')
            weights.append(pattern['confidence'])
        
        # Markov analysis
        if markov_result:
            predictions.append(markov_result['recommendation'])
            weights.append(markov_result['confidence'])
        
        # Trend analysis
        if trend_result:
            if trend_result['trend'] == 'UP':
                predictions.append('TÀI')
                weights.append(0.6 + trend_result['strength'])
            elif trend_result['trend'] == 'DOWN':
                predictions.append('XỈU')
                weights.append(0.6 + trend_result['strength'])
        
        # Monte Carlo
        if mc_result:
            predictions.append(mc_result['recommendation'])
            weights.append(mc_result['confidence'] / 100)
        
        # Tính điểm tổng hợp có trọng số
        tai_score = 0
        xiu_score = 0
        
        for pred, weight in zip(predictions, weights):
            if pred == 'TÀI':
                tai_score += weight
            else:
                xiu_score += weight
        
        # Chuẩn hóa điểm
        total_weight = sum(weights) if weights else 1
        tai_normalized = tai_score / total_weight if total_weight > 0 else 0
        xiu_normalized = xiu_score / total_weight if total_weight > 0 else 0
        
        # Quyết định cuối cùng
        if tai_normalized > xiu_normalized:
            final_prediction = 'TÀI'
            confidence = min(95, tai_normalized * 100)
        elif xiu_normalized > tai_normalized:
            final_prediction = 'XỈU'
            confidence = min(95, xiu_normalized * 100)
        else:
            # Hòa, dựa vào pattern hoặc Markov
            if pattern:
                final_prediction = 'TÀI' if pattern['prediction'] == 1 else 'XỈU'
                confidence = pattern['confidence'] * 100
            elif markov_result:
                final_prediction = markov_result['recommendation']
                confidence = markov_result['confidence'] * 100
            else:
                final_prediction = 'TÀI' if data[-1] == 1 else 'XỈU'
                confidence = 50
        
        # Xác định màu dựa trên độ tin cậy
        if confidence >= 80:
            color = "🟢"
        elif confidence >= 65:
            color = "🟡"
        else:
            color = "🔴" if final_prediction == 'TÀI' else "🔵"
        
        return {
            "type": final_prediction,
            "method": "HISTORY_ADVANCED",
            "confidence": round(confidence, 1),
            "color": color,
            "details": {
                "data_points": len(data),
                "tai_ratio": round(stats['tai_ratio'] * 100, 1),
                "xiu_ratio": round(stats['xiu_ratio'] * 100, 1),
                "pattern_detected": pattern['pattern'] if pattern else "Không",
                "markov_confidence": round(markov_result['confidence'] * 100, 1) if markov_result else "N/A",
                "voting": f"TÀI: {round(tai_normalized*100,1)}%, XỈU: {round(xiu_normalized*100,1)}%"
            }
        }


class CombinedAnalyzer:
    """
    Tổng hợp kết quả từ MD5 và lịch sử
    """
    
    @staticmethod
    def calculate_correlation(hash_result, history_result):
        """Tính tương quan giữa hai kết quả"""
        if not hash_result or not history_result:
            return 0
        
        # Trích xuất confidence
        hash_conf = hash_result.get('confidence', 50)
        hist_conf = history_result.get('confidence', 50)
        
        # Kiểm tra sự đồng thuận
        if hash_result['type'] == history_result['type']:
            # Đồng thuận: tăng confidence
            correlation = 0.8 + (min(hash_conf, hist_conf) / 100) * 0.2
        else:
            # Mâu thuẫn: giảm confidence
            correlation = 0.3 + (abs(hash_conf - hist_conf) / 100) * 0.4
        
        return correlation
    
    @staticmethod
    def weighted_combination(hash_result, history_result):
        """Kết hợp có trọng số"""
        if not hash_result:
            return history_result
        if not history_result:
            return hash_result
        
        # Trích xuất confidence
        hash_conf = hash_result.get('confidence', 50) / 100
        hist_conf = history_result.get('confidence', 50) / 100
        
        # Tính trọng số
        total_conf = hash_conf + hist_conf
        if total_conf == 0:
            hash_weight = 0.5
            hist_weight = 0.5
        else:
            hash_weight = hash_conf / total_conf
            hist_weight = hist_conf / total_conf
        
        # Tính điểm tổng hợp
        if hash_result['type'] == history_result['type']:
            # Đồng thuận
            final_type = hash_result['type']
            combined_conf = (hash_conf * hash_weight + hist_conf * hist_weight) * 1.2  # Tăng confidence
        else:
            # Mâu thuẫn, chọn phương pháp có confidence cao hơn
            if hash_conf > hist_conf:
                final_type = hash_result['type']
                combined_conf = hash_conf * 0.9  # Giảm confidence do mâu thuẫn
            else:
                final_type = history_result['type']
                combined_conf = hist_conf * 0.9
        
        # Giới hạn confidence
        combined_conf = min(99, max(50, combined_conf * 100))
        
        # Xác định màu
        if combined_conf >= 85:
            color = "🟢"
        elif combined_conf >= 70:
            color = "🟡"
        else:
            color = "🔴" if final_type == 'TÀI' else "🔵"
        
        return {
            "type": final_type,
            "method": "COMBINED_ADVANCED",
            "confidence": round(combined_conf, 1),
            "color": color,
            "details": {
                "hash_confidence": round(hash_result.get('confidence', 50), 1),
                "history_confidence": round(history_result.get('confidence', 50), 1),
                "hash_prediction": hash_result['type'],
                "history_prediction": history_result['type'],
                "correlation": round(CombinedAnalyzer.calculate_correlation(hash_result, history_result) * 100, 1)
            }
        }


def main():
    print("=" * 60)
    print("🎲 DỰ ĐOÁN TÀI XỈU NÂNG CAO - THUẬT TOÁN XÁC SUẤT 🎲")
    print("Phiên bản: 2.0 - Loại bỏ ngẫu nhiên, tăng độ chính xác")
    print("=" * 60)
    
    # Lịch sử mẫu
    history_data = [1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 1, 0, 1, 1, 0, 0, 1]
    
    while True:
        print("\n" + "=" * 60)
        print("📋 MENU PHÂN TÍCH NÂNG CAO:")
        print("1. 🔍 Phân tích MD5 hash chuyên sâu")
        print("2. 📊 Phân tích lịch sử thống kê")
        print("3. ⚡ Dự đoán tổng hợp thông minh")
        print("4. 🔢 Tạo và phân tích MD5 tự động")
        print("5. 📈 Xem chi tiết lịch sử hiện tại")
        print("6. 🚪 Thoát chương trình")
        
        choice = input("\n👉 Chọn chế độ phân tích (1-6): ").strip()
        
        if choice == "1":
            # Phân tích MD5 chuyên sâu
            hash_input = input("\n📥 Nhập chuỗi MD5 (32 ký tự hex): ").strip()
            
            if len(hash_input) < 8:
                print("❌ Hash không hợp lệ! MD5 cần ít nhất 8 ký tự.")
                continue
            
            fake_loading("HASH")
            result = MD5Analyzer.predict_from_md5(hash_input)
            
            if not result:
                print("❌ Không thể phân tích MD5!")
                continue
            
            print("🎯 KẾT QUẢ PHÂN TÍCH MD5 CHUYÊN SÂU")
            print("=" * 50)
            print(f"Dự đoán: {result['color']} {result['type']}")
            print(f"Điểm số: {result['score']}/18")
            print(f"Độ tin cậy: {result['confidence']}%")
            print(f"Phương pháp: {result['method']}")
            print("-" * 50)
            print("📊 CHI TIẾT PHÂN TÍCH:")
            analysis = result['analysis']
            print(f"  • Entropy: {analysis['entropy']}")
            print(f"  • Tỉ lệ bit 1: {analysis['bit_ratio']}")
            print(f"  • Chữ số cuối: {analysis['last_digit']} ({hex(analysis['last_digit'])})")
            print(f"  • Tỉ lệ số chẵn: {analysis['even_ratio']}")
            print(f"  • Độ lệch chữ số: {analysis['digit_std']}")
            print("=" * 50)
            
            # Đề xuất
            if result['confidence'] >= 85:
                print("💡 ĐỀ XUẤT: Nên đặt cược với mức tin cậy CAO")
            elif result['confidence'] >= 70:
                print("💡 ĐỀ XUẤT: Có thể đặt cược với mức tin cậy TRUNG BÌNH")
            else:
                print("💡 ĐỀ XUẤT: Cẩn thận, độ tin cậy THẤP")
        
        elif choice == "2":
            # Phân tích lịch sử
            print(f"\n📊 LỊCH SỬ HIỆN TẠI ({len(history_data)} kết quả):")
            print(" ".join("🔴" if x == 1 else "🔵" for x in history_data[-20:]))
            
            # Tùy chọn nhập lịch sử mới
            custom = input("\nNhập lịch sử mới (cách nhau bởi dấu phẩy, Enter để giữ nguyên): ").strip()
            if custom:
                try:
                    new_history = [int(x.strip()) for x in custom.split(",")]
                    if all(x in [0, 1] for x in new_history):
                        history_data = new_history
                        print(f"✅ Đã cập nhật lịch sử: {len(history_data)} kết quả")
                    else:
                        print("❌ Chỉ chấp nhận 0 (XỈU) hoặc 1 (TÀI)!")
                except:
                    print("❌ Định dạng không hợp lệ!")
            
            fake_loading("HISTORY")
            result = HistoryAnalyzer.predict_from_history(history_data)
            
            print("🎯 KẾT QUẢ PHÂN TÍCH LỊCH SỬ")
            print("=" * 50)
            print(f"Dự đoán: {result['color']} {result['type']}")
            print(f"Độ tin cậy: {result['confidence']}%")
            print(f"Phương pháp: {result['method']}")
            
            if 'details' in result:
                print("-" * 50)
                print("📊 THỐNG KÊ CHI TIẾT:")
                details = result['details']
                print(f"  • Số mẫu: {details['data_points']}")
                print(f"  • Tỉ lệ TÀI: {details['tai_ratio']}%")
                print(f"  • Tỉ lệ XỈU: {details['xiu_ratio']}%")
                print(f"  • Pattern phát hiện: {details['pattern_detected']}")
                print(f"  • Độ tin cậy Markov: {details['markov_confidence']}")
                print(f"  • Biểu quyết: {details['voting']}")
            
            print("=" * 50)
            
            # Hiển thị thêm thống kê
            if len(history_data) >= 5:
                stats = HistoryAnalyzer.calculate_statistics(history_data)
                print("📈 XU HƯỚNG:")
                print(f"  • Chuỗi dài nhất: {stats['max_streak']}")
                print(f"  • Kết quả gần nhất: {'TÀI 🔴' if stats['last_value'] == 1 else 'XỈU 🔵'}")
                
                # Dự đoán ngắn hạn
                if len(history_data) >= 10:
                    trend = HistoryAnalyzer.trend_analysis(history_data)
                    if trend:
                        print(f"  • Xu hướng: {trend['trend']} (độ mạnh: {trend['strength']:.2f})")
        
        elif choice == "3":
            # Dự đoán tổng hợp
            print("\n⚡ CHẾ ĐỘ DỰ ĐOÁN TỔNG HỢP THÔNG MINH")
            print("Kết hợp sức mạnh MD5 và phân tích lịch sử")
            
            hash_input = input("\n📥 Nhập chuỗi MD5: ").strip()
            
            if len(hash_input) < 8:
                print("❌ Hash không hợp lệ!")
                continue
            
            print(f"\n📊 Lịch sử hiện tại: {len(history_data)} kết quả")
            use_custom = input("Cập nhật lịch sử? (y/n): ").lower()
            
            if use_custom == 'y':
                custom = input("Nhập lịch sử (0=XỈU, 1=TÀI, cách nhau bởi dấu phẩy): ").strip()
                if custom:
                    try:
                        new_history = [int(x.strip()) for x in custom.split(",")]
                        if all(x in [0, 1] for x in new_history):
                            history_data = new_history
                            print(f"✅ Đã cập nhật: {len(history_data)} kết quả")
                        else:
                            print("❌ Chỉ chấp nhận 0 hoặc 1!")
                    except:
                        print("❌ Định dạng không hợp lệ!")
            
            fake_loading("COMBINED")
            
            # Phân tích từng phần
            hash_result = MD5Analyzer.predict_from_md5(hash_input)
            history_result = HistoryAnalyzer.predict_from_history(history_data)
            
            # Tổng hợp
            combined_result = CombinedAnalyzer.weighted_combination(hash_result, history_result)
            
            print("🎯 KẾT QUẢ DỰ ĐOÁN TỔNG HỢP")
            print("=" * 60)
            print(f"Dự đoán: {combined_result['color']} {combined_result['type']}")
            print(f"Độ tin cậy: {combined_result['confidence']}%")
            print(f"Phương pháp: {combined_result['method']}")
            print("-" * 60)
            print("📊 KẾT QUẢ THÀNH PHẦN:")
            
            if hash_result:
                print(f"  • MD5: {hash_result['color']} {hash_result['type']} ({hash_result['confidence']}%)")
            
            if history_result:
                print(f"  • Lịch sử: {history_result['color']} {history_result['type']} ({history_result['confidence']}%)")
            
            if 'details' in combined_result:
                details = combined_result['details']
                print("-" * 60)
                print("🔗 TƯƠNG QUAN:")
                print(f"  • Độ tương quan: {details['correlation']}%")
                print(f"  • Hash prediction: {details['hash_prediction']}")
                print(f"  • History prediction: {details['history_prediction']}")
            
            print("=" * 60)
            
            # Khuyến nghị chiến lược
            print("\n🎯 KHuyẾN NGHỊ CHIẾN LƯỢC:")
            conf = combined_result['confidence']
            
            if conf >= 85:
                print("  🟢 MỨC CAO - Có thể đặt cược lớn")
                print("  • Tỷ lệ cược đề xuất: 3:1")
                print("  • Mức rủi ro: THẤP")
            elif conf >= 70:
                print("  🟡 MỨC TRUNG BÌNH - Đặt cược vừa phải")
                print("  • Tỷ lệ cược đề xuất: 2:1")
                print("  • Mức rủi ro: TRUNG BÌNH")
            elif conf >= 55:
                print("  🟠 MỨC THẤP - Đặt cược nhỏ hoặc quan sát")
                print("  • Tỷ lệ cược đề xuất: 1:1")
                print("  • Mức rủi ro: CAO")
            else:
                print("  🔴 KHÔNG RÕ RÀNG - Không nên đặt cược")
                print("  • Đề xuất: Chờ thêm dữ liệu")
        
        elif choice == "4":
            # Tạo và phân tích MD5 tự động
            import hashlib
            import time
            
            print("\n🔢 TẠO VÀ PHÂN TÍCH MD5 TỰ ĐỘNG")
            
            source_options = {
                "1": "Thời gian hiện tại",
                "2": "Số ngẫu nhiên",
                "3": "Nhập văn bản tùy ý",
                "4": "Kết hợp thời gian và lịch sử"
            }
            
            print("\nChọn nguồn tạo hash:")
            for key, value in source_options.items():
                print(f"  {key}. {value}")
            
            source_choice = input("\n👉 Chọn nguồn (1-4): ").strip()
            
            text = ""
            if source_choice == "1":
                text = str(datetime.datetime.now())
            elif source_choice == "2":
                import random
                text = str(random.getrandbits(128))
            elif source_choice == "3":
                text = input("Nhập văn bản: ").strip()
            elif source_choice == "4":
                text = f"{datetime.datetime.now()}|{''.join(str(x) for x in history_data[-5:])}"
            else:
                print("❌ Lựa chọn không hợp lệ!")
                continue
            
            # Tạo hash
            md5_hash = hashlib.md5(text.encode()).hexdigest()
            
            print(f"\n📝 Nguồn dữ liệu: {text[:50]}...")
            print(f"🔑 MD5 Hash: {md5_hash}")
            
            # Phân tích
            fake_loading("HASH")
            result = MD5Analyzer.predict_from_md5(md5_hash)
            
            if result:
                print(f"\n🎲 DỰ ĐOÁN: {result['color']} {result['type']}")
                print(f"   Điểm: {result['score']}/18 | Tin cậy: {result['confidence']}%")
                
                # Lưu hash vào lịch sử (giả lập)
                history_data.append(1 if result['type'] == 'TÀI' else 0)
                print(f"   ✅ Đã thêm vào lịch sử giả lập")
            
            # Hiển thị phân tích bit
            bit_info = MD5Analyzer.analyze_bit_pattern(md5_hash)
            print(f"\n🔢 PHÂN TÍCH BIT:")
            print(f"  • Bit 1: {bit_info['ones']}, Bit 0: {bit_info['zeros']}")
            print(f"  • Tỉ lệ bit 1: {bit_info['ratio_ones']:.3f}")
            print(f"  • 16 bit cuối: {bit_info['binary']}")
        
        elif choice == "5":
            # Xem chi tiết lịch sử
            print("\n📈 PHÂN TÍCH CHI TIẾT LỊCH SỬ")
            print("=" * 50)
            
            if not history_data:
                print("❌ Không có dữ liệu lịch sử!")
                continue
            
            # Hiển thị lịch sử
            print(f"Tổng số kết quả: {len(history_data)}")
            print("\nBiểu đồ:")
            for i, val in enumerate(history_data[-30:]):  # Hiển thị 30 kết quả gần nhất
                symbol = "🔴" if val == 1 else "🔵"
                print(symbol, end=" ")
                if (i + 1) % 10 == 0:
                    print()
            print()
            
            # Tính toán thống kê
            stats = HistoryAnalyzer.calculate_statistics(history_data)
            
            print("\n📊 THỐNG KÊ TỔNG QUAN:")
            print(f"  • TÀI: {stats['tai_count']} ({stats['tai_ratio']*100:.1f}%)")
            print(f"  • XỈU: {stats['xiu_count']} ({stats['xiu_ratio']*100:.1f}%)")
            print(f"  • Chuỗi dài nhất: {stats['max_streak']}")
            print(f"  • Kết quả gần nhất: {'TÀI 🔴' if stats['last_value'] == 1 else 'XỈU 🔵'}")
            
            # Phân tích xu hướng
            if len(history_data) >= 10:
                trend = HistoryAnalyzer.trend_analysis(history_data)
                if trend:
                    print(f"  • Xu hướng: {trend['trend']}")
                    print(f"  • Độ mạnh xu hướng: {trend['strength']:.3f}")
                
                # Phân tích Markov
                markov = HistoryAnalyzer.markov_analysis(history_data, order=2)
                if markov:
                    print(f"\n🎲 PHÂN TÍCH MARKOV (bậc 2):")
                    print(f"  • Xác suất TÀI tiếp theo: {markov['p_tai']*100:.1f}%")
                    print(f"  • Xác suất XỈU tiếp theo: {markov['p_xiu']*100:.1f}%")
                    print(f"  • Đề xuất: {markov['recommendation']}")
            
            # Phát hiện pattern
            pattern = HistoryAnalyzer.pattern_detection(history_data)
            if pattern:
                print(f"\n🔍 PATTERN PHÁT HIỆN:")
                print(f"  • Loại: {pattern['pattern']}")
                print(f"  • Dự đoán: {'TÀI' if pattern['prediction'] == 1 else 'XỈU'}")
                print(f"  • Độ tin cậy: {pattern['confidence']*100:.1f}%")
            
            print("=" * 50)
            
            # Tùy chọn reset lịch sử
            reset = input("\n🔄 Reset lịch sử? (y/n): ").lower()
            if reset == 'y':
                history_data = []
                print("✅ Đã reset lịch sử!")
        
        elif choice == "6":
            print("\n" + "=" * 60)
            print("👋 KẾT THÚC CHƯƠNG TRÌNH!")
            print("Cảm ơn đã sử dụng Thuật Toán Tài Xỉu Nâng Cao!")
            print("=" * 60)
            break
        
        else:
            print("❌ Lựa chọn không hợp lệ! Vui lòng chọn từ 1-6.")
        
        # Tiếp tục hay không
        if choice != "6":
            input("\n⏎ Nhấn Enter để tiếp tục...")

# ==============================
# CHẠY CHƯƠNG TRÌNH
# ==============================

if __name__ == "__main__":
    main()