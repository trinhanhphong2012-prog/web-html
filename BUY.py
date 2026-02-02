import os
import sqlite3
import math
import time
import csv
from collections import Counter, OrderedDict

# ---------------- Config ----------------
DB_FILE = "md5_vip_master.db"
LOG_FILE = "md5_vip_master.log"
VERSION = "VIP-MASTER-v2.0"

# ---------------- CLI Colors ----------------
class Colors:
    RESET = '\033[0m'
    BOLD = '\033[1m'
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'

def pc(msg, color=""):
    if color:
        print(f"{color}{msg}{Colors.RESET}")
    else:
        print(msg)

def log(msg):
    ts = time.strftime('%Y-%m-%d %H:%M:%S')
    try:
        with open(LOG_FILE, 'a') as f:
            f.write(f"[{ts}] {msg}\n")
    except Exception:
        pass

# ---------------- DB Helpers ----------------
def init_db():
    new_db = not os.path.exists(DB_FILE)
    with sqlite3.connect(DB_FILE) as conn:
        c = conn.cursor()
        c.execute("""CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            md5 TEXT UNIQUE,
            predicted_sum INTEGER,
            predicted_tx TEXT,
            conf_sum REAL,
            conf_tx REAL,
            actual_sum INTEGER,
            actual_tx TEXT,
            timestamp TEXT
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS formula_weights (
            formula TEXT PRIMARY KEY,
            weight REAL
        )""")
        c.execute("""CREATE TABLE IF NOT EXISTS meta (
            k TEXT PRIMARY KEY,
            v TEXT
        )""")
        conn.commit()
    if new_db:
        _init_default_weights()
        log("Initialized DB and default weights")

def _init_default_weights():
    defaults = {
        'center_gauss': 1.0,
        'hex_parity': 1.0,
        'tail_mod': 1.0,
        'pair_diff': 1.0,
        'xor_shift': 1.0,
        'cluster_center': 1.0,
        'popular_boost': 1.0,
        'mid_window': 1.0,
        'prime_bias': 1.0,
        'entropy_bias': 1.0,
        'pattern_repeat': 1.0,
        'mod_comb': 1.0,
        'sum_blocks': 1.0,
        'pos_nibble_bias': 1.0,
        'bit_shift_predict': 1.0,
        'positional_sum_entropy': 1.0,
        'hex_cross_reference': 1.0
    }
    with sqlite3.connect(DB_FILE) as conn:
        c = conn.cursor()
        for k, v in defaults.items():
            c.execute("INSERT OR IGNORE INTO formula_weights (formula, weight) VALUES (?, ?)", (k, v))
        c.execute("INSERT OR IGNORE INTO meta (k, v) VALUES ('learning_rate', '0.08')")
        c.execute("INSERT OR IGNORE INTO meta (k, v) VALUES ('version', ?)", (VERSION,))
        conn.commit()
    log("Inserted default weights and meta")

def get_weights():
    with sqlite3.connect(DB_FILE) as conn:
        c = conn.cursor()
        c.execute("SELECT formula, weight FROM formula_weights")
        rows = c.fetchall()
    return {r[0]: r[1] for r in rows}

def set_weight(name, value):
    with sqlite3.connect(DB_FILE) as conn:
        c = conn.cursor()
        c.execute("INSERT OR REPLACE INTO formula_weights (formula, weight) VALUES (?, ?)", (name, float(value)))
        conn.commit()

def get_meta(k, default=None):
    with sqlite3.connect(DB_FILE) as conn:
        c = conn.cursor()
        c.execute("SELECT v FROM meta WHERE k=?", (k,))
        r = c.fetchone()
    return r[0] if r else default

def set_meta(k, v):
    with sqlite3.connect(DB_FILE) as conn:
        c = conn.cursor()
        c.execute("INSERT OR REPLACE INTO meta (k, v) VALUES (?, ?)", (k, str(v)))
        conn.commit()

def get_learning_rate():
    v = get_meta('learning_rate', '0.08')
    try:
        return float(v)
    except:
        return 0.08

def set_learning_rate(v):
    set_meta('learning_rate', str(v))

# ---------------- Utility functions ----------------
def hex_nibbles(md5):
    return [int(ch, 16) for ch in md5]

def hex_pairs(md5):
    return [int(md5[i:i+2], 16) for i in range(0, 32, 2)]

