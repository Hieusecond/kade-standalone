#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kade CAD Translation Pipeline (kade_translate_pipeline.py)
Orchestrates KadeCadTranslateEngine.dll via headless accoreconsole.exe (SideDatabase)
for 100+ AutoCAD (.dwg) drawings per batch:
  1. Multi-DWG SideDatabase Extract (7 entity types + geometry + enclosing cell width)
  2. Pre-Deduplication Engineering Token-Masking + Bridge/Road/Metro Glossary Match + Parallel Chunks
  3. Multi-DWG SideDatabase Apply + SHX->Unicode TTF + Smart WidthFactor Auto-Fit + 2D SAT Clash Audit
"""

import argparse
import glob
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from typing import Dict, List, Tuple


def find_accoreconsole() -> str:
    candidates = sorted(
        glob.glob(r"C:\Program Files\Autodesk\AutoCAD *\accoreconsole.exe"),
        reverse=True,
    )
    for extra in [r"C:\Program Files\Autodesk\AutoCAD 2027\accoreconsole.exe", r"C:\Program Files\Autodesk\AutoCAD 2026\accoreconsole.exe", r"C:\Program Files\Autodesk\AutoCAD 2025\accoreconsole.exe"]:
        if os.path.exists(extra):
            candidates.append(extra)
    for c in candidates:
        if os.path.exists(c):
            return c
    raise FileNotFoundError("Cannot find accoreconsole.exe on this workstation.")


def find_engine_dll() -> str:
    local_app = os.environ.get("LOCALAPPDATA", "")
    candidates = [
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "KadeCadTranslateEngine.dll"),
        os.path.join(local_app, "Kade-Standalone", "skills", "kade-autocad-core", "scripts", "KadeCadTranslateEngine.dll"),
    ]
    for c in candidates:
        if os.path.exists(c):
            return c
    raise FileNotFoundError(f"KadeCadTranslateEngine.dll not found in {candidates}")


def find_glossary_md() -> str:
    local_app = os.environ.get("LOCALAPPDATA", "")
    candidates = [
        os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "references", "metro-bridge-road-glossary.md"),
        os.path.join(os.path.dirname(__file__), "..", "references", "metro-bridge-road-glossary.md"),
    ]
    for c in candidates:
        if os.path.exists(c):
            return os.path.abspath(c)
    return ""


def load_glossary(md_path: str) -> Dict[str, str]:
    """Loads exact and split sub-term mappings (EN & ZH -> VI UPPERCASE) from metro-bridge-road-glossary.md."""
    glossary: Dict[str, str] = {}
    if not md_path or not os.path.exists(md_path):
        return glossary

    with open(md_path, encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s.startswith("## "):
                # Parse Bilingual Heading e.g. "## 1. Kết Cấu Cầu Cạn & Công Trình Vượt (Elevated Viaduct & Bridge Structure)"
                hm = re.match(r"^##\s+\d+\.\s+(.+?)\s*\((.+?)\)\s*$", s)
                if hm:
                    vi_h, en_h = hm.group(1).strip().upper(), hm.group(2).strip()
                    glossary[en_h.lower()] = vi_h
                continue

            if not s.startswith("|") or ":---" in s or "Tiếng Anh" in s:
                continue

            cols = [c.strip().strip("`").strip() for c in s.strip("|").split("|")]
            if len(cols) < 3:
                continue
            en_raw, zh_raw, vi_raw = cols[0], cols[1], cols[2]
            if not vi_raw:
                continue

            if en_raw:
                glossary[en_raw.lower()] = vi_raw
                # Strip parenthetical acronym e.g. "Prestressed Concrete (PC) Box Girder"
                en_no_paren = re.sub(r"\s*\([^)]*\)", "", en_raw).strip()
                if en_no_paren:
                    glossary[en_no_paren.lower()] = vi_raw
            if zh_raw:
                glossary[zh_raw] = vi_raw

            # Also map aligned "/" sub-parts when counts match!
            vi_parts = [p.strip() for p in re.sub(r"\s*\([^)]*\)$", "", vi_raw).split("/") if p.strip()]
            zh_parts = [p.strip() for p in zh_raw.split("/") if p.strip()]
            en_parts = [p.strip() for p in en_raw.split("/") if p.strip()]

            if len(zh_parts) > 1 and len(zh_parts) == len(vi_parts):
                for zp, vp in zip(zh_parts, vi_parts):
                    glossary.setdefault(zp, vp)
            if len(en_parts) > 1 and len(en_parts) == len(vi_parts):
                for ep, vp in zip(en_parts, vi_parts):
                    glossary.setdefault(ep.lower(), vp)

    return glossary


# Ordered regex token-masker: protects CAD control codes, rebar specs, stations, elevations, <>
TOKEN_PATTERNS = re.compile(
    r"("
    r"<>|"
    r"\\[fFHhWwCcAaQqTtOoLlKkpP][^;]*;|"
    r"\\S[^;]*;|"
    r"\\[PLpl~]|"
    r"[{}]|"
    r"(?:%%[cC]|Ø|Φ|φ)\s*\d+(?:\.\d+)?(?:\s*[@/-]\s*\d+(?:\s*[/~-]\s*\d+)?)?|"
    r"%%[cCdDpPuUoO]|"
    r"\b[Kk][Mm]\s*\d+\s*\+\s*\d+(?:\.\d+)?\b|"
    r"(?:EL\.?|▽|∇)\s*[+-]?\d+(?:\.\d+)?|"
    r"\b1\s*:\s*\d+(?:\.\d+)?\b|"
    r"\b[iI]\s*=\s*\d+(?:\.\d+)?%|"
    r"(?:^|(?<=\\P))\s*\d+\.\s*"
    r")"
)


def mask_cad_text(raw: str) -> Tuple[str, List[str]]:
    tokens: List[str] = []

    def _repl(m: re.Match) -> str:
        idx = len(tokens)
        tokens.append(m.group(0))
        return f"{{{{M{idx}}}}}"

    masked = TOKEN_PATTERNS.sub(_repl, raw)
    return masked, tokens


def unmask_cad_text(translated_template: str, tokens: List[str]) -> str:
    out = translated_template
    for idx, val in enumerate(tokens):
        placeholder = f"{{{{M{idx}}}}}"
        if placeholder in out:
            out = out.replace(placeholder, val)
        else:
            # Safety guard: if an AI translator accidentally dropped a leading/trailing control token (e.g. <>), restore it!
            if val == "<>":
                out = f"<> {out}".strip()
    return out


def auto_translate_with_glossary(masked_template: str, glossary: Dict[str, str]) -> Tuple[str, bool]:
    """
    Attempts deterministic glossary translation on segments separated by {{M0}}, punctuation, etc.
    Returns (translated_template, is_fully_resolved).
    """
    # Split by {{Mk}} placeholders while preserving them
    parts = re.split(r"(\{\{M\d+\}\})", masked_template)
    out_parts: List[str] = []
    unresolved_any = False

    for part in parts:
        if not part or re.fullmatch(r"\{\{M\d+\}\}", part):
            out_parts.append(part)
            continue

        # Preserve leading/trailing whitespace & punctuation (e.g. ", ", " - ", ":")
        m_pad = re.match(r"^([\s,;:()\-–—/]*)(.*?)([\s,;:()\-–—/]*)$", part, re.DOTALL)
        lead, core, trail = m_pad.group(1), m_pad.group(2), m_pad.group(3)
        if not core:
            out_parts.append(part)
            continue

        # Direct lookup (ZH exact or EN case-insensitive)
        hit = glossary.get(core) or glossary.get(core.lower())
        if hit:
            out_parts.append(f"{lead}{hit}{trail}")
            continue

        # Check comma-separated subclauses if any
        sub_clauses = re.split(r"(\s*[,;]\s*)", core)
        if len(sub_clauses) > 1:
            sub_out = []
            sub_ok = True
            for sc in sub_clauses:
                if re.fullmatch(r"\s*[,;]\s*", sc) or not sc.strip():
                    sub_out.append(sc)
                    continue
                sh = glossary.get(sc.strip()) or glossary.get(sc.strip().lower())
                if sh:
                    sub_out.append(sh)
                else:
                    sub_ok = False
                    break
            if sub_ok:
                out_parts.append(f"{lead}{''.join(sub_out)}{trail}")
                continue

        # Check if core contains no CJK and no translatable words (numbers/symbols only)
        if not re.search(r"[\u3400-\u9FFF]|[A-Za-z]{2,}", core):
            out_parts.append(part)
            continue

        unresolved_any = True
        out_parts.append(part)

    return "".join(out_parts), (not unresolved_any)


def run_accore_command(accore_exe: str, dll_path: str, config_path: str, command_names: List[str], work_dir: str) -> Tuple[float, str]:
    scr_path = os.path.join(work_dir, f"run_{'_'.join(command_names)}.scr")
    dll_escaped = dll_path.replace("\\", "/")
    lines = [
        "SECURELOAD 0",
        f'(command "_.NETLOAD" "{dll_escaped}")',
    ]
    lines.extend(command_names)
    lines.append("_.QUIT")
    with open(scr_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    env = os.environ.copy()
    env["KADE_TRANSLATE_CONFIG"] = os.path.abspath(config_path)

    t0 = time.perf_counter()
    proc = subprocess.run(
        [accore_exe, "/s", scr_path, "/l", "en-US"],
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=600,
    )
    wall_ms = (time.perf_counter() - t0) * 1000.0
    if proc.returncode != 0:
        raise RuntimeError(f"accoreconsole exited {proc.returncode}:\n{proc.stdout[-800:]}\n{proc.stderr[-800:]}")
    return wall_ms, proc.stdout


def build_dedup_package(extract_report_path: str, work_dir: str, chunk_size: int = 200) -> dict:
    data = json.load(open(extract_report_path, encoding="utf-8"))
    records = data.get("Records", [])
    glossary = load_glossary(find_glossary_md())

    unique_map: Dict[str, dict] = {}
    occ_links: List[dict] = []

    for rec in records:
        raw = rec["RawText"]
        masked, tokens = mask_cad_text(raw)
        ctx = rec.get("ContextGroup", "T4_CALLOUT")
        dedup_key = f"{ctx}||{masked}"

        if dedup_key not in unique_map:
            auto_tx, resolved = auto_translate_with_glossary(masked, glossary)
            unique_map[dedup_key] = {
                "phrase_id": f"P{len(unique_map) + 1:05d}",
                "context_group": ctx,
                "masked_source": masked,
                "sample_raw": raw,
                "translated_masked": auto_tx if resolved else "",
                "glossary_resolved": resolved,
                "occurrences": 0,
            }
        unique_map[dedup_key]["occurrences"] += 1

        occ_links.append({
            "FileId": rec["FileId"],
            "TargetKey": rec["TargetKey"],
            "Handle": rec["Handle"],
            "ObjectType": rec["ObjectType"],
            "Row": rec.get("Row", -1),
            "Col": rec.get("Col", -1),
            "CellWidth": rec.get("CellWidth", 0.0),
            "CellLeft": rec.get("CellLeft", 0.0),
            "CellRight": rec.get("CellRight", 0.0),
            "AvailWidth": rec.get("AvailWidth", 0.0),
            "OrigWidth": rec.get("OrigWidth", 0.0),
            "ContextGroup": ctx,
            "dedup_key": dedup_key,
            "tokens": tokens,
        })

    phrases = list(unique_map.values())
    unresolved = [p for p in phrases if not p["glossary_resolved"]]

    chunks_dir = os.path.join(work_dir, "ai_chunks")
    os.makedirs(chunks_dir, exist_ok=True)
    chunk_files = []
    for i in range(0, len(unresolved), chunk_size):
        batch = unresolved[i : i + chunk_size]
        cpath = os.path.join(chunks_dir, f"chunk_{i // chunk_size + 1:03d}.json")
        with open(cpath, "w", encoding="utf-8") as f:
            json.dump(batch, f, ensure_ascii=False, indent=2)
        chunk_files.append(cpath)

    dedup_state = {
        "total_occurrences": len(records),
        "unique_phrases_count": len(phrases),
        "dedup_reduction_pct": round(100.0 * (1.0 - len(phrases) / max(1, len(records))), 2),
        "glossary_auto_resolved_count": len(phrases) - len(unresolved),
        "pending_ai_phrases_count": len(unresolved),
        "ai_chunk_files": chunk_files,
        "phrases": unique_map,
        "occurrences": occ_links,
    }
    state_path = os.path.join(work_dir, "dedup_translation_state.json")
    with open(state_path, "w", encoding="utf-8") as f:
        json.dump(dedup_state, f, ensure_ascii=False, indent=2)
    return dedup_state


def compile_updates_manifest(work_dir: str, file_entries: List[dict]) -> str:
    state_path = os.path.join(work_dir, "dedup_translation_state.json")
    state = json.load(open(state_path, encoding="utf-8"))
    phrases = state["phrases"]

    # Merge any translated AI chunks if present
    chunks_dir = os.path.join(work_dir, "ai_chunks")
    if os.path.isdir(chunks_dir):
        by_pid = {v["phrase_id"]: k for k, v in phrases.items()}
        for cf in sorted(glob.glob(os.path.join(chunks_dir, "chunk_*.json"))):
            for item in json.load(open(cf, encoding="utf-8")):
                pid = item.get("phrase_id")
                tx = item.get("translated_masked", "").strip()
                if pid in by_pid and tx:
                    phrases[by_pid[pid]]["translated_masked"] = tx

    by_file: Dict[str, List[dict]] = {fe["FileId"]: [] for fe in file_entries}
    for occ in state["occurrences"]:
        pinfo = phrases[occ["dedup_key"]]
        tx_masked = pinfo.get("translated_masked") or pinfo["masked_source"]
        final_text = unmask_cad_text(tx_masked, occ["tokens"])
        by_file[occ["FileId"]].append({
            "TargetKey": occ["TargetKey"],
            "Handle": occ["Handle"],
            "ObjectType": occ["ObjectType"],
            "Row": occ["Row"],
            "Col": occ["Col"],
            "NewText": final_text,
            "CellWidth": occ["CellWidth"],
            "CellLeft": occ["CellLeft"],
            "CellRight": occ["CellRight"],
            "AvailWidth": occ["AvailWidth"],
            "OrigWidth": occ["OrigWidth"],
            "ContextGroup": occ["ContextGroup"],
        })

    apply_input = {
        "Files": [
            {
                "FileId": fe["FileId"],
                "SourcePath": fe["SourcePath"],
                "OutputPath": fe["OutputPath"],
                "Updates": by_file.get(fe["FileId"], []),
            }
            for fe in file_entries
        ]
    }
    updates_path = os.path.join(work_dir, "updates_manifest.json")
    with open(updates_path, "w", encoding="utf-8") as f:
        json.dump(apply_input, f, ensure_ascii=False, indent=2)
    return updates_path


def run_benchmark(count: int = 20) -> None:
    accore = find_accoreconsole()
    dll = find_engine_dll()
    tmp_root = tempfile.mkdtemp(prefix="kade_cad_bench_")

    try:
        src_dir = os.path.join(tmp_root, "src_dwgs")
        out_dir = os.path.join(tmp_root, "out_dwgs")
        os.makedirs(src_dir, exist_ok=True)
        os.makedirs(out_dir, exist_ok=True)

        file_entries = [
            {
                "FileId": f"F{i + 1:03d}",
                "SourcePath": os.path.join(src_dir, f"BENCH_SHEET_{i + 1:03d}.dwg"),
                "OutputPath": os.path.join(out_dir, f"BENCH_SHEET_{i + 1:03d}_VI.dwg"),
            }
            for i in range(count)
        ]

        extract_json = os.path.join(tmp_root, "extracted.json")
        clash_json = os.path.join(tmp_root, "readback_clash_audit.json")
        verify_json = os.path.join(tmp_root, "benchmark_verify.json")
        cfg_path = os.path.join(tmp_root, "job_config.json")

        cfg = {
            "Files": file_entries,
            "ExtractedJsonPath": extract_json,
            "UpdatesJsonPath": os.path.join(tmp_root, "updates_manifest.json"),
            "ClashReportJsonPath": clash_json,
            "BenchmarkVerifyJsonPath": verify_json,
            "BenchmarkDir": src_dir,
            "BenchmarkCount": count,
            "UnicodeFontName": "Arial",
            "UnicodeFontFile": "arial.ttf",
            "MinWidthFactor": 0.60,
            "MaxWidthFactor": 1.00,
            "GcIntervalFiles": 20,
        }
        with open(cfg_path, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)

        # Step 1: Generate N realistic DWG sheets + Extract all N sheets in SideDatabase
        gen_wall_ms, _ = run_accore_command(accore, dll, cfg_path, ["KADE_GEN_BENCHMARK_DWGS"], tmp_root)
        ext_wall_ms, _ = run_accore_command(accore, dll, cfg_path, ["KADE_BATCH_EXTRACT"], tmp_root)
        ext_rep = json.load(open(extract_json, encoding="utf-8"))

        # Step 2: Python Pre-Deduplication Token-Masking + Glossary Translation
        t_py0 = time.perf_counter()
        dedup_state = build_dedup_package(extract_json, tmp_root)
        compile_updates_manifest(tmp_root, file_entries)
        py_ms = (time.perf_counter() - t_py0) * 1000.0

        # Step 3: SideDatabase Apply + Smart Auto-Fit + 2D Spatial Clash Audit + Independent Readback Verify
        app_wall_ms, _ = run_accore_command(accore, dll, cfg_path, ["KADE_BATCH_APPLY"], tmp_root)
        ver_wall_ms, _ = run_accore_command(accore, dll, cfg_path, ["KADE_VERIFY_BENCHMARK_DWGS"], tmp_root)

        app_rep = json.load(open(clash_json, encoding="utf-8"))
        ver_rep = json.load(open(verify_json, encoding="utf-8"))

        accore_boot_overhead_ms = max(0.0, ext_wall_ms - ext_rep["TotalElapsedMs"])
        ext_per_dwg_ms = ext_rep["AvgMsPerDrawing"]
        app_per_dwg_ms = app_rep["AvgMsPerDrawing"]

        # Extrapolate 100 DWGs (1 boot for Extract + Python Dedup/AI Parallel + 1 boot for Apply)
        est_100_extract_s = (accore_boot_overhead_ms + 100.0 * ext_per_dwg_ms) / 1000.0
        est_100_apply_s = (accore_boot_overhead_ms + 100.0 * app_per_dwg_ms) / 1000.0

        print("=== KADE BENCHMARK & SMOKE-TEST READBACK SUMMARY ===")
        print(f"Sheets Tested          : {count} DWGs ({ext_rep['TotalExtractedRecords']} text items across all 7 types)")
        print(f"Accore Boot Overhead   : {accore_boot_overhead_ms:.0f} ms (paid ONCE per batch, NOT per file)")
        print(f"Extract Engine Speed   : {ext_rep['TotalElapsedMs']:.1f} ms total | {ext_per_dwg_ms:.1f} ms/DWG (Wall: {ext_wall_ms:.0f} ms)")
        print(f"Python Dedup + Masking : {py_ms:.1f} ms | {ext_rep['TotalExtractedRecords']} items -> {dedup_state['unique_phrases_count']} unique ({dedup_state['dedup_reduction_pct']}% reduction)")
        print(f"Apply + Clash Engine   : {app_rep['TotalElapsedMs']:.1f} ms total | {app_per_dwg_ms:.1f} ms/DWG (Wall: {app_wall_ms:.0f} ms)")
        print(f"Auto-Fit & Clash Stats : Updated={app_rep['TotalUpdatedEntities']}, StylesUpgraded={app_rep['TotalStylesUpgraded']}, AutoFitted={app_rep['TotalAutoFitted']}, ClashesResolved={app_rep['TotalClashAutoResolved']}, RemainingClashes={app_rep['TotalRemainingClashes']}")
        print("--- INDEPENDENT READBACK AUDIT ---")
        print(f"Verified Files         : {ver_rep['VerifiedFiles']}/{count} | Strings Checked: {ver_rep['TotalEntitiesChecked']}")
        print(f"Untranslated CJK       : {ver_rep['RemainingUntranslatedCjk']} | Garbled '?': {ver_rep['GarbledQuestionMarks']}")
        print(f"All Styles Unicode TTF : {ver_rep['AllStylesUnicode']} | Locked Layer Restored: {ver_rep['LockedLayerPreserved']}")
        print(f"Dimension <> Intact    : {ver_rep['DimensionAngleBracketsIntact']} | MText \\P & %%c Intact: {ver_rep['MTextControlTokensIntact']}")
        print(f"Center Anchor Locked   : {ver_rep['CenterAlignmentLocked']} | Condensed WidthFactor: {ver_rep['WidthFactorCondensed']} (sample WF={ver_rep['SampleCondensedWidthFactor']})")
        print(f"Post-Readback Clashes  : {ver_rep['SpatialClashCount']} | Failures: {len(ver_rep['Failures'])}")
        print(f"Sample Outputs         : {ver_rep['SampleTranslatedTexts'][:6]}")
        print("--- EXTRAPOLATION FOR 100 DRAWINGS ---")
        print(f"100 DWGs CAD Extract   : ~{est_100_extract_s:.1f} seconds")
        print(f"100 DWGs CAD Apply+QA  : ~{est_100_apply_s:.1f} seconds")
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Kade Batch CAD Translation Pipeline (100+ DWGs)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ext = sub.add_parser("extract")
    p_ext.add_argument("--input-dir", required=True)
    p_ext.add_argument("--work-dir", required=True)
    p_ext.add_argument("--chunk-size", type=int, default=200)

    p_app = sub.add_parser("apply")
    p_app.add_argument("--work-dir", required=True)
    p_app.add_argument("--output-dir", required=True)

    p_ben = sub.add_parser("benchmark")
    p_ben.add_argument("--count", type=int, default=20)

    args = parser.parse_args()
    if args.cmd == "benchmark":
        run_benchmark(args.count)
    elif args.cmd == "extract":
        os.makedirs(args.work_dir, exist_ok=True)
        dwgs = sorted(glob.glob(os.path.join(args.input_dir, "**", "*.dwg"), recursive=True))
        entries = [
            {"FileId": f"F{i + 1:03d}", "SourcePath": p, "OutputPath": ""}
            for i, p in enumerate(dwgs)
        ]
        ext_json = os.path.join(args.work_dir, "extracted.json")
        cfg_path = os.path.join(args.work_dir, "job_config.json")
        with open(cfg_path, "w", encoding="utf-8") as f:
            json.dump({"Files": entries, "ExtractedJsonPath": ext_json}, f, ensure_ascii=False, indent=2)
        wall_ms, _ = run_accore_command(find_accoreconsole(), find_engine_dll(), cfg_path, ["KADE_BATCH_EXTRACT"], args.work_dir)
        state = build_dedup_package(ext_json, args.work_dir, args.chunk_size)
        print(f"[EXTRACT OK] {len(entries)} DWGs in {wall_ms:.0f}ms | {state['total_occurrences']} items -> {state['unique_phrases_count']} unique ({state['dedup_reduction_pct']}% saved) | Pending AI: {state['pending_ai_phrases_count']}")
    elif args.cmd == "apply":
        cfg_in = json.load(open(os.path.join(args.work_dir, "job_config.json"), encoding="utf-8"))
        os.makedirs(args.output_dir, exist_ok=True)
        for fe in cfg_in["Files"]:
            base = os.path.splitext(os.path.basename(fe["SourcePath"]))[0]
            fe["OutputPath"] = os.path.join(args.output_dir, f"{base}_VI.dwg")
        upd_path = compile_updates_manifest(args.work_dir, cfg_in["Files"])
        clash_path = os.path.join(args.work_dir, "readback_clash_audit.json")
        cfg_in["UpdatesJsonPath"] = upd_path
        cfg_in["ClashReportJsonPath"] = clash_path
        cfg_path = os.path.join(args.work_dir, "job_config_apply.json")
        with open(cfg_path, "w", encoding="utf-8") as f:
            json.dump(cfg_in, f, ensure_ascii=False, indent=2)
        wall_ms, _ = run_accore_command(find_accoreconsole(), find_engine_dll(), cfg_path, ["KADE_BATCH_APPLY"], args.work_dir)
        rep = json.load(open(clash_path, encoding="utf-8"))
        print(f"[APPLY OK] {rep['TotalFiles']} DWGs in {wall_ms:.0f}ms ({rep['AvgMsPerDrawing']:.1f}ms/DWG) | Updated={rep['TotalUpdatedEntities']} | AutoFit={rep['TotalAutoFitted']} | ClashResolved={rep['TotalClashAutoResolved']} | RemainingClash={rep['TotalRemainingClashes']}")


if __name__ == "__main__":
    main()
