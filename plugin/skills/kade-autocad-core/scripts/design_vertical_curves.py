import os
import sys
sys.stdout.reconfigure(encoding='utf-8')
import numpy as np

# Load smoothed natural ground profiles
def load_eg(path):
    pts = []
    with open(path, encoding='utf-8-sig') as f:
        for line in f:
            p = line.strip().split('|')
            if len(p) >= 4:
                pts.append((float(p[2]), float(p[3])))
    return pts

eg1 = load_eg(os.environ.get('KADE_PA1_PVIS', 'smoothed_pa1_pvis.txt'))
eg2 = load_eg(os.environ.get('KADE_PA2_PVIS', 'smoothed_pa2_pvis.txt'))

# Culvert specs: (Code, Sta, Zday, Hkc_0, Hkc_05)
culv_pa1 = [
    ("C1", 2200.00, 25.65, 29.61, 30.11),
    ("V1", 3100.00, 24.75, 27.06, 27.56),
    ("C2", 3800.00, 19.25, 23.21, 23.71),
    ("C3", 4900.00, 18.00, 20.86, 21.36),
    ("C4", 5700.00, 14.47, 19.53, 20.03),
    ("C5", 6300.00, 16.45, 19.31, 19.81),
]

culv_pa2 = [
    ("C1", 2000.00, 23.45, 28.51, 29.01),
    ("C2", 3400.00, 21.72, 25.68, 26.18),
    ("C3", 4800.00, 19.37, 23.33, 23.83),
    ("C4", 5700.00, 18.39, 21.25, 21.75),
    ("C5", 6493.32, 19.17, 22.03, 22.53),
]

# Notice: At sag PVI vertices located at culverts:
# E = Lcd * |di| / 8 = T * |di| / 4
# If we choose Lcd = 160m -> 240m (T = 80m -> 120m):
# Let's check E at each sag PVI and make sure Z_PVI + E >= Hkc_05 (full 0.50m soil pad + 0.66m pavement + culvert wall)!
# Wait: what if we set Z_PVI slightly higher by +0.05m to +0.15m where needed so that Z_do_cong = Z_PVI + E >= Hkc_05 at EVERY SINGLE CULVERT?!
# Let's check!

# PA1 PVIs: (Station, Z_PVI, Lcd)
# Wait:
# At C1 (Km2+200): Hkc_05 = 30.11m. With Lcd = 200m (T=100m), di ~ 1.95% -> E = 200 * 0.0195 / 8 = 0.49m!
#   With Z_PVI = 29.75m -> Z_cong = 29.75 + 0.49 = 30.24m > 30.11m!
# At C2 (Km3+800): Hkc_05 = 23.71m. With Lcd = 200m (T=100m), di ~ 1.75% -> E = 200 * 0.0175 / 8 = 0.44m!
#   With Z_PVI = 23.35m -> Z_cong = 23.35 + 0.44 = 23.79m > 23.71m!
# At C3 (Km4+900): Hkc_05 = 21.36m. With Lcd = 200m (T=100m), di ~ 1.52% -> E = 200 * 0.0152 / 8 = 0.38m!
#   If Z_PVI = 21.00m -> Z_cong = 21.00 + 0.38 = 21.38m > 21.36m!
# At C4 (Km5+700): Hkc_05 = 20.03m. With Lcd = 200m (T=100m), di ~ 1.54% -> E = 200 * 0.0154 / 8 = 0.39m!
#   If Z_PVI = 19.65m -> Z_cong = 19.65 + 0.39 = 20.04m > 20.03m!
# At C5 (Km6+300): Hkc_05 = 19.81m. On the slope Km6+100 (22.05m) -> Km6+600 (19.05m), at Km6+300 Z_do = 20.85m > 19.81m!

