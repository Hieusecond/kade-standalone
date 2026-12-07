import json, math, os, sys

def build_job_config(dump_path, in_dwg, out_dwg, layout_name="Layout1", vp_layer="3", step_paper_x=480.0, step_model_x=315.0, mode="PA2"):
    d = json.load(open(dump_path, encoding="utf-8"))
    lay = [l for l in d["layouts"] if l["name"] == layout_name][0]
    vps = [v for v in lay["viewports"] if v["layer"] == vp_layer]
    last_kt = sorted([b for b in lay["blocks"] if b["layer"] == vp_layer], key=lambda b: b["pos"][0])[-1]
    max_px = max(v["centerPaper"][0] for v in vps)
    svps = [v for v in vps if v["centerPaper"][0] > max_px - step_paper_x * 0.6]
    lr = [v for v in svps if v["width"] < 100 and v["centerPaper"][1] > 150][0]
    lh = [v for v in svps if v["width"] < 100 and v["centerPaper"][1] <= 150][0]
    rg = [v for v in svps if v["width"] >= 100 and v["centerPaper"][1] > 150][0]
    rb = [v for v in svps if v["width"] >= 100 and v["centerPaper"][1] <= 150][0]

    ruler_x_max = lr["viewCenterWcs"][0] + lr["width"] / 2 + 10.0
    band_y_top = lh["viewCenterWcs"][1] + lh["height"] / 2 + 2.0
    prof_texts = [t for t in d["msTexts"] if t["pos"][0] > ruler_x_max - 60 and t["pos"][1] > lh["viewCenterWcs"][1] - 100]
    max_prof_x = max(t["pos"][0] for t in prof_texts)
    ruler_texts = [t for t in prof_texts if t["pos"][0] <= ruler_x_max and t["pos"][1] >= band_y_top - 6]
    ruler_ymin, ruler_ymax = min(t["pos"][1] for t in ruler_texts), max(t["pos"][1] for t in ruler_texts)

    elev0s = []
    for t in ruler_texts:
        try: elev0s.append(t["pos"][1] - float(t["txt"].strip()) * 10.0)
        except ValueError: pass
    y_elev0 = sorted(elev0s)[len(elev0s) // 2]

    graph_texts = [t for t in prof_texts if t["pos"][0] > ruler_x_max and band_y_top < t["pos"][1] < ruler_ymax + 15 and "TITL" not in t["layer"].upper()]
    fg_eg = []
    for t in prof_texts:
        if t["pos"][0] > ruler_x_max and (lh["viewCenterWcs"][1] - 5) < t["pos"][1] < band_y_top:
            try:
                val = float(t["txt"].strip())
                if -50.0 <= val <= 500.0: fg_eg.append((t["pos"][0], y_elev0 + val * 10.0))
            except ValueError: pass

    base_wx, base_wy, vp_w, vp_h = rg["viewCenterWcs"][0], rg["viewCenterWcs"][1], rg["width"], rg["height"]
    n_sheets = math.ceil((max_prof_x - (base_wx + vp_w / 2)) / step_model_x)
    dy_min_c = (ruler_ymin + 12.0) - (base_wy - vp_h / 2)
    dy_max_c = ruler_ymax - (base_wy + vp_h / 2)
    cands = sorted(set([float(dy) for dy in range(-400, 401, 20) if dy_min_c <= dy <= dy_max_c] + [round(dy_max_c, 2)]))

    dy_plan, cur_dy = [], 0.0
    for k in range(1, n_sheets + 1):
        if mode.upper() != "PA1":
            xc = base_wx + step_model_x * k
            xmin, xmax = xc - vp_w / 2, xc + vp_w / 2
            ys = [y for x, y in fg_eg if xmin - 2 <= x <= xmax + 2]
            ymins = [t["bbox"][1] if t["bbox"] else t["pos"][1] for t in graph_texts if xmin - 2 <= t["pos"][0] <= xmax + 2]
            ymaxs = [t["bbox"][3] if t["bbox"] else t["pos"][1] for t in graph_texts if xmin - 2 <= t["pos"][0] <= xmax + 2]
            if ys or ymins:
                c_ymin, c_ymax = min(ys + ymins), max(ys + ymaxs)
                if c_ymin < (base_wy + cur_dy - vp_h / 2) + 10.0 or c_ymax > (base_wy + cur_dy + vp_h / 2) - 5.0:
                    cur_dy = min(cands, key=lambda dy: -min(c_ymin - (base_wy + dy - vp_h / 2), (base_wy + dy + vp_h / 2) - c_ymax) + abs(dy - cur_dy) * 0.02)
        dy_plan.append(round(cur_dy, 2))

    return {
        "InDwgPath": in_dwg, "OutDwgPath": out_dwg, "LayoutName": layout_name, "ViewportLayer": vp_layer,
        "HandleTitleBlock": last_kt["handle"], "HandleLeftRuler": lr["handle"], "HandleLeftHeader": lh["handle"],
        "HandleRightGraph": rg["handle"], "HandleRightBand": rb["handle"],
        "StepPaperX": step_paper_x, "StepModelX": step_model_x, "DyPlan": dy_plan
    }

if __name__ == "__main__":
    wd = os.environ.get("RICH_PROFILE_WORKDIR", ".")
    cfg = build_job_config(os.path.join(wd, "profile_layout_dump.json"), sys.argv[1], sys.argv[2], mode=sys.argv[3] if len(sys.argv) > 3 else "PA2")
    json.dump(cfg, open(os.path.join(wd, "job_config.json"), "w", encoding="utf-8"), indent=2)
    print(f"Planned {len(cfg['DyPlan'])} sheets")
