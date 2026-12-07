# KADE Standalone v3.6.1 — AutoCAD & Civil 3D Engineering Suite

Trọn bộ công cụ **Kade** đóng gói độc lập (chỉ phân phối file thực thi `.dll`, kỹ năng chuyên ngành và MCP Civil 3D `.pkt`):
- **KADE TOOLS v3.6.1** (`bundle/HieuInfraCadTool.bundle`): 27 lệnh AutoCAD .NET (cấu kiện hạ tầng 6 module, chuẩn hóa tỷ lệ 1:1 / Text / Font, đổi khung tên XREF hàng loạt).
- **Skill `kade-autocad-core`**: Quy trình chạy ngầm AutoCAD (`accoreconsole.exe` / `SideDatabase`), AutoLISP, chuyển PDF sang DWG nhanh, dịch bản vẽ kỹ thuật, và 17 mẫu cấu kiện `.pkt` + template `.dwg`/`.dwt`.
- **MCP `sac-subassembly`**: 27 công cụ tạo, sửa và kiểm định 3 tầng tệp Civil 3D Subassembly Composer (`.pkt`) cho Civil 3D 2024–2027.

## 1. Yêu cầu hệ thống
- Windows 10/11 64-bit.
- **Autodesk AutoCAD 2025 – 2027** (Runtime tương thích `net10.0`; kiểm tra trong `VERSION.json`).
- **Python 3.10+** (cho CLI & MCP `sac-subassembly`; nếu kiểm định native Tier 3 `.pkt`, cài thêm Autodesk Subassembly Composer 2025–2027).

## 2. Cài đặt / Cập nhật / Gỡ cài đặt 1-Click
1. **Cài đặt lần đầu**: Nhấp đúp `CAI_DAT_KADE.bat` (merge an toàn `config.json` & `mcp_config.json`, hot-swap `HieuInfraCadTool.bundle`).
2. **Cập nhật phiên bản mới**: Nhấp đúp `CAP_NHAT_KADE.bat` (`git pull --ff-only` + cài đè hot-swap).
3. **Gỡ cài đặt sạch**: Nhấp đúp `GO_CAI_DAT_KADE.bat` (gỡ toàn bộ thành phần Kade, giữ nguyên mọi Plugin/MCP khác).

## 3. Nhóm lệnh AutoCAD chính (27 lệnh)
| Nhóm chức năng | Lệnh tắt trong AutoCAD |
|---|---|
| Cấu kiện hạ tầng (6 module) | `KADE_CAUKIEN`, `CAUKIEN`, `VECONG`, `VECONG2`, `HIEU_CONG`, `VEHOGA`, `KADE_HOGA`, `VERANH`, `KADE_RANH`, `VETUONGCHAN`, `KADE_TUONGCHAN`, `VEMUONG`, `KADE_MUONG`, `VECONGTRON`, `KADE_CONGTRON` |
| Chuẩn hóa tỷ lệ 1:1 & Text/Font | `KADE_CHUANHOA`, `CHUANHOA`, `KADE_SCALE11`, `KADE_TEXT`, `KADE_BATCH_CHUANHOA` |
| Đổi khung tên XREF hàng loạt | `KADE_DOIKHUNG`, `DOIKHUNG`, `KADE_THAYKHUNG`, `KADE_BATCH_SWAPTB` |
| Chạy Batch Headless | `HIEU_BATCH_CONG`, `HIEU_BATCH_FLEX`, `HIEU_BATCH_INFRA` |

## 4. Kiểm định & tạo cấu kiện Civil 3D (`.pkt`)
```powershell
python "%LOCALAPPDATA%\Kade-Standalone\skills\kade-autocad-core\scripts\kade_sac_cli.py" list-templates
python "%LOCALAPPDATA%\Kade-Standalone\skills\kade-autocad-core\scripts\kade_sac_cli.py" validate "duong_dan.pkt" --doc
```