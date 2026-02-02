// thuattoan.js - Thuật toán dự đoán Tài Xỉu

/**
 * Thuật toán dự đoán Tài Xỉu
 * @param {Array} data - Mảng các kết quả trước đó (1: TÀI, 0: XỈU)
 * @returns {string} - "TÀI" hoặc "XỈU"
 */
function duDoan(data) {
    if (!data || data.length < 10) {
        console.log("⚠️ Chưa đủ dữ liệu để dự đoán");
        return "KHÔNG ĐỦ DỮ LIỆU";
    }

    try {
        console.log(`📊 Dữ liệu đầu vào: ${JSON.stringify(data)}`);
        console.log(`📊 Số lượng dữ liệu: ${data.length}`);
        
        // Phương pháp 1: Phân tích chuỗi
        const ketQuaPhuongPhap1 = phuongPhapChuoi(data);
        
        // Phương pháp 2: Phân tích xu hướng
        const ketQuaPhuongPhap2 = phuongPhapXuHuong(data);
        
        // Phương pháp 3: Phân tích tần suất
        const ketQuaPhuongPhap3 = phuongPhapTanSuat(data);
        
        // Phương pháp 4: Mô hình Markov
        const ketQuaPhuongPhap4 = phuongPhapMarkov(data);
        
        console.log(`🔍 Kết quả các phương pháp:`);
        console.log(`   Phương pháp 1 (Chuỗi): ${ketQuaPhuongPhap1}`);
        console.log(`   Phương pháp 2 (Xu hướng): ${ketQuaPhuongPhap2}`);
        console.log(`   Phương pháp 3 (Tần suất): ${ketQuaPhuongPhap3}`);
        console.log(`   Phương pháp 4 (Markov): ${ketQuaPhuongPhap4}`);
        
        // Tổng hợp kết quả từ các phương pháp
        const ketQuaCuoiCung = tongHopKetQua(
            ketQuaPhuongPhap1, 
            ketQuaPhuongPhap2, 
            ketQuaPhuongPhap3, 
            ketQuaPhuongPhap4
        );
        
        console.log(`🎯 Kết quả dự đoán cuối cùng: ${ketQuaCuoiCung}`);
        return ketQuaCuoiCung;
        
    } catch (error) {
        console.error(`❌ Lỗi trong thuật toán dự đoán: ${error}`);
        return "LỖI";
    }
}

/**
 * Phương pháp 1: Phân tích chuỗi liên tiếp
 * Phát hiện các chuỗi TÀI/XỈU dài
 */
function phuongPhapChuoi(data) {
    let chuoiHienTai = [];
    let doDaiChuoi = 0;
    let giaTriChuoi = data[data.length - 1];
    
    // Đếm độ dài chuỗi hiện tại
    for (let i = data.length - 1; i >= 0; i--) {
        if (data[i] === giaTriChuoi) {
            doDaiChuoi++;
        } else {
            break;
        }
    }
    
    console.log(`📈 Phương pháp chuỗi: Chuỗi ${giaTriChuoi === 1 ? 'TÀI' : 'XỈU'} hiện tại dài ${doDaiChuoi}`);
    
    // Luật: Nếu chuỗi quá dài (>3), khả năng đảo chiều cao
    if (doDaiChuoi >= 4) {
        return giaTriChuoi === 1 ? "XỈU" : "TÀI";
    }
    
    // Luật: Nếu chuỗi ngắn (1-2), tiếp tục xu hướng
    if (doDaiChuoi <= 2) {
        return giaTriChuoi === 1 ? "TÀI" : "XỈU";
    }
    
    // Mặc định: giữ nguyên
    return giaTriChuoi === 1 ? "TÀI" : "XỈU";
}

/**
 * Phương pháp 2: Phân tích xu hướng
 */
function phuongPhapXuHuong(data) {
    const soLuongGanDay = Math.min(10, data.length);
    const duLieuGanDay = data.slice(-soLuongGanDay);
    
    // Tính điểm xu hướng
    let diemXuHuong = 0;
    for (let i = 1; i < duLieuGanDay.length; i++) {
        if (duLieuGanDay[i] === duLieuGanDay[i-1]) {
            diemXuHuong++; // Tiếp tục xu hướng
        } else {
            diemXuHuong--; // Đảo chiều
        }
    }
    
    console.log(`📈 Phương pháp xu hướng: Điểm = ${diemXuHuong}`);
    
    // Phân tích xu hướng
    if (diemXuHuong > 2) {
        // Xu hướng tiếp tục mạnh
        return duLieuGanDay[duLieuGanDay.length - 1] === 1 ? "TÀI" : "XỈU";
    } else if (diemXuHuong < -2) {
        // Xu hướng đảo chiều mạnh
        return duLieuGanDay[duLieuGanDay.length - 1] === 1 ? "XỈU" : "TÀI";
    }
    
    // Mặc định: phân tích tần suất
    const tanSuatTai = duLieuGanDay.filter(x => x === 1).length;
    const tanSuatXiu = duLieuGanDay.length - tanSuatTai;
    
    return tanSuatTai > tanSuatXiu ? "TÀI" : "XỈU";
}

/**
 * Phương pháp 3: Phân tích tần suất trong các khoảng
 */
function phuongPhapTanSuat(data) {
    const soLuongPhanTich = Math.min(20, data.length);
    const duLieuPhanTich = data.slice(-soLuongPhanTich);
    
    // Chia thành các khoảng
    const khoang1 = duLieuPhanTich.slice(0, Math.floor(soLuongPhanTich / 3));
    const khoang2 = duLieuPhanTich.slice(
        Math.floor(soLuongPhanTich / 3), 
        Math.floor(2 * soLuongPhanTich / 3)
    );
    const khoang3 = duLieuPhanTich.slice(Math.floor(2 * soLuongPhanTich / 3));
    
    // Tính tần suất mỗi khoảng
    const tanSuat1 = tinhTanSuat(khoang1);
    const tanSuat2 = tinhTanSuat(khoang2);
    const tanSuat3 = tinhTanSuat(khoang3);
    
    console.log(`📊 Phương pháp tần suất: Khoảng 1 - Tài: ${tanSuat1.tai}%, Xỉu: ${tanSuat1.xiu}%`);
    console.log(`   Khoảng 2 - Tài: ${tanSuat2.tai}%, Xỉu: ${tanSuat2.xiu}%`);
    console.log(`   Khoảng 3 - Tài: ${tanSuat3.tai}%, Xỉu: ${tanSuat3.xiu}%`);
    
    // Phân tích sự thay đổi tần suất
    const thayDoiTai = (tanSuat3.tai - tanSuat1.tai) / 2;
    const thayDoiXiu = (tanSuat3.xiu - tanSuat1.xiu) / 2;
    
    // Dự đoán dựa trên xu hướng thay đổi
    if (Math.abs(thayDoiTai) > 15) {
        // Xu hướng Tài thay đổi mạnh
        return thayDoiTai > 0 ? "TÀI" : "XỈU";
    } else if (Math.abs(thayDoiXiu) > 15) {
        // Xu hướng Xỉu thay đổi mạnh
        return thayDoiXiu > 0 ? "XỈU" : "TÀI";
    }
    
    // Mặc định: theo tần suất gần nhất
    return tanSuat3.tai > tanSuat3.xiu ? "TÀI" : "XỈU";
}

/**
 * Phương pháp 4: Mô hình Markov đơn giản
 * Phân tích xác suất chuyển trạng thái
 */
function phuongPhapMarkov(data) {
    if (data.length < 5) {
        return data[data.length - 1] === 1 ? "TÀI" : "XỈU";
    }
    
    // Ma trận chuyển trạng thái
    // [từ TÀI sang TÀI, từ TÀI sang XỈU]
    // [từ XỈU sang TÀI, từ XỈU sang XỈU]
    let matrix = [[0, 0], [0, 0]];
    
    // Đếm số lần chuyển trạng thái
    for (let i = 1; i < data.length; i++) {
        const from = data[i-1];
        const to = data[i];
        matrix[from][to]++;
    }
    
    // Tính xác suất
    const taiSangTai = matrix[1][1] / (matrix[1][1] + matrix[1][0] || 1);
    const taiSangXiu = matrix[1][0] / (matrix[1][1] + matrix[1][0] || 1);
    const xiuSangTai = matrix[0][1] / (matrix[0][1] + matrix[0][0] || 1);
    const xiuSangXiu = matrix[0][0] / (matrix[0][1] + matrix[0][0] || 1);
    
    console.log(`🎲 Phương pháp Markov:`);
    console.log(`   TÀI -> TÀI: ${(taiSangTai*100).toFixed(1)}%, TÀI -> XỈU: ${(taiSangXiu*100).toFixed(1)}%`);
    console.log(`   XỈU -> TÀI: ${(xiuSangTai*100).toFixed(1)}%, XỈU -> XỈU: ${(xiuSangXiu*100).toFixed(1)}%`);
    
    const trangThaiHienTai = data[data.length - 1];
    
    if (trangThaiHienTai === 1) { // Hiện tại là TÀI
        return taiSangTai > taiSangXiu ? "TÀI" : "XỈU";
    } else { // Hiện tại là XỈU
        return xiuSangXiu > xiuSangTai ? "XỈU" : "TÀI";
    }
}

/**
 * Tổng hợp kết quả từ các phương pháp
 */
function tongHopKetQua(pp1, pp2, pp3, pp4) {
    const ketQua = [pp1, pp2, pp3, pp4];
    
    // Đếm số phiếu cho mỗi phương án
    let demTai = 0;
    let demXiu = 0;
    
    ketQua.forEach(kq => {
        if (kq === "TÀI") demTai++;
        else if (kq === "XỈU") demXiu++;
    });
    
    console.log(`📊 Tổng hợp: TÀI: ${demTai} phiếu, XỈU: ${demXiu} phiếu`);
    
    // Quyết định dựa trên đa số
    if (demTai > demXiu) return "TÀI";
    if (demXiu > demTai) return "XỈU";
    
    // Nếu bằng nhau, ưu tiên phương pháp Markov
    return pp4;
}

