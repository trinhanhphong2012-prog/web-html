const MAX_HISTORY = 50;

/*===========================
    HÀM TÍNH TÀI/XỈU
===========================*/
export function getTaiXiu(d1, d2, d3) {
  const total = d1 + d2 + d3;
  return total <= 10 ? "Xỉu" : "Tài";
}

/*===========================
    TÍNH ĐỘ TIN CẬY - CẢI TIẾN
===========================*/
export function calculateConfidence(history, prediction, last_n = 12) {
  if (history.length < 4) return 0;

  let correct = 0;
  let total = 0;

  const recent = history.slice(0, Math.min(last_n, history.length - 1));

  // Kiểm tra độ chính xác của các dự đoán trước
  for (let i = 0; i < recent.length - 1; i++) {
    if (i + 3 >= history.length) break;
    
    const historySlice = history.slice(i);
    const predict = duDoanNangCao(historySlice, last_n);
    
    if (predict && predict === history[i + 1]?.ket_qua) {
      correct++;
    }
    total++;
  }

  // Áp dụng công thức với trọng số theo thời gian
  const baseConfidence = total > 0 ? (correct / total) * 100 : 0;
  
  // Tăng độ tin cậy nếu có nhiều dữ liệu
  const dataBonus = Math.min(history.length / 50 * 10, 10);
  
  return Math.round(Math.min(baseConfidence + dataBonus, 100));
}

/*===========================
    HÀM PHÂN TÍCH MARKOV
===========================*/
function analyzeMarkov(seq, order) {
  const transitions = {};
  const counts = { Tài: 0, Xỉu: 0 };

  // Đếm chuyển đổi
  for (let i = 0; i < seq.length - order; i++) {
    const key = seq.slice(i, i + order).join("-");
    const next = seq[i + order];
    
    if (!transitions[key]) {
      transitions[key] = { Tài: 0, Xỉu: 0 };
    }
    transitions[key][next]++;
  }

  // Dự đoán từ state cuối
  const lastState = seq.slice(0, order).join("-");
  if (transitions[lastState]) {
    const { Tài, Xỉu } = transitions[lastState];
    const total = Tài + Xỉu;
    
    if (total > 0) {
      counts.Tài = Tài / total;
      counts.Xỉu = Xỉu / total;
    }
  }

  return counts;
}

/*===========================
    HÀM PHÂN TÍCH PATTERN
===========================*/
function analyzePatterns(seq) {
  const scores = { Tài: 0, Xỉu: 0 };
  const patternLength = 3;
  
  if (seq.length < patternLength + 2) {
    return { Tài: 0.5, Xỉu: 0.5 };
  }

  const currentPattern = seq.slice(0, patternLength).join("");
  let taiMatches = 0;
  let xiuMatches = 0;
  let totalMatches = 0;

  // Tìm các pattern tương tự trong lịch sử
  for (let i = patternLength; i < seq.length - 1; i++) {
    const testPattern = seq.slice(i - patternLength, i).join("");
    
    if (testPattern === currentPattern) {
      const next = seq[i];
      if (next === "Tài") taiMatches++;
      else if (next === "Xỉu") xiuMatches++;
      totalMatches++;
    }
  }

  if (totalMatches > 0) {
    scores.Tài = taiMatches / totalMatches;
    scores.Xỉu = xiuMatches / totalMatches;
  }

  return scores;
}

/*===========================
    PHÂN TÍCH TỔNG ĐIỂM
===========================*/
function analyzeTong(tongSeq) {
  if (tongSeq.length < 3) return { Tài: 0.5, Xỉu: 0.5 };

  const scores = { Tài: 0, Xỉu: 0 };
  const recentAvg = tongSeq.reduce((a, b) => a + b, 0) / tongSeq.length;
  
  // Xu hướng tăng/giảm tổng điểm
  let increasing = 0;
  let decreasing = 0;
  
  for (let i = 1; i < tongSeq.length; i++) {
    if (tongSeq[i] > tongSeq[i-1]) increasing++;
    else if (tongSeq[i] < tongSeq[i-1]) decreasing++;
  }

  // Nếu tổng điểm đang có xu hướng tăng -> nghiêng về Tài
  if (increasing > decreasing) {
    scores.Tài = 0.7;
    scores.Xỉu = 0.3;
  } else if (decreasing > increasing) {
    scores.Tài = 0.3;
    scores.Xỉu = 0.7;
  } else {
    // Phân tích theo giá trị trung bình
    scores.Tài = recentAvg > 10.5 ? 0.6 : 0.4;
    scores.Xỉu = 1 - scores.Tài;
  }

  return scores;
}

