---
name: kade-autocad-core
description: Bộ kỹ năng thuần AutoCAD & Civil 3D duy nhất của Kade (AutoCAD & Civil 3D) — Đọc hiểu cấu trúc file .dwg, can thiệp chỉnh sửa bản vẽ chạy ngầm qua AccoreConsole / C# SideDatabase, lập trình AutoLISP (.lsp/.dcl) và thiết kế/kiểm định 3 tầng Subassembly Civil 3D (.pkt).
---

# Kỹ Năng Thuần AutoCAD & Civil 3D Của Kade (`kade-autocad-core`)

## 1. Nguyên Tắc Cốt Lõi (100% Thuần AutoCAD & Civil 3D — 0% Tạp Nhiễu)
- **Phạm vi duy nhất**: Đọc phân tích `.dwg`/`.dwt`/`.dxf`, can thiệp chỉnh sửa đối tượng hình học/chữ/khung in trên bản vẽ CAD chạy ngầm 100%, phát triển C# `.NET` Plugin (`AcCoreMgd`, `AcDbMgd`, `AeccDbMgd`), AutoLISP (`.lsp`/`.dcl`) và khởi tạo/giải phẫu/kiểm định file **Subassembly Civil 3D (`.pkt` — Subassembly Composer 2024–2027)**.
- **Chạy ngầm 100% (Headless)**: Thực thi CAD qua `accoreconsole.exe` tự dò đa máy (`C:\Program Files\Autodesk\AutoCAD 2025\accoreconsole.exe`, tự động dò các bản AutoCAD 2024–2027) hoặc `SideDatabase` (`new Database(false, true)` -> `ReadDwgFile` -> `SaveAs`), tắt hộp thoại (`FILEDIA=0`, `CMDECHO=0`, `NOMUTT=1`). Biên dịch C# trên SSD `%LOCALAPPDATA%\Kade-Standalone\work`; xử lý `.pkt` chạy ngầm qua `sac_mcp` / `kade_sac_cli.py` + kiểm định DLL gốc của Autodesk Subassembly Composer.
- **Bảo vệ cửa sổ CAD của người dùng**: Không đụng biến hệ thống CAD đang mở; nếu file `.dwg` đang mở khóa, copy bản tạm ra SSD để đọc ngầm.

## 2. Quy Trình 4 Mũi Nhọn Thực Thi AutoCAD & Civil 3D
1. **Đọc hiểu sâu bản vẽ `.dwg`**: Bóc tách độc lập **5 thông số bắt buộc** trước mọi can thiệp: `(1) Tỷ lệ (Scale)`, `(2) Tên bản vẽ (Drawing Title)`, `(3) Khung tên (Title Block)`, `(4) Khung View / Viewport`, `(5) 6 Nhóm Text tách biệt (T1..T6)`.
2. **Can thiệp chỉnh sửa `.dwg` & Phát triển Plugin C# (`One-Shot Batch`)**: Trích xuất dữ liệu 1 lần → Tính toán tọa độ hình học bằng Python (`< 5s`) → Ghi hàng loạt vào `.dwg` qua C# `SideDatabase` / `AccoreConsole` + Tự kiểm chứng `Readback` (`0` lỗi lệch tọa độ, `0` chồng chữ).
3. **Lập trình & Chạy AutoLISP (`.lsp` / `.dcl`)**: Khai báo biến cục bộ đầy đủ `(defun c:LENH (/ ...) ...)`, bẫy lỗi `*error*` hoàn trả môi trường, hỗ trợ Unicode tiếng Việt và kiểm thử ngầm trên `accoreconsole.exe`.
4. **Thiết kế, Giải phẫu & Kiểm định 3 tầng Subassembly Civil 3D (`.pkt`)**: Lập bảng Điểm/Link/Shape → Dựng One-Shot từ JSON Spec (`build_from_spec`) hoặc tinh chỉnh Flowchart qua `sac_mcp` / MCP `sac-subassembly` → Bắt buộc vượt qua **Kiểm định 3 tầng (`Tier 1 OPC -> Tier 2 XAML & Ngữ nghĩa -> Tier 3 Native SAC DLL`)** trước khi bàn giao.
5. **Đầu ra bàn giao**: Lưu bản vẽ `.dwg` / cấu kiện `.pkt` sạch (`0` lỗi) + xuất dữ liệu hình học/khối lượng/spec ra `.json`/`.csv` bàn giao.

## 3. Danh Mục Chuyên Đề Sâu (Chỉ Đọc File Cần Thiết Trong `references/`)
- Đọc hiểu 5 thông số `.dwg`: [`references/module-cad-drawing-comprehension.md`](./references/module-cad-drawing-comprehension.md)
- Điều khiển `765t-forge` & Cheatsheet: [`references/module-765t-forge.md`](./references/module-765t-forge.md) | [`references/tool-cheatsheet.md`](./references/tool-cheatsheet.md)
- Lập trình chuẩn AutoLISP: [`references/module-autolisp-forge.md`](./references/module-autolisp-forge.md)
- Dịch thuật & chuẩn hóa chữ bản vẽ Cầu–Đường–Metro: [`references/module-cad-drawing-translation.md`](./references/module-cad-drawing-translation.md) | [`references/metro-bridge-road-glossary.md`](./references/metro-bridge-road-glossary.md) | [`scripts/kade_translate_pipeline.py`](./scripts/kade_translate_pipeline.py)
- **Civil 3D Subassembly Composer (`.pkt` 2024–2027 — Thiết kế, Spec JSON & Kiểm định 3 tầng)**: [`references/module-civil3d-sac-subassembly.md`](./references/module-civil3d-sac-subassembly.md) | [`references/sac-subassembly/patterns.md`](./references/sac-subassembly/patterns.md) | [`references/sac-subassembly/spec_format.md`](./references/sac-subassembly/spec_format.md) | [`scripts/kade_sac_cli.py`](./scripts/kade_sac_cli.py)
- Civil 3D Trắc dọc & Dàn trang 4 MView: [`references/module-highway-vertical-profile-design.md`](./references/module-highway-vertical-profile-design.md) | [`references/module-highway-profile-layout-presentation.md`](./references/module-highway-profile-layout-presentation.md)
- Civil 3D Corridor, Trắc ngang 1:200 & Đo lưu vực CAD: [`references/module-highway-corridor-cross-section-design.md`](./references/module-highway-corridor-cross-section-design.md) | [`references/module-highway-hydrology-hydraulics.md`](./references/module-highway-hydrology-hydraulics.md) | [`references/civil3d-full-api-capabilities.md`](./references/civil3d-full-api-capabilities.md)
- Chuyển đổi ngược PDF sang CAD siêu tốc (`39 ms/trang`, chuẩn tỷ lệ `1:1`): [`references/module-pdf-to-dwg-fast.md`](./references/module-pdf-to-dwg-fast.md) | [`scripts/kade_pdf_to_dwg_fast.py`](./scripts/kade_pdf_to_dwg_fast.py)
- **KADE TOOLS v3.6.1 — Chuẩn hóa tỷ lệ bản vẽ về 1:1 (đa cụm `DIMLFAC`), đồng bộ Chiều cao/Width Text (Đầu mục lớn & Chữ chi tiết), sửa lỗi Font tiếng Việt & Đổi khung tên XREF toàn dự án 1 click (Model + Layout + Select New Path)**: [`references/module-kade-scale-text-standardizer.md`](./references/module-kade-scale-text-standardizer.md)