def is_prime(n):
    if n < 2: return False
    if n % 2 == 0: return n == 2
    r = int(math.sqrt(n))
    for i in range(3, r+1, 2):
        if n % i == 0: return False
    return True

def entropy_of_nibbles(nibbles):
    cnt = Counter(nibbles)
    total = len(nibbles)
    ent = 0.0
    for v in cnt.values():
        p = v/total
        ent -= p * math.log(p + 1e-12, 2)
    return ent

# ---------------- Formula implementations (New and Improved) ----------------
# Each formula returns a dict {sum(3..18): score}, deterministic

def center_gauss(md5):
    core = int(md5[:8], 16)
    center = (core % 11) + 7
    center = max(4, min(14, center))
    sigma = 1.6 + (int(md5[8:12], 16) % 40) / 100.0
    out = {}
    for s in range(3, 19):
        d = s - center
        out[s] = math.exp(-0.5 * (d/sigma)**2)
        if s in (10, 11):
            out[s] *= 1.06
    return out

def hex_parity(md5):
    n = hex_nibbles(md5)
    s = sum(n)
    out = {}
    for t in range(3, 19):
        out[t] = 1.5 if (s % 2) == (t % 2) else 0.85
    return out

def tail_mod(md5):
    mv = int(md5[-8:], 16) % 16
    mapping = {0:11,1:10,2:12,3:9,4:13,5:8,6:14,7:7,8:15,9:6,10:16,11:5,12:17,13:4,14:18,15:3}
    center = mapping.get(mv, 11)
    out = {}
    for s in range(3, 19):
        out[s] = 1.0 / (1 + abs(s - center))
    return out

def pair_diff(md5):
    n = hex_nibbles(md5)
    diffs = [abs(n[i] - n[i+1]) for i in range(len(n)-1)]
    s = sum(diffs)
    out = {}
    if s < 30:
        for t in range(3,19):
            out[t] = 1.5 if t in (10,11) else 1.0 / (1 + abs(t-11))
    else:
        for t in range(3,19):
            out[t] = 1.0 / (1 + abs(t-9))
    return out

def xor_shift(md5):
    a = int(md5[0], 16)
    b = int(md5[-1], 16)
    shift = (a ^ b) % 7 - 3
    out = {}
    for t in range(3,19):
        out[t] = 1.0 / (1 + abs((t-11) - shift))
    return out

def cluster_center(md5):
    n = hex_nibbles(md5)
    cnt = Counter(n)
    most, freq = cnt.most_common(1)[0]
    center = 6 + (most % 8)
    out = {}
    for t in range(3,19):
        out[t] = 1.0 / (1 + abs(t - center))
    return out

def popular_boost(md5):
    with sqlite3.connect(DB_FILE) as conn:
        c = conn.cursor()
        c.execute("SELECT actual_sum FROM history WHERE actual_sum IS NOT NULL ORDER BY id DESC LIMIT 500")
        rows = [r[0] for r in c.fetchall()]
    out = {t:1.0 for t in range(3,19)}
    if rows:
        freq = Counter(rows)
        total = sum(freq.values())
        for t in range(3,19):
            out[t] += (freq.get(t,0)/(total+1)) * 2.5
    return out

def mid_window(md5):
    mid = int(md5[12:20], 16) % 9
    center = 9 + mid
    out = {}
    for t in range(3,19):
        out[t] = max(0.01, 1.6 - 0.28 * abs(t - center))
    return out

def prime_bias(md5):
    n = hex_nibbles(md5)
    prime_count = sum(1 for d in n if d in (2,3,5,7,11,13))
    base = 10 + (prime_count % 5)
    out = {}
    for t in range(3,19):
        out[t] = 1.0 / (1 + abs(t - base))
    return out

def entropy_bias(md5):
    n = hex_nibbles(md5)
    ent = entropy_of_nibbles(n)
    out = {}
    for t in range(3,19):
        out[t] = 1.0 + (2.0 - ent/2.0) * (1.0 / (1 + abs(t-11)))
    return out

def pattern_repeat(md5):
    n = hex_nibbles(md5)
    s = ''.join(str(x) for x in n)
    out = {t:1.0 for t in range(3,19)}
    for L in range(2,7):
        if len(s) >= 2*L:
            for i in range(len(s) - 2*L + 1):
                if s[i:i+L] == s[i+L:i+2*L]:
                    bias_center = 7 + (int(s[i]) % 7)
                    for t in range(3,19):
                        out[t] += 0.5/(1 + abs(t - bias_center))
    return out

