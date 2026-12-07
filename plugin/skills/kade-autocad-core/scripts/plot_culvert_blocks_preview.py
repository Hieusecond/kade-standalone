import os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.unicode_minus'] = False

def load_profile(path):
    stas, elevs = [], []
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            parts = line.strip().split("|")
            if len(parts) >= 4:
                stas.append(float(parts[2]))
                elevs.append(float(parts[3]))
    return np.array(stas), np.array(elevs)

s1, z1 = load_profile(os.environ.get("KADE_PA1_PVIS", "smoothed_pa1_pvis.txt"))
s2, z2 = load_profile(os.environ.get("KADE_PA2_PVIS", "smoothed_pa2_pvis.txt"))

# (Station, Z_PVI, Lcd)
pvi_pa1 = [
    (0.0000,    55.00,   0.0),
    (2200.0000, 29.75, 200.0),
    (2700.0000, 33.75, 160.0),
    (3800.0000, 23.35, 200.0),
    (4250.0000, 26.95, 160.0),
    (4900.0000, 21.00, 200.0),
    (5300.0000, 23.40, 160.0),
    (5700.0000, 19.68, 200.0),
    (6100.0000, 22.08, 160.0),
    (6600.0000, 19.08, 200.0),
    (7022.9683, 30.00,   0.0),
]

pvi_pa2 = [
    (0.0000,    55.00,   0.0),
    (350.0000,  57.10, 160.0),
    (2000.0000, 28.60, 200.0),
    (2650.0000, 34.45, 160.0),
    (3400.0000, 25.80, 200.0),
    (4200.0000, 34.60, 160.0),
    (4800.0000, 23.45, 200.0),
    (5200.0000, 29.05, 160.0),
    (5700.0000, 21.45, 200.0),
    (6100.0000, 24.49, 160.0),
    (6500.0000, 22.05, 200.0),
    (7000.3416, 30.00,   0.0),
]

# Specs: (Code, Sta, Zday, Qp, NCells, B, H, Delta, Hw, Hkc0, Hkc05, HasBridge, HkcBridge)
specs_pa1 = [
    ("BLK_PA1_C1", 2200.00, 25.65, 41.80, 3, 3.0, 3.0, 0.30, 2.46, 29.61, 30.11, False, 0.0),
    ("BLK_PA1_V1", 3100.00, 24.75,  5.40, 1, 1.5, 1.5, 0.15, 1.20, 27.06, 27.56, False, 0.0),
    ("BLK_PA1_C2", 3800.00, 19.25, 47.80, 3, 3.0, 3.0, 0.30, 2.67, 23.21, 23.71, False, 0.0),
    ("BLK_PA1_C3", 4900.00, 18.00, 18.83, 2, 2.0, 2.0, 0.20, 1.75, 20.86, 21.36, False, 0.0),
    ("BLK_PA1_C4", 5700.00, 14.47, 94.76, 3, 4.0, 4.0, 0.40, 3.73, 19.53, 20.03, True, 20.81),
    ("BLK_PA1_C5", 6300.00, 16.45,  8.21, 1, 2.0, 2.0, 0.20, 1.72, 19.31, 19.81, False, 0.0),
]

specs_pa2 = [
    ("BLK_PA2_C1", 2000.00, 23.45, 96.54, 3, 4.0, 4.0, 0.40, 3.78, 28.51, 29.01, True, 29.86),
    ("BLK_PA2_C2", 3400.00, 21.72, 58.57, 3, 3.0, 3.0, 0.30, 2.76, 25.68, 26.18, False, 0.0),
    ("BLK_PA2_C3", 4800.00, 19.37, 59.56, 3, 3.0, 3.0, 0.30, 2.79, 23.33, 23.83, False, 0.0),
    ("BLK_PA2_C4", 5700.00, 18.39, 10.45, 2, 2.0, 2.0, 0.20, 1.85, 21.25, 21.75, False, 0.0),
    ("BLK_PA2_C5", 6493.32, 19.17,  7.54, 1, 2.0, 2.0, 0.20, 1.66, 22.03, 22.53, False, 0.0),
]

V_SCALE = 20.0

