# 765T-Forge & Headless AutoCAD Rule (QUY TẮC BẮT BUỘC TỐI THƯỢNG)

> [!CAUTION]
> **NGHIÊM CẤM TUYỆT ĐỐI**:
> 1. **CẤM ĐỌC FILE `.JSON` SCHEMA**: Tuyệt đối không dùng `read_file` mở bất kỳ file `.json` nào trong `mcp\765t-forge\`.
> 2. **CẤM DÙNG `forge_view_capture` & CẤM CAN THIỆP CỬA SỔ AUTOCAD ĐANG MỞ**: Tuyệt đối không gọi `forge_view_capture`, `forge_doc_open`, `forge_doc_activate`, `forge_exec_lisp` lên cửa sổ AutoCAD mà người dùng đang làm việc (làm giật lag CAD và tự nhảy màn hình).
> 3. **CHẠY NGẦM 100% QUA `accoreconsole.exe` HOẶC `SideDatabase`**: Mọi tác vụ đọc, kiểm tra, chỉnh sửa `.dwg` bắt buộc chạy ngầm qua `run_command` với `C:\Program Files\Autodesk\AutoCAD 2025\accoreconsole.exe` hoặc C# `new Database(false, true)` (`ReadDwgFile` -> `SaveAs`), kết hợp **1 đến 4 Sub-Agent (`invoke_subagent`)** chạy song song và tuân thủ `cad-drawing-comprehension` (5 thông số cốt lõi).