def mod_comb(md5):
    pairs = hex_pairs(md5)
    s = sum(pairs)
    mod = s % 7
    mapping = [10,11,9,12,8,13,7]
    center = mapping[mod]
    out = {}
    for t in range(3,19):
        out[t] = 1.0 / (1 + abs(t - center))
    return out

def sum_blocks(md5):
    blocks = [int(md5[i:i+4], 16) for i in range(0, 32, 4)]
    avg = sum(blocks) // len(blocks)
    center = (avg % 16) + 3
    out = {}
    for t in range(3,19):
        out[t] = 1.0 / (1 + abs(t - center))
    return out

def pos_nibble_bias(md5):
    n = hex_nibbles(md5)
    weights_pos = [0.5,0.6,0.8,1.0,1.2,1.0,0.8,0.6,0.5,0.7,0.9,1.1,1.0,0.8,0.6,0.5,0.7,0.9,1.1,1.0,0.8,0.6,0.5,0.7,0.9,1.1,1.0,0.8,0.6,0.5,0.4,0.3]
    score = 0
    for i,v in enumerate(n):
        score += v * weights_pos[i]
    center = (int(score) % 16) + 3
    out = {}
    for t in range(3,19):
        out[t] = 1.0 / (1 + abs(t - center))
    return out

def bit_shift_predict(md5):
    val = int(md5, 16)
    shifted_val = (val >> 32) ^ val
    center = (shifted_val % 16) + 3
    out = {}
    for t in range(3, 19):
        out[t] = 1.0 / (1 + abs(t - center))
    return out

def positional_sum_entropy(md5):
    n = hex_nibbles(md5)
    pos_sum = (n[0] + n[31]) + (n[15] + n[16])
    center = (pos_sum % 16) + 3
    ent = entropy_of_nibbles(n)
    out = {}
    for t in range(3, 19):
        out[t] = 1.0 / (1 + abs(t - center)) * (1 + ent/4)
    return out

def hex_cross_reference(md5):
    out = {}
    cross_sum = int(md5[0], 16) + int(md5[15], 16) + int(md5[16], 16) + int(md5[31], 16)
    center = (cross_sum % 16) + 3
    for t in range(3, 19):
        out[t] = 1.0 / (1 + abs(t - center))
    return out

FORMULAS = OrderedDict([
    ('center_gauss', center_gauss),
    ('hex_parity', hex_parity),
    ('tail_mod', tail_mod),
    ('pair_diff', pair_diff),
    ('xor_shift', xor_shift),
    ('cluster_center', cluster_center),
    ('popular_boost', popular_boost),
    ('mid_window', mid_window),
    ('prime_bias', prime_bias),
    ('entropy_bias', entropy_bias),
    ('pattern_repeat', pattern_repeat),
    ('mod_comb', mod_comb),
    ('sum_blocks', sum_blocks),
    ('pos_nibble_bias', pos_nibble_bias),
    ('bit_shift_predict', bit_shift_predict),
    ('positional_sum_entropy', positional_sum_entropy),
    ('hex_cross_reference', hex_cross_reference)
])

# ---------------- Combine & Predict ----------------
def combine_predict(md5, debug=False):
    weights = get_weights()
    aggregate = {t:0.0 for t in range(3,19)}
    contributions = {fname: {t:0.0 for t in range(3,19)} for fname in FORMULAS}
    for fname, func in FORMULAS.items():
        fw = float(weights.get(fname, 1.0))
        local = func(md5)
        s_local = sum(local.values()) + 1e-12
        for t, v in local.items():
            norm_v = (v / s_local)
            contributions[fname][t] = norm_v * fw
            aggregate[t] += norm_v * fw

    total = sum(aggregate.values()) + 1e-12
    probs = {t: (aggregate[t] / total) * 100.0 for t in aggregate}
    sorted_probs = sorted(probs.items(), key=lambda x: x[1], reverse=True)
    top_sum, top_p = sorted_probs[0]
    second_p = sorted_probs[1][1] if len(sorted_probs) > 1 else 0.0
    conf_sum = max(3.0, min(99.9, (top_p - second_p) * 1.6 + top_p * 0.03))

    tai_prob = sum(p for s,p in probs.items() if s >= 11)
    xiu_prob = 100.0 - tai_prob
    pred_tx = "Tài" if tai_prob >= xiu_prob else "Xỉu"
    conf_tx = max(3.0, min(99.9, abs(tai_prob - xiu_prob) * 0.9 + max(tai_prob, xiu_prob) * 0.02))

    if debug:
        log(f"DEBUG md5={md5} weights={weights}")
        log(f"DEBUG top3={sorted_probs[:3]} tai_prob={tai_prob:.2f} xiu_prob={xiu_prob:.2f}")

    return {
        'probs': probs,
        'top_sum': int(top_sum),
        'conf_sum': conf_sum,
        'pred_tx': pred_tx,
        'conf_tx': conf_tx,
        'contributions': contributions,
        'weights': weights
    }