def compute_vcurves(pvis):
    n_seg = len(pvis) - 1
    grades = [(pvis[i+1][1] - pvis[i][1]) / (pvis[i+1][0] - pvis[i][0]) for i in range(n_seg)]
    vcs = []
    for i in range(1, len(pvis) - 1):
        s_pvi, z_pvi, Lcd = pvis[i]
        g1, g2 = grades[i-1], grades[i]
        di = g2 - g1
        abs_di = abs(di)
        is_sag = (di > 0)
        R = Lcd / abs_di
        T = 0.5 * Lcd
        E = (T * T) / (2.0 * R)
        s_td = s_pvi - T
        z_td = z_pvi - g1 * T
        s_tc = s_pvi + T
        z_tc = z_pvi + g2 * T
        z_mid = z_pvi + E if is_sag else z_pvi - E
        vcs.append({
            "idx": i, "sta": s_pvi, "z_pvi": z_pvi, "g1": g1, "g2": g2,
            "abs_di": abs_di, "is_sag": is_sag, "type": "Lõm" if is_sag else "Lồi",
            "Lcd": Lcd, "R": R, "T": T, "E": E,
            "s_td": s_td, "z_td": z_td, "s_tc": s_tc, "z_tc": z_tc, "z_mid": z_mid
        })
    return grades, vcs

def eval_curved_profile(s_arr, pvis, grades, vcs):
    st_pvi = np.array([p[0] for p in pvis])
    z_pvi  = np.array([p[1] for p in pvis])
    z_out  = np.interp(s_arr, st_pvi, z_pvi)
    for vc in vcs:
        mask = (s_arr >= vc["s_td"]) & (s_arr <= vc["s_tc"])
        if np.any(mask):
            x_loc = s_arr[mask] - vc["s_td"]
            sgn = 1.0 if vc["is_sag"] else -1.0
            z_out[mask] = vc["z_td"] + vc["g1"] * x_loc + sgn * (x_loc ** 2) / (2.0 * vc["R"])
    return z_out

def draw_culvert_block(ax, sp):
    code, sta, zday, qp, ncells, B, H, delta, hw, hkc0, hkc05, has_br, hkc_br = sp
    cellW = B * V_SCALE
    wallT = delta * V_SCALE
    totalW = ncells * cellW + (ncells + 1) * wallT
    totalH = H + delta
    xLeft = sta - 0.5 * totalW

    outer = patches.Rectangle((xLeft, zday), totalW, totalH, linewidth=1.4, edgecolor='#b8860b', facecolor='#fff8dc', alpha=0.92, zorder=5)
    ax.add_patch(outer)

    for c in range(ncells):
        cx0 = xLeft + wallT + c * (cellW + wallT)
        sq = patches.Rectangle((cx0, zday), cellW, H, linewidth=1.6, edgecolor='#008b8b', facecolor='#e0ffff', zorder=6)
        ax.add_patch(sq)
        ax.plot([cx0, cx0 + cellW], [zday, zday + H], color='#555555', lw=0.6, zorder=6)
        ax.plot([cx0, cx0 + cellW], [zday + H, zday], color='#555555', lw=0.6, zorder=6)

    barW = max(0.5 * totalW + 30.0, 75.0)
    ax.plot([sta - barW, sta + barW], [zday + hw, zday + hw], color='#0055ff', lw=1.3, ls='-.', zorder=7)
    ax.plot([sta - barW, sta + barW], [hkc0, hkc0], color='#d97706', lw=1.2, ls='--', zorder=7)
    ax.plot([sta - barW - 10, sta + barW + 10], [hkc05, hkc05], color='#c000c0', lw=2.0, zorder=8)
    ax.plot(sta, hkc05, marker='v', ms=6, color='#c000c0', zorder=9)

    if has_br:
        brW = 12.5 * V_SCALE
        bx0 = sta - 0.5 * brW
        deck = patches.Rectangle((bx0, hkc_br - 1.56), brW, 1.56, linewidth=1.5, edgecolor='#ff6600', facecolor='#ffe5cc', alpha=0.7, zorder=4)
        ax.add_patch(deck)
        ax.plot([bx0, bx0], [zday, hkc_br], color='#ff6600', lw=1.5, zorder=4)
        ax.plot([bx0 + brW, bx0 + brW], [zday, hkc_br], color='#ff6600', lw=1.5, zorder=4)

    short_code = code.split("_")[-1]
    lbl = f"{short_code} (Km{sta/1000:.2f})\n{ncells}x({B:.0f}x{H:.0f}m) | Q={qp:.1f}\nZđáy={zday:.2f} | Hkc={hkc05:.2f}m"
    if has_br:
        lbl += f"\n(Cầu 12.5m: Hkc={hkc_br:.2f}m)"
    dx_lbl = -28 if (code == "BLK_PA1_C4") else (28 if code == "BLK_PA1_C5" else 0)
    dy_lbl = -16 if (code not in ("BLK_PA1_C4", "BLK_PA1_C5")) else -14
    ax.annotate(lbl, (sta, zday), xytext=(dx_lbl, dy_lbl), textcoords='offset points',
                ha='center', va='top', fontsize=6.9, fontweight='bold', color='#004d4d',
                arrowprops=dict(arrowstyle='->', color='#008b8b', lw=0.9),
                bbox=dict(boxstyle='round,pad=0.17', fc='#f0ffff', ec='#008b8b', alpha=0.94, lw=0.9), zorder=10)