pvis_pa1 = [
    (0.0000,    55.00,   0.0),
    (2200.0000, 29.75, 200.0),  # Đ1 (Lõm tại C1): Lcd=200m, T=100m
    (2700.0000, 33.75, 160.0),  # Đ2 (Lồi đồi Km2+700): Lcd=160m, T=80m
    (3800.0000, 23.35, 200.0),  # Đ3 (Lõm tại C2): Lcd=200m, T=100m
    (4250.0000, 26.95, 160.0),  # Đ4 (Lồi đồi Km4+250): Lcd=160m, T=80m
    (4900.0000, 21.00, 200.0),  # Đ5 (Lõm tại C3): Lcd=200m, T=100m
    (5300.0000, 23.40, 160.0),  # Đ6 (Lồi đồi Km5+300): Lcd=160m, T=80m
    (5700.0000, 19.68, 200.0),  # Đ7 (Lõm tại C4): Lcd=200m, T=100m
    (6100.0000, 22.08, 160.0),  # Đ8 (Lồi đồi Km6+100): Lcd=160m, T=80m
    (6600.0000, 19.08, 200.0),  # Đ9 (Lõm tại Km6+600): Lcd=200m, T=100m
    (7022.9683, 30.00,   0.0),
]

pvis_pa2 = [
    (0.0000,    55.00,   0.0),
    (350.0000,  57.10, 160.0),  # Đ1 (Lồi đồi đầu tuyến): Lcd=160m, T=80m
    (2000.0000, 28.60, 200.0),  # Đ2 (Lõm tại C1): Lcd=200m, T=100m
    (2650.0000, 34.45, 160.0),  # Đ3 (Lồi đồi Km2+650): Lcd=160m, T=80m
    (3400.0000, 25.80, 200.0),  # Đ4 (Lõm tại C2): Lcd=200m, T=100m
    (4200.0000, 34.60, 160.0),  # Đ5 (Lồi đồi Km4+200): Lcd=160m, T=80m
    (4800.0000, 23.45, 200.0),  # Đ6 (Lõm tại C3): Lcd=200m, T=100m
    (5200.0000, 29.05, 160.0),  # Đ7 (Lồi đồi Km5+200): Lcd=160m, T=80m
    (5700.0000, 21.45, 200.0),  # Đ8 (Lõm tại C4): Lcd=200m, T=100m
    (6100.0000, 24.49, 160.0),  # Đ9 (Lồi đồi Km6+100): Lcd=160m, T=80m
    (6500.0000, 22.05, 200.0),  # Đ10 (Lõm tại C5 Km6+500): Lcd=200m, T=100m
    (7000.3416, 30.00,   0.0),
]

