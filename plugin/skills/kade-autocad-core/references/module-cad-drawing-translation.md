# Kỹ Năng Dịch & Chuẩn Hóa Bản Vẽ Kỹ Thuật Cầu – Đường – Metro (Kade AI)

Sử dụng kỹ năng này kết hợp với [`module-cad-drawing-comprehension.md`](./module-cad-drawing-comprehension.md) mỗi khi dịch thuật, đồng bộ font, chuẩn hóa chiều cao chữ, viết IN HOA, sửa lỗi chính tả hoặc trích xuất từ vựng Anh – Trung – Việt cho các bộ bản vẽ thiết kế kỹ thuật **Cầu cạn (Viaduct), Đường sắt đô thị (Metro), Nhà ga ngầm/trên cao (Underground/Elevated Station), Hầm TBM/Cut-and-Cover, Depot, Cơ điện (E&M / Non-E&M) và Tổ chức giao thông (Traffic Diversion)**.

---

## 1. Quy Tắc Tối Thượng (Bắt Buộc Tuân Thủ)

1. **Chạy ngầm 100% (`accoreconsole.exe` / C# `SideDatabase`)**:
   - **Tuyệt đối không** mở file hay chạy lệnh trực tiếp trên cửa sổ AutoCAD anh đang làm việc.
   - **Tuyệt đối không** mở đọc các file `.json` schema hay dùng công cụ làm bật tab trên màn hình của anh.
2. **Tự động gọi 1 đến 4 Sub-Agent (`invoke_subagent`) chạy song song**:
   - Chia làm **Nhóm Thực thi (Comprehend, Fix & Translate)** và **Nhóm Kiểm toán (Check & Verify độc lập)** để đối chiếu chéo 100% đối tượng chữ.
3. **Bắt buộc Kiểm Soát Riêng Biệt 5 Thông Số Bản Vẽ Trước Khi Dịch/Sửa**:
   - **(1) Khung tên (`Title Block`)**: Khoanh vùng `BoundingBox` khung tên để bảo vệ tuyệt đối.
   - **(2) Tên bản vẽ (`Drawing Title`)**: Kiểm soát riêng tên bản vẽ chính trong khung tên và tiêu đề các hình chiếu/mặt cắt.
   - **(3) Khung View (`Viewports & Drawing Zones`)**: Tách biệt từng vùng hình chiếu trên Model và từng Viewport trên Layout.
   - **(4) Tỷ lệ (`Scale`)**: Xác định chính xác tỷ lệ khung và tỷ lệ từng mặt cắt để tính chiều cao chữ chuẩn (`3 - 2D - 2`).
   - **(5) Phân loại 6 nhóm Text riêng biệt**: `T1_TITLEBLOCK`, `T2_VIEW_HEADER`, `T3_GENERAL_NOTES`, `T4_CALLOUT_LABEL`, `T5_TABLE_CELL`, `T6_DIM_TECH_CODE`.
4. **Bảo toàn 100% Định dạng Hình học của Chữ**:
   - Giữ nguyên tuyệt đối tọa độ đặt chữ (`Position` / `AlignmentPoint`), điểm canh lề (`Justification`), góc xoay (`Rotation`) và hệ số độ rộng (`Width Factor`).
   - **Cấm tự ý chuyển `DBTEXT` sang `MTEXT` căn giữa** hoặc tự ý bật `Background Mask` nếu không có yêu cầu.

---

## 2. Engine Thực Thi Lô Lớn 100+ Bản Vẽ (`KadeCadTranslateEngine.dll` + `kade_translate_pipeline.py`)

- **Binary biên dịch sẵn trên SSD**: `%LOCALAPPDATA%\Kade-Standalone\skills\kade-autocad-core\scripts\KadeCadTranslateEngine.dll`
- **Mã nguồn chuẩn**: `1. PLUGINS & ADDINS (.NET C#)\KadeCadTranslateEngine\` & `scripts/KadeCadTranslateEngine/`
- **Script điều phối Python**: `scripts/kade_translate_pipeline.py` (`extract` | `apply` | `benchmark`)
- **Quy trình 3 bước khép kín (One-Shot Multi-DWG `SideDatabase`)**:
  1. **`KADE_BATCH_EXTRACT`**: Duyệt 100–200+ file `.dwg` trong 1 phiên `accoreconsole.exe` duy nhất (`SideDatabase` + `CloseInput(true)` + GC mỗi 20 file), quét đủ 7 loại đối tượng (`DBTEXT`, `MTEXT`, `ATTRIB`, `ATTDEF` hằng, `MLEADER`, `TABLE_CELL` gộp ô, `DIMENSION` override), đo sẵn `CellWidth`/`AvailWidth` từ lưới nét vẽ `Line`/`Polyline` & khoảng trống chữ kế cận, gán nhãn ngữ cảnh `T1_TITLEBLOCK`..`T6_DIMENSION`.
  2. **Pre-Deduplication Token-Masking (`kade_translate_pipeline.py`)**: Khóa cứng `<>`, `\P`, `\W`, `\H`, `\f`, `%%c`, cốt thép, lý trình `Km`, cao độ `EL.` thành `{{M0}}`, `{{M1}}` trước khi gom trùng lặp toàn lô (giảm 85%–95% khối lượng dịch), khớp sẵn từ điển `metro-bridge-road-glossary.md` và chia chunk song song.
  3. **`KADE_BATCH_APPLY`**: Tự động nâng cấp `TextStyle` font `.shx` ngoại văn sang Unicode TTF (`Arial`), ghi ngược đủ 7 loại đối tượng (`RecomputeTableBlock` / `RecomputeDimensionBlock`), tự co `WidthFactor` (`0.60–1.0`) + khóa điểm neo `AdjustAlignment(sideDb)` và chạy **2D SAT Oriented BoundingBox Spatial Clash Audit** xuất biên bản `readback_clash_audit.json` (`0` đè chữ).