/**
 * Tính tần suất TÀI/XỈU trong một mảng
 */
function tinhTanSuat(data) {
    if (data.length === 0) return { tai: 0, xiu: 0 };
    
    const demTai = data.filter(x => x === 1).length;
    const demXiu = data.length - demTai;
    
    return {
        tai: Math.round((demTai / data.length) * 100),
        xiu: Math.round((demXiu / data.length) * 100)
    };
}

/**
 * Hàm dự đoán nâng cao với các pattern phổ biến
 */
function duDoanNangCao(data) {
    // Kiểm tra các pattern đặc biệt
    const pattern1 = kiemTraPattern1(data); // Pattern xen kẽ
    const pattern2 = kiemTraPattern2(data); // Pattern chu kỳ
    const pattern3 = kiemTraPattern3(data); // Pattern lặp lại
    
    if (pattern1 !== null) return pattern1;
    if (pattern2 !== null) return pattern2;
    if (pattern3 !== null) return pattern3;
    
    return duDoan(data);
}

/**
 * Pattern 1: Xen kẽ đều đặn (T-X-T-X hoặc X-T-X-T)
 */
function kiemTraPattern1(data) {
    if (data.length < 4) return null;
    
    const cuoi = data.slice(-4);
    const patternTX = [1, 0, 1, 0]; // T-X-T-X
    const patternXT = [0, 1, 0, 1]; // X-T-X-T
    
    let laPatternTX = true;
    let laPatternXT = true;
    
    for (let i = 0; i < cuoi.length; i++) {
        if (cuoi[i] !== patternTX[i]) laPatternTX = false;
        if (cuoi[i] !== patternXT[i]) laPatternXT = false;
    }
    
    if (laPatternTX) {
        console.log("🔍 Phát hiện pattern T-X-T-X, dự đoán tiếp TÀI");
        return "TÀI";
    }
    
    if (laPatternXT) {
        console.log("🔍 Phát hiện pattern X-T-X-T, dự đoán tiếp XỈU");
        return "XỈU";
    }
    
    return null;
}

/**
 * Pattern 2: Chu kỳ 3 (vd: T-T-X, X-X-T)
 */
function kiemTraPattern2(data) {
    if (data.length < 6) return null;
    
    const cuoi = data.slice(-6);
    
    // Kiểm tra các chu kỳ phổ biến
    const patterns = [
        { pattern: [1, 1, 0, 1, 1, 0], next: 1 }, // T-T-X-T-T-X -> TÀI
        { pattern: [0, 0, 1, 0, 0, 1], next: 0 }, // X-X-T-X-X-T -> XỈU
        { pattern: [1, 0, 0, 1, 0, 0], next: 1 }, // T-X-X-T-X-X -> TÀI
        { pattern: [0, 1, 1, 0, 1, 1], next: 0 }  // X-T-T-X-T-T -> XỈU
    ];
    
    for (const p of patterns) {
        let match = true;
        for (let i = 0; i < cuoi.length; i++) {
            if (cuoi[i] !== p.pattern[i]) {
                match = false;
                break;
            }
        }
        
        if (match) {
            console.log(`🔍 Phát hiện pattern chu kỳ, dự đoán: ${p.next === 1 ? 'TÀI' : 'XỈU'}`);
            return p.next === 1 ? "TÀI" : "XỈU";
        }
    }
    
    return null;
}

/**
 * Pattern 3: Lặp lại nhóm 2
 */
function kiemTraPattern3(data) {
    if (data.length < 8) return null;
    
    const cuoi = data.slice(-8);
    
    // Kiểm tra nhóm 2 lặp lại: TT XX TT XX hoặc XX TT XX TT
    let nhom2LapLai = true;
    for (let i = 0; i < 4; i++) {
        if (cuoi[i*2] !== cuoi[i*2 + 1]) {
            nhom2LapLai = false;
            break;
        }
    }
    
    if (nhom2LapLai) {
        // Dự đoán tiếp tục pattern
        const nextValue = cuoi[6] === 1 ? 0 : 1; // Đảo giá trị so với nhóm cuối
        console.log(`🔍 Phát hiện pattern nhóm 2 lặp lại, dự đoán: ${nextValue === 1 ? 'TÀI' : 'XỈU'}`);
        return nextValue === 1 ? "TÀI" : "XỈU";
    }
    
    return null;
}

// Xuất các hàm
module.exports = {
    duDoan,
    duDoanNangCao,
    phuongPhapChuoi,
    phuongPhapXuHuong,
    phuongPhapTanSuat,
    phuongPhapMarkov,
    tongHopKetQua,
    tinhTanSuat
};