def analyze_alignment(name, pvis, eg, culvs):
    print(f"==================== {name} ====================")
    n_seg = len(pvis) - 1
    grades = []
    lengths = []
    for i in range(n_seg):
        s1, z1, _ = pvis[i]
        s2, z2, _ = pvis[i+1]
        L = s2 - s1
        g = (z2 - z1) / L
        grades.append(g)
        lengths.append(L)

    vcs = []
    for i in range(1, len(pvis) - 1):
        s_pvi, z_pvi, Lcd = pvis[i]
        g1 = grades[i-1]
        g2 = grades[i]
        di = g2 - g1
        abs_di = abs(di)
        vtype = "Lõm" if di > 0 else "Lồi"
        R = Lcd / abs_di
        T = Lcd / 2.0
        E = (T * T) / (2.0 * R)
        s_td = s_pvi - T
        z_td = z_pvi - g1 * T
        s_tc = s_pvi + T
        z_tc = z_pvi + g2 * T
        z_mid = z_pvi + E if vtype == "Lõm" else z_pvi - E
        # Extreme point where slope = 0 (if g1 and g2 have opposite signs)
        if g1 * g2 < 0:
            x0 = abs(g1) * R
            s_ext = s_td + x0
            z_ext = z_td + g1 * x0 + (x0*x0)/(2.0*R) * (1.0 if vtype == "Lõm" else -1.0)
        else:
            s_ext, z_ext = s_pvi, z_mid
        R_min_yc = 1500.0 if vtype == "Lõm" else 2813.0
        R_min_tt = 1500.0 if vtype == "Lõm" else 4000.0
        vcs.append({
            "idx": i, "sta": s_pvi, "z_pvi": z_pvi, "g1": g1, "g2": g2,
            "di": di, "abs_di": abs_di, "type": vtype, "Lcd": Lcd, "R": R, "T": T, "E": E,
            "s_td": s_td, "z_td": z_td, "s_tc": s_tc, "z_tc": z_tc,
            "z_mid": z_mid, "s_ext": s_ext, "z_ext": z_ext,
            "ok_R": R >= R_min_tt, "R_min_yc": R_min_yc, "R_min_tt": R_min_tt
        })

    print("--- 1. BẢNG ĐỘ DỐC DỌC, CHIỀU DÀI ĐỔI DỐC & ĐOẠN CHÊM THẲNG ---")
    for i in range(n_seg):
        s1, z1, l1 = pvis[i]
        s2, z2, l2 = pvis[i+1]
        T1 = l1 / 2.0
        T2 = l2 / 2.0
        L_seg = lengths[i]
        d_chem = L_seg - (T1 + T2)
        g_pct = grades[i] * 100.0
        status = "OK" if (0.5 <= abs(g_pct) <= 7.0 and L_seg >= 150.0 and d_chem >= 150.0) else "CHECK"
        print(f"  Đoạn {i+1:2d}: Km{s1/1000:.3f} -> Km{s2/1000:.3f} | L_dốc = {L_seg:7.2f}m (>=150m) | i = {g_pct:+6.2f}% | T_đầu={T1:5.1f}m, T_cuối={T2:5.1f}m -> Đoạn chêm d_chêm = {d_chem:7.2f}m [{status}]")

    print("\n--- 2. BẢNG THÔNG SỐ ĐƯỜNG CONG ĐỨNG (PARABOL) ---")
    for vc in vcs:
        print(f"  ĐCĐ {vc['idx']:2d} ({vc['type']}): Km{vc['sta']/1000:.3f} | Z_PVI={vc['z_pvi']:5.2f}m -> Z_cong={vc['z_mid']:5.2f}m | i1={vc['g1']*100:+6.2f}%, i2={vc['g2']*100:+6.2f}%, Δi={vc['abs_di']*100:5.2f}% | Lcđ={vc['Lcd']:5.0f}m, T={vc['T']:5.1f}m, R={vc['R']:7.0f}m (>= {vc['R_min_tt']:.0f}m: {vc['ok_R']}), E={vc['E']:4.2f}m | TĐCĐ=Km{vc['s_td']/1000:.3f} ({vc['z_td']:.2f}m) -> TCCĐ=Km{vc['s_tc']/1000:.3f} ({vc['z_tc']:.2f}m)")

    def eval_z_curved(s):
        # Tangent elevation
        z_tan = pvis[-1][1]
        for i in range(n_seg):
            s1, z1, _ = pvis[i]
            s2, z2, _ = pvis[i+1]
            if s1 - 1e-6 <= s <= s2 + 1e-6:
                z_tan = z1 + grades[i] * (s - s1)
                break
        for vc in vcs:
            if vc["s_td"] <= s <= vc["s_tc"]:
                x = (s - vc["s_td"]) if s <= vc["sta"] else (vc["s_tc"] - s)
                y = (x * x) / (2.0 * vc["R"])
                return z_tan + y if vc["type"] == "Lõm" else z_tan - y
        return z_tan

    print("\n--- 3. KIỂM TRA CAO ĐỘ ĐƯỜNG ĐỎ SAU KHI BO CONG ĐỨNG TẠI CÁC CỐNG ---")
    for code, sta, zday, hkc0, hkc05 in culvs:
        z_c = eval_z_curved(sta)
        margin0 = z_c - hkc0
        margin05 = z_c - hkc05
        print(f"  {code} (Km{sta/1000:.3f}): Z_đáy={zday:5.2f}m | Hkc(0 đệm)={hkc0:5.2f}m | Hkc(đệm 0.5m)={hkc05:5.2f}m | Z_đỏ_cong={z_c:5.2f}m (So với Hkc_0.5: {margin05:+.2f}m | So với Hkc_0: {margin0:+.2f}m)")

analyze_alignment("PHƯƠNG ÁN 1 (TD1)", pvis_pa1, eg1, culv_pa1)
print()
analyze_alignment("PHƯƠNG ÁN 2 (TD2)", pvis_pa2, eg2, culv_pa2)