fig = plt.figure(figsize=(21, 14.5), dpi=160)
gs = fig.add_gridspec(2, 1, hspace=0.25)
ax1 = fig.add_subplot(gs[0, 0])
ax2 = fig.add_subplot(gs[1, 0])

def plot_full_profile(ax, title, s_eg, z_eg, pvis, specs):
    grades, vcs = compute_vcurves(pvis)
    st_pvi = np.array([p[0] for p in pvis])
    z_pvi  = np.array([p[1] for p in pvis])

    s_grid = np.linspace(s_eg[0], s_eg[-1], 2000)
    zn_grid = np.interp(s_grid, s_eg, z_eg)
    zt_grid = eval_curved_profile(s_grid, pvis, grades, vcs)

    ax.fill_between(s_grid, zn_grid, zt_grid, where=(zt_grid >= zn_grid), color='#ffcccc', alpha=0.38, label='Phạm vi Đắp (Fill)')
    ax.fill_between(s_grid, zn_grid, zt_grid, where=(zt_grid < zn_grid), color='#cce5ff', alpha=0.48, label='Phạm vi Đào (Cut)')

    ax.plot(s_eg, z_eg, color='#222222', lw=1.9, label='Đường đen tự nhiên (đã làm trơn)')
    ax.plot(st_pvi, z_pvi, color='#d97706', lw=1.3, ls='--', marker='o', ms=4.2, mfc='#ffea00', mec='#b45309', zorder=8,
            label='Đường tiếp tuyến PVI (Layer: DUONG_DO_PVI_TK)')
    ax.plot(s_grid, zt_grid, color='#d60000', lw=2.6, zorder=9,
            label='Đường đỏ TK đã bo Đường cong đứng Lồi/Lõm (Layer: DUONG_DO_TK)')

    for sp in specs:
        draw_culvert_block(ax, sp)

    # Mark TĐCĐ and TCCĐ points
    td_tc_s = []
    td_tc_z = []
    for vc in vcs:
        td_tc_s.extend([vc["s_td"], vc["s_tc"]])
        td_tc_z.extend([vc["z_td"], vc["z_tc"]])
    ax.plot(td_tc_s, td_tc_z, linestyle='none', marker='|', ms=8, mew=1.8, color='#008000', zorder=10,
            label='Tiếp đầu / Tiếp cuối ĐCĐ (TĐCĐ - TCCĐ, Layer: CONG_DUNG_TK)')
    ax.plot([], [], color='#008b8b', lw=2, marker='s', mfc='#e0ffff', ms=8, label='Block Cống hộp Nx(BxH) (Layer: CONG_THOAT_NUOC_TK)')
    ax.plot([], [], color='#c000c0', lw=2, marker='v', ms=6, label='Vạch Cao độ khống chế Cống H_kc (có đệm đất 0.5m + áo đường 0.66m)')

    # Start & End labels
    for idx_end in (0, len(pvis) - 1):
        st, zt, _ = pvis[idx_end]
        ax.annotate(f"Km{st/1000:.2f}\nZ={zt:.2f}m", (st, zt), xytext=(0, 10),
                    textcoords='offset points', ha='center', va='bottom',
                    fontsize=6.9, fontweight='bold', color='#900000',
                    bbox=dict(boxstyle='round,pad=0.14', fc='white', ec='#d60000', alpha=0.90, lw=0.7), zorder=12)

    # Vertical curve callout boxes (staggered vertically so Crest and Sag labels never overlap)
    for vc in vcs:
        st = vc["sta"]
        z_anchor = vc["z_mid"] if vc["is_sag"] else vc["z_pvi"]
        lbl = (f"ĐCĐ{vc['idx']} ({vc['type']}): R={vc['R']:.0f}m, K={vc['Lcd']:.0f}m\n"
               f"Km{st/1000:.2f} | Zpvi={vc['z_pvi']:.2f}→{vc['z_mid']:.2f}m (E={vc['E']:.2f}m)")
        if not vc["is_sag"]:
            dy = 24 if (vc["idx"] % 4 != 0) else 34
        else:
            dy = 9 if (vc["idx"] < 7) else 11
        dx = -18 if (vc["idx"] == 1 and not vc["is_sag"]) else 0
        ec_col = '#006600' if not vc["is_sag"] else '#b30000'
        fc_col = '#f2fff2' if not vc["is_sag"] else '#fff5f5'
        ax.annotate(lbl, (st, z_anchor), xytext=(dx, dy),
                    textcoords='offset points', ha='center', va='bottom',
                    fontsize=6.1, fontweight='bold', color='#1a1a1a',
                    arrowprops=dict(arrowstyle='->', color=ec_col, lw=0.8),
                    bbox=dict(boxstyle='round,pad=0.13', fc=fc_col, ec=ec_col, alpha=0.92, lw=0.7), zorder=12)

    # Segment slope & d_chêm labels
    for i in range(len(pvis) - 1):
        s1_p, z1_p, l1_p = pvis[i]
        s2_p, z2_p, l2_p = pvis[i+1]
        L_seg = s2_p - s1_p
        d_chem = L_seg - 0.5 * (l1_p + l2_p)
        slope = grades[i] * 100.0
        xm = 0.5 * ((s1_p + 0.5 * l1_p) + (s2_p - 0.5 * l2_p))
        ym = z1_p + grades[i] * (xm - s1_p)
        ax.text(xm, ym - 1.4, f"i={slope:+.2f}%\nL={L_seg:.0f}m (Chêm={d_chem:.0f}m)", fontsize=6.3, fontweight='bold',
                color='#003380', ha='center', va='top',
                bbox=dict(boxstyle='round,pad=0.11', fc='#f0f7ff', ec='#6699cc', alpha=0.86, lw=0.55), zorder=11)

    ax.set_title(title, fontsize=12.2, fontweight='bold', color='#1a1a1a', pad=10)
    ax.set_xlim(-220, 7250)
    ax.set_ylim(3.5, 65.5)
    ax.set_ylabel("Cao độ Z (m)", fontsize=10, fontweight='bold')
    ax.set_xticks(np.arange(0, 7500, 500))
    ax.set_xticklabels([f"Km{x//1000}+{x%1000:03d}" for x in range(0, 7500, 500)], fontsize=8.5)
    ax.grid(True, linestyle='--', alpha=0.45)
    ax.legend(loc='upper right', fontsize=8.0, framealpha=0.95, ncol=2)

plot_full_profile(ax1,
    "PHƯƠNG ÁN 1 (TRẮC DỌC TD1): ĐƯỜNG ĐỎ ĐÃ BO ĐƯỜNG CONG ĐỨNG LỒI/LÕM (9 ĐCĐ, R = 6.286÷13.333m, ĐOẠN CHÊM = 220÷2.100m >= 150m)",
    s1, z1, pvi_pa1, specs_pa1)

plot_full_profile(ax2,
    "PHƯƠNG ÁN 2 (TRẮC DỌC TD2): ĐƯỜNG ĐỎ ĐÃ BO ĐƯỜNG CONG ĐỨNG LỒI/LÕM (10 ĐCĐ, R = 5.408÷11.679m, ĐOẠN CHÊM = 220÷1.470m >= 150m)",
    s2, z2, pvi_pa2, specs_pa2)

ax2.set_xlabel("Lý trình (Km)", fontsize=10.5, fontweight='bold')
out_png = os.environ.get("KADE_PREVIEW_PNG", "preview_culvert_blocks.png")
plt.savefig(out_png, dpi=160, bbox_inches='tight')
print("Saved:", out_png)