/*===========================
    PHÂN TÍCH CHU KỲ
===========================*/
function analyzeCycles(seq) {
  if (seq.length < 6) return { Tài: 0.5, Xỉu: 0.5 };

  const scores = { Tài: 0, Xỉu: 0 };
  const maxCycleLength = Math.min(10, Math.floor(seq.length / 2));
  
  // Tìm độ dài chu kỳ có tương quan cao nhất
  let bestCycle = 0;
  let bestCorrelation = 0;

  for (let cycle = 2; cycle <= maxCycleLength; cycle++) {
    let matches = 0;
    let total = 0;
    
    for (let i = 0; i < seq.length - cycle; i++) {
      if (seq[i] === seq[i + cycle]) {
        matches++;
      }
      total++;
    }
    
    const correlation = matches / total;
    if (correlation > bestCorrelation) {
      bestCorrelation = correlation;
      bestCycle = cycle;
    }
  }

  // Nếu tìm thấy chu kỳ
  if (bestCycle > 0 && bestCorrelation > 0.6) {
    // Dự đoán theo chu kỳ
    const predicted = seq[seq.length - bestCycle];
    if (predicted === "Tài") {
      scores.Tài = 0.8;
      scores.Xỉu = 0.2;
    } else {
      scores.Tài = 0.2;
      scores.Xỉu = 0.8;
    }
  }

  return scores;
}

/*===========================
    THUẬT TOÁN DỰ ĐOÁN NÂNG CAO
===========================*/
export function duDoanNangCao(history, last_n = 15) {
  if (history.length < 4) return "Chưa có dữ liệu";

  const seq = history.map(h => h.ket_qua);
  const tongSeq = history.map(h => h.tong);
  const recent = seq.slice(0, Math.min(last_n, seq.length));
  const recentTong = tongSeq.slice(0, Math.min(last_n, tongSeq.length));

  /*--------------------
      1. PHÂN TÍCH TẦN SUẤT
  --------------------*/
  const tai_count = recent.filter(s => s === "Tài").length;
  const xiu_count = recent.filter(s => s === "Xỉu").length;
  const frequency_score = {
    Tài: tai_count / recent.length,
    Xỉu: xiu_count / recent.length
  };

  /*--------------------
      2. MARKOV CHAIN BẬC 2 & 3
  --------------------*/
  const markov2 = analyzeMarkov(seq, 2);
  const markov3 = analyzeMarkov(seq, 3);
  
  const markov_score = {
    Tài: (markov2.Tài * 0.4 + markov3.Tài * 0.6),
    Xỉu: (markov2.Xỉu * 0.4 + markov3.Xỉu * 0.6)
  };

  /*--------------------
      3. PATTERN RECOGNITION
      Tìm các pattern lặp lại
  --------------------*/
  const pattern_score = analyzePatterns(seq);

  /*--------------------
      4. PHÂN TÍCH TỔNG ĐIỂM
      Dựa trên phân phối xác suất
  --------------------*/
  const tong_score = analyzeTong(recentTong);

  /*--------------------
      5. PHÂN TÍCH CHU KỲ
      Tìm chu kỳ Tài/Xỉu
  --------------------*/
  const cycle_score = analyzeCycles(seq);

  /*--------------------
      6. TỔNG HỢP TRỌNG SỐ
      Trọng số có thể điều chỉnh
  --------------------*/
  const weights = {
    frequency: 0.2,
    markov: 0.25,
    pattern: 0.25,
    tong: 0.15,
    cycle: 0.15
  };

  const final_score = {
    Tài: (
      frequency_score.Tài * weights.frequency +
      markov_score.Tài * weights.markov +
      pattern_score.Tài * weights.pattern +
      tong_score.Tài * weights.tong +
      cycle_score.Tài * weights.cycle
    ),
    Xỉu: (
      frequency_score.Xỉu * weights.frequency +
      markov_score.Xỉu * weights.markov +
      pattern_score.Xỉu * weights.pattern +
      tong_score.Xỉu * weights.tong +
      cycle_score.Xỉu * weights.cycle
    )
  };

  /*--------------------
      7. QUYẾT ĐỊNH CUỐI CÙNG
  --------------------*/
  const threshold = 0.1; // Ngưỡng chênh lệch tối thiểu
  const diff = Math.abs(final_score.Tài - final_score.Xỉu);

  if (diff < threshold) {
    // Nếu quá gần, dùng trend gần nhất
    const last3 = recent.slice(0, 3);
    const last3Tai = last3.filter(s => s === "Tài").length;
    const last3Xiu = last3.filter(s => s === "Xỉu").length;
    
    if (last3Tai > last3Xiu) return "Tài";
    if (last3Xiu > last3Tai) return "Xỉu";
    
    // Nếu vẫn bằng, dùng tần suất tổng
    return tai_count >= xiu_count ? "Tài" : "Xỉu";
  }

  return final_score.Tài > final_score.Xỉu ? "Tài" : "Xỉu";
}

/*===========================
    HÀM DỰ ĐOÁN CHÍNH
    (Giữ lại để tương thích)
===========================*/
export function duDoan(history, last_n = 12) {
  return duDoanNangCao(history, last_n);
}

/*===========================
    CẬP NHẬT LỊCH SỬ
===========================*/
export function updateResult(store, history, result) {
  Object.assign(store, result);
  history.unshift({ ...result });
  if (history.length > MAX_HISTORY) history.pop();
  
  // Cập nhật độ tin cậy dựa trên dự đoán mới
  if (history.length >= 2) {
    const previousPrediction = history[1]?.du_doan;
    const currentResult = history[0]?.ket_qua;
    
    if (previousPrediction && currentResult) {
      // Có thể thêm logic cập nhật động độ tin cậy ở đây
    }
  }
}

/*===========================
    EXPORT CONSTANTS
===========================*/
export { MAX_HISTORY };
