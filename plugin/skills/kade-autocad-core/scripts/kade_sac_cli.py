#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
Kade One-Shot CLI for Autodesk Civil 3D Subassembly Composer (.pkt)
Powered by sac_mcp (%LOCALAPPDATA%\Kade-Standalone\mcp\sac-subassembly).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

_LOCAL_APP = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local")))
_HERE = Path(__file__).resolve()
_SAC_CANDIDATES = [
    _LOCAL_APP / "Kade-Standalone" / "mcp" / "sac-subassembly" / "src",
    _HERE.parents[4] / "mcp" / "sac-subassembly" / "src" if len(_HERE.parents) > 4 else _HERE.parent,
    _HERE.parents[3] / "mcp" / "sac-subassembly" / "src" if len(_HERE.parents) > 3 else _HERE.parent,
    _HERE.parents[2] / "mcp" / "sac-subassembly" / "src" if len(_HERE.parents) > 2 else _HERE.parent,
]
for _cand in _SAC_CANDIDATES:
    if _cand.exists() and (_cand / "sac_mcp").exists():
        if str(_cand) not in sys.path:
            sys.path.insert(0, str(_cand))
        break

from sac_mcp.core.spec_builder import build_from_spec, export_spec
from sac_mcp.core.validator import PktValidator
from sac_mcp.server import generate_assembly_recipe, inspect_pkt


def cmd_list_templates(_args: argparse.Namespace) -> int:
    tpl_root = Path(__file__).resolve().parent.parent / "templates"
    pkts = sorted(tpl_root.rglob("*.pkt"))
    print(f"Found {len(pkts)} .pkt template(s) in {tpl_root}:")
    for p in pkts:
        print(f"  - {p.relative_to(tpl_root)} ({p.stat().st_size} B)")
    return 0


def cmd_inspect(args: argparse.Namespace) -> int:
    raw = inspect_pkt(str(Path(args.pkt).resolve()))
    data = json.loads(raw) if isinstance(raw, str) else raw
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0 if data.get("success", True) is not False else 1


def cmd_export_spec(args: argparse.Namespace) -> int:
    spec = export_spec(Path(args.pkt).resolve())
    txt = json.dumps(spec, ensure_ascii=False, indent=2)
    if args.out:
        out_p = Path(args.out).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(txt, encoding="utf-8")
        print(f"Exported normalized spec ({len(spec.get('steps', []))} steps) -> {out_p}")
    else:
        print(txt)
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    pkt_path = Path(args.pkt).resolve()
    rep = PktValidator.validate_pkt(pkt_path, run_native_test=not args.no_native, document_check=args.doc)
    if args.json:
        payload = {
            "pkt_path": str(pkt_path),
            "is_valid": rep.is_valid,
            "tier1_opc_ok": rep.tier1_opc_ok,
            "tier2_xaml_ok": rep.tier2_xaml_ok,
            "tier3_native_ok": rep.tier3_native_ok,
            "metadata": rep.metadata,
            "issues": [
                {"severity": i.severity, "category": i.category, "message": i.message, "location": i.location}
                for i in rep.issues
            ],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        rep.print_summary()
    return 0 if rep.is_valid else 1


def cmd_build_spec(args: argparse.Namespace) -> int:
    spec_path = Path(args.spec).resolve()
    out_pkt = Path(args.out).resolve()
    out_pkt.parent.mkdir(parents=True, exist_ok=True)
    spec_data = json.loads(spec_path.read_text(encoding="utf-8"))
    info = build_from_spec(spec_data, out_pkt, civil_version=args.version)
    rep = PktValidator.validate_pkt(out_pkt, run_native_test=not args.no_native, document_check=args.doc)
    summary = {
        "built_pkt": str(out_pkt),
        "build_info": info,
        "is_valid": rep.is_valid,
        "tier1_opc_ok": rep.tier1_opc_ok,
        "tier2_xaml_ok": rep.tier2_xaml_ok,
        "tier3_native_ok": rep.tier3_native_ok,
        "metadata": rep.metadata,
        "errors": [f"[{i.category}] {i.message}" for i in rep.issues if i.severity == "ERROR"],
        "warnings": [f"[{i.category}] {i.message}" for i in rep.issues if i.severity == "WARNING"],
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if rep.is_valid else 1


def cmd_recipe(args: argparse.Namespace) -> int:
    out_pkt = Path(args.out).resolve()
    out_pkt.parent.mkdir(parents=True, exist_ok=True)
    raw = generate_assembly_recipe(recipe_name=args.name, output_path=str(out_pkt), civil_version=args.version)
    rep = PktValidator.validate_pkt(out_pkt, run_native_test=True, document_check=args.doc)
    print(raw)
    rep.print_summary()
    return 0 if rep.is_valid else 1


def main() -> int:
    p = argparse.ArgumentParser(description="Kade Civil 3D Subassembly (.pkt) One-Shot CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    s_tpl = sub.add_parser("list-templates", help="Liệt kê các file mẫu .pkt trong kho Kade")
    s_tpl.set_defaults(func=cmd_list_templates)

    s_ins = sub.add_parser("inspect", help="Giải phẫu chi tiết file .pkt")
    s_ins.add_argument("pkt", help="Đường dẫn file .pkt")
    s_ins.set_defaults(func=cmd_inspect)

    s_exp = sub.add_parser("export-spec", help="Xuất file .pkt sang JSON Spec chuẩn hoá")
    s_exp.add_argument("pkt", help="Đường dẫn file .pkt")
    s_exp.add_argument("out", nargs="?", help="Đường dẫn file .json xuất ra")
    s_exp.set_defaults(func=cmd_export_spec)

    s_val = sub.add_parser("validate", help="Kiểm định 3 tầng (OPC + XAML + Native SAC DLL)")
    s_val.add_argument("pkt", help="Đường dẫn file .pkt")
    s_val.add_argument("--doc", action="store_true", help="Kiểm tra mở bằng SubassemblyDocument")
    s_val.add_argument("--no-native", action="store_true", help="Bỏ qua Tầng 3 Native DLL")
    s_val.add_argument("--json", action="store_true", help="In kết quả dạng JSON")
    s_val.set_defaults(func=cmd_validate)

    s_bld = sub.add_parser("build-spec", help="Dựng .pkt từ JSON Spec + tự động kiểm định 3 tầng")
    s_bld.add_argument("spec", help="Đường dẫn file spec .json")
    s_bld.add_argument("out", help="Đường dẫn file .pkt xuất ra")
    s_bld.add_argument("--version", default=None, choices=["2025", "2026", "2027"], help="Ghi đè phiên bản Civil 3D")
    s_bld.add_argument("--doc", action="store_true", help="Kiểm tra mở bằng SubassemblyDocument")
    s_bld.add_argument("--no-native", action="store_true", help="Bỏ qua Tầng 3 Native DLL")
    s_bld.set_defaults(func=cmd_build_spec)

    s_rec = sub.add_parser("recipe", help="Tạo nhanh Subassembly từ recipe chuẩn")
    s_rec.add_argument("name", choices=["urban_road", "highway_lane"])
    s_rec.add_argument("out", help="Đường dẫn file .pkt xuất ra")
    s_rec.add_argument("--version", default="2025", choices=["2025", "2026", "2027"])
    s_rec.add_argument("--doc", action="store_true")
    s_rec.set_defaults(func=cmd_recipe)

    args = p.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