# ---------------- Persistence and Learning ----------------
def save_result(md5, pred_sum, pred_tx, conf_sum, conf_tx, actual_sum=None, actual_tx=None):
    ts = time.strftime('%Y-%m-%d %H:%M:%S')
    with sqlite3.connect(DB_FILE) as conn:
        c = conn.cursor()
        c.execute("""
            INSERT OR IGNORE INTO history (md5, predicted_sum, predicted_tx, conf_sum, conf_tx, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (md5, pred_sum, pred_tx, conf_sum, conf_tx, ts))
        if actual_sum is not None or actual_tx is not None:
            c.execute("UPDATE history SET actual_sum=?, actual_tx=?, timestamp=? WHERE md5=?",
                      (actual_sum, actual_tx, ts, md5))
            conn.commit()
            if actual_sum is not None:
                online_learn(md5, pred_sum, actual_sum)
        else:
            conn.commit()
    log(f"SAVED md5={md5} pred_sum={pred_sum} pred_tx={pred_tx} conf_sum={conf_sum:.2f} conf_tx={conf_tx:.2f} actual={actual_sum}/{actual_tx}")

def online_learn(md5, predicted_sum, actual_sum):
    lr = get_learning_rate()
    weights = get_weights()
    contribs = {}
    for fname, func in FORMULAS.items():
        local = func(md5)
        s_local = sum(local.values()) + 1e-12
        predicted_score = local.get(predicted_sum, 0.0)
        actual_score = local.get(actual_sum, 0.0)
        
        # Calculate contribution confidence
        conf_contrib = (predicted_score - actual_score) / (predicted_score + actual_score + 1e-12)

        delta = 0.0
        if predicted_sum == actual_sum:
            # Reward formulas that supported the correct answer
            delta = lr * (1 + conf_contrib) * (actual_score/s_local)
        else:
            # Penalize formulas that supported the wrong answer
            delta = -lr * abs(conf_contrib) * (predicted_score/s_local)
        
        new_w = max(0.01, float(weights.get(fname, 1.0)) + delta)
        set_weight(fname, new_w)
        log(f"LEARN update {fname}: delta={delta:.5f} -> new_w={new_w:.4f}")

    with sqlite3.connect(DB_FILE) as conn:
        c = conn.cursor()
        c.execute("SELECT predicted_sum, actual_sum FROM history WHERE actual_sum IS NOT NULL ORDER BY id DESC LIMIT 200")
        rows = c.fetchall()
    if rows:
        total = len(rows)
        correct = sum(1 for p,a in rows if p == a)
        acc = correct / total
        lr_old = lr
        if acc > 0.70:
            lr = max(0.005, lr * 0.98)
        elif acc < 0.50:
            lr = min(0.3, lr * 1.02)
        if abs(lr - lr_old) > 1e-6:
            set_learning_rate(lr)
            log(f"Adapted learning rate from {lr_old:.5f} to {lr:.5f}")

# ---------------- Utilities: export, stats, batch, history ----------------
def export_csv(fname="md5_vip_master_export.csv"):
    with sqlite3.connect(DB_FILE) as conn:
        c = conn.cursor()
        c.execute("SELECT md5,predicted_sum,predicted_tx,conf_sum,conf_tx,actual_sum,actual_tx,timestamp FROM history")
        rows = c.fetchall()
    with open(fname, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['md5','pred_sum','pred_tx','conf_sum','conf_tx','actual_sum','actual_tx','ts'])
        writer.writerows(rows)
    pc(f"✅ Exported {len(rows)} rows to {fname}", Colors.GREEN)
    log(f"Exported data to {fname}")

def show_stats():
    with sqlite3.connect(DB_FILE) as conn:
        c = conn.cursor()
        c.execute("SELECT predicted_sum, actual_sum FROM history WHERE actual_sum IS NOT NULL")
        rows = c.fetchall()
    if not rows:
        pc("📊 Chưa có feedback để thống kê.", Colors.YELLOW)
        return
    total = len(rows)
    correct = sum(1 for p,a in rows if p == a)
    acc = (correct/total)*100.0 if total else 0.0
    with sqlite3.connect(DB_FILE) as conn:
        c = conn.cursor()
        c.execute("SELECT predicted_tx, actual_tx FROM history WHERE actual_tx IS NOT NULL")
        rows_tx = c.fetchall()
    tx_total = len(rows_tx)
    tx_correct = sum(1 for p,a in rows_tx if p == a) if tx_total else 0
    tx_acc = (tx_correct/tx_total)*100.0 if tx_total else 0.0
    pc("\n" + "="*48, Colors.CYAN)
    pc(f"Feedback counts: sums={total} | correct={correct} | accuracy={acc:.2f}%", Colors.CYAN)
    pc(f"TX feedback: {tx_total} | correct={tx_correct} | accuracy={tx_acc:.2f}%", Colors.CYAN)
    pc("="*48, Colors.CYAN)
    pc("Current formula weights:", Colors.BLUE)
    for k,v in get_weights().items():
        print(f" - {k:25}: {v:.4f}")
    pc(f"Learning rate: {get_learning_rate():.6f}", Colors.YELLOW)

def batch_process(file_path, verbose=False):
    if not os.path.exists(file_path):
        pc("❌ File không tồn tại.", Colors.RED); return
    with open(file_path, 'r') as f:
        lines = [l.strip().lower() for l in f if l.strip()]
    pc(f"Processing {len(lines)} MD5 entries from {file_path} ...", Colors.CYAN)
    processed = 0
    for md5 in lines:
        if len(md5) != 32 or any(c not in '0123456789abcdef' for c in md5):
            pc(f"Skipping invalid: {md5}", Colors.RED); continue
        res = combine_predict(md5)
        save_result(md5, res['top_sum'], res['pred_tx'], res['conf_sum'], res['conf_tx'])
        processed += 1
        if verbose:
            pc(f"{md5} -> sum={res['top_sum']} ({res['conf_sum']:.2f}%) | TX={res['pred_tx']} ({res['conf_tx']:.2f}%)")
    pc(f"Batch done - processed {processed} entries.", Colors.GREEN)
    log(f"Batch processed file {file_path} entries={processed}")

def show_history(limit=20):
    with sqlite3.connect(DB_FILE) as conn:
        c = conn.cursor()
        c.execute("SELECT md5,predicted_sum,predicted_tx,conf_sum,conf_tx,actual_sum,actual_tx,timestamp FROM history ORDER BY id DESC LIMIT ?", (limit,))
        rows = c.fetchall()
    pc(f"\nLast {len(rows)} entries:", Colors.CYAN)
    for r in rows:
        md5, ps, ptx, cs, ctx, a_s, a_tx, ts = r
        print(f"{md5} | pred_sum={ps}({cs:.2f}%) pred_tx={ptx}({ctx:.2f}%) actual={a_s}/{a_tx} ts={ts}")

# ---------------- Debug: show contributions ----------------
def show_contributions(contribs, top):
    pc("\nContribution per formula (top 3):", Colors.BLUE)
    for fname, table in contribs.items():
        top3 = sorted(table.items(), key=lambda x: x[1], reverse=True)[:3]
        s = ", ".join(f"{t}:{v:.3f}" for t,v in top3)
        print(f" - {fname:25} -> {s}")
    pc(f"Top predicted sum: {top}\n", Colors.YELLOW)

# ---------------- Main CLI ----------------
def main():
    init_db()
    pc("\n" + "="*72, Colors.CYAN + Colors.BOLD)
    pc("👑 MD5 MASTER | ANALYSIS - Thanh Tung VIP-v2.0 👑", Colors.CYAN + Colors.BOLD)
    pc("="*72 + "\n", Colors.CYAN + Colors.BOLD)
    pc("Commands: 'exit' | 'stats' | 'export' | 'weights' | 'reset' | 'batch <file>' | 'lr <val>' | 'history' | 'help'", Colors.YELLOW)
    while True:
        cmd = input(f"\n{Colors.BOLD}Nhập MD5 hoặc lệnh >>> {Colors.RESET}").strip()
        if not cmd:
            continue
        if cmd.lower() == 'exit':
            pc("👋 Bye — chúc may mắn!", Colors.YELLOW)
            break
        if cmd.lower() == 'help':
            pc("\nHelp:\n - Dán MD5 32 ký tự (hex) để dự đoán.\n - Sau khi dự đoán, nhập kết quả thực tổng (3-18) và/hoặc T/X để AI học.\n - Lệnh:\n    stats: show stats and weights\n    export: export CSV\n    weights: show current weights\n    reset: reset formula weights to default\n    batch <file>: process file of MD5 (one per line)\n    lr <val>: set learning rate (e.g. 0.06)\n    history: show recent history\n    help: show this help\n", Colors.CYAN)
            continue
        if cmd.startswith('batch '):
            file = cmd.split(' ',1)[1].strip()
            batch_process(file, verbose=True)
            continue
        if cmd.lower() == 'stats':
            show_stats(); continue
        if cmd.lower() == 'export':
            export_csv(); continue
        if cmd.lower() == 'weights':
            for k,v in get_weights().items():
                print(f" - {k:25}: {v:.4f}")
            continue
        if cmd.lower() == 'reset':
            confirm = input("Reset weights to default? type 'yes' to confirm: ").strip().lower()
            if confirm == 'yes':
                _init_default_weights(); pc("✅ Reset weights done.", Colors.GREEN)
            else:
                pc("Canceled.", Colors.YELLOW)
            continue
        if cmd.startswith('lr '):
            try:
                v = float(cmd.split(' ',1)[1].strip())
                set_learning_rate(v); pc(f"Learning rate set to {v}", Colors.GREEN)
            except:
                pc("Invalid value for learning rate.", Colors.RED)
            continue
        if cmd.lower() == 'history':
            show_history(20); continue

        md5 = cmd.strip().lower()
        if len(md5) != 32 or any(c not in '0123456789abcdef' for c in md5):
            pc("❌ MD5 không hợp lệ (phải 32 ký tự hex).", Colors.RED)
            continue

        res = combine_predict(md5, debug=True)
        probs = res['probs']; top = res['top_sum']; conf_sum = res['conf_sum']
        pred_tx = res['pred_tx']; conf_tx = res['conf_tx']

        pc("\n" + "-"*64, Colors.CYAN)
        pc(f"MD5: {md5}", Colors.YELLOW)
        pc("-"*64, Colors.CYAN)
        pc(f"👉 Dự đoán tổng: {Colors.GREEN}{top}{Colors.RESET} | Độ tin cậy: {Colors.GREEN}{conf_sum:.2f}%{Colors.RESET}", Colors.BOLD)
        pc(f"👉 Dự đoán T/X: {Colors.GREEN}{pred_tx}{Colors.RESET} | Độ tin cậy: {Colors.GREEN}{conf_tx:.2f}%{Colors.RESET}", Colors.BOLD)
        pc("-"*64, Colors.CYAN)
        for t in range(3,19):
            bar = "█" * int((probs[t] / 100.0) * 40)
            mark = " <--" if t == top else ""
            print(f"{t:>2} | {bar:<40} | {probs[t]:6.2f}%{mark}")
        pc("-"*64, Colors.CYAN)
        show_contributions(res['contributions'], top)

        save_result(md5, top, pred_tx, conf_sum, conf_tx)

        fb_sum = input("Nhập tổng thực (3..18) hoặc Enter bỏ qua: ").strip()
        fb_tx = input("Nhập T/X (Tài/Xỉu) hoặc Enter bỏ qua: ").strip().lower()
        actual_sum = None; actual_tx = None
        if fb_sum:
            try:
                v = int(fb_sum)
                if 3 <= v <= 18:
                    actual_sum = v
                else:
                    pc("❌ Tổng phải 3..18. Bỏ qua tổng.", Colors.RED)
            except:
                pc("❌ Tổng không hợp lệ. Bỏ qua tổng.", Colors.RED)
        if fb_tx:
            if fb_tx in ('t','tai','tài'):
                actual_tx = 'Tài'
            elif fb_tx in ('x','xiu','xỉu'):
                actual_tx = 'Xỉu'
            else:
                pc("❌ T/X không hợp lệ. Bỏ qua.", Colors.RED)
        if actual_sum is not None or actual_tx is not None:
            save_result(md5, top, pred_tx, conf_sum, conf_tx, actual_sum=actual_sum, actual_tx=actual_tx)
            pc("✅ Feedback saved. AI updated.", Colors.GREEN)
        else:
            pc("⚠️ No feedback - skipped learning.", Colors.YELLOW)

if __name__ == "__main__":
    main()
