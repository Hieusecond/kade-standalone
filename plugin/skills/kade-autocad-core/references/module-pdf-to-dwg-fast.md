# Chuyên Đề 9: Công Nghệ Chuyển Đổi Ngược `PDF -> DWG` Siêu Tốc (`39 ms/trang` — Chuẩn Tỷ Lệ `1:1`)

Tài liệu quy định kiến trúc thực thi ngầm 100% để tái tạo bản vẽ `.dwg` từ hồ sơ `.pdf` (cả **PDF Vector** xuất từ CAD/BIM lẫn **PDF Scan** quét giấy) với tốc độ nhanh nhất trên AutoCAD 2025 `accoreconsole.exe`, thông qua engine [`scripts/kade_pdf_to_dwg_fast.py`](../scripts/kade_pdf_to_dwg_fast.py).

---

## 1. Kiến Trúc Tổng Thể & Thông Số Benchmark Thực Tế

1. **Tự động dò `accoreconsole.exe` đa máy**:
   - Ưu tiên tham số `--accore` hoặc biến môi trường `KADE_ACCORE_PATH`.
   - Tự động nhận diện đường dẫn cài đặt AutoCAD (`C:\Program Files\Autodesk\AutoCAD 2024–2027\accoreconsole.exe` hoặc qua Windows Registry).
2. **Phân loại trang tức thì (`< 1 ms/trang` bằng `pypdf`)**:
   - Đọc kích thước khổ giấy thực (`mm`), nhận diện khổ chuẩn ISO (`A0`..`A4`), đếm toán tử vẽ vector (`m`, `l`, `c`, `re`, `S` kể cả trong `Form XObject`) và đối tượng ảnh `/Image` để tách tự động từng trang sang 2 luồng: **`VECTOR`** hoặc **`RASTER_SCAN`**.
3. **Tốc độ Benchmark thực nghiệm (AutoCAD 2025 Headless)**:
   - **Toàn phiên 1 trang Vector**: `~1.55 giây` (bao gồm khởi động `accoreconsole.exe` + import + `Readback` + `SAVEAS`).
   - **Chạy gộp nhiều trang (`Single-Session Batch`)**: Trang đầu nạp module C++ `AcPdfImport.arx` mất `~0.7–1.0 giây`; từ **trang thứ 2 trở đi chỉ mất `~39 ms/trang`** (`5 trang / 2,050 đối tượng` hoàn tất trọn gói trong **`2.21 giây`**).
   - **Tái tạo hình học chuẩn gốc**: Tự động nhận diện 4 đoạn cong Bézier bậc 3 thành đúng `CIRCLE` tâm–bán kính (`SPLINE = 0`), gộp nét liền thành `LWPOLYLINE`, giữ nguyên `MTEXT` và Layer PDF gốc.

---

## 2. Cơ Sở Vật Lý Chuẩn Hóa Tỷ Lệ Thực `1:1` (`Sai Số < 0.001 mm`)

- **Quy luật cốt lõi bắt buộc nhớ**: Trong nhân AutoCAD (`-PDFIMPORT` và `PDFUNDERLAY`), `1 đơn vị gốc PDF` luôn bằng **`1 inch` (`72 pt = 25.4 mm`)** bất kể biến `INSUNITS` đang đặt bằng `1` hay `4`.
- Nếu chỉ nhập hệ số tỷ lệ `100` mà quên nhân `25.4`, toàn bộ bản vẽ Model `.dwg` sẽ bị thu nhỏ sai lệch `25.4 lần`!
- **Công thức chuẩn hóa tự động trong `kade_pdf_to_dwg_fast.py`**:
  - Khi xuất Model đơn vị **Milimét (`--unit mm`)** → đặt `MEASUREMENT = 1`, `INSUNITS = 4`:
    $$\text{Factor}_{\text{CAD}} = 25.4 \times \text{DrawingScale}$$
    *(Ví dụ: Bản vẽ A3 tỷ lệ `1:100` → `--drawing-scale 100 --unit mm` → `Factor = 2540.0` → Dầm vẽ dài `50.000 mm` trên giấy PDF ra Model `.dwg` dài đúng **`5000.000 mm`**).*
  - Khi xuất Model đơn vị **Mét (`--unit m`, dùng cho Bình đồ / Trắc dọc tuyến)** → đặt `MEASUREMENT = 1`, `INSUNITS = 6`:
    $$\text{Factor}_{\text{CAD}} = 0.0254 \times \text{DrawingScale}$$
    *(Ví dụ: Bản vẽ `1:100` → `--drawing-scale 100 --unit m` → `Factor = 2.54` → Dầm `50.000 mm` trên giấy ra đúng **`5.000 m`**).*
  - **Khử sai số in `Fit to Paper` (co giãn lệ giấy máy in)**: Truyền cặp `--ref-pdf-mm <đo_trên_giấy_mm>` và `--ref-real-len <kích_thước_ghi_trên_Dim>`, engine tự tính hệ số bù chính xác tuyệt đối.

| Loại Bản Vẽ & Tỷ Lệ In | Đơn Vị Đích (`--unit`) | Tham Số CLI | Hệ Số Nhân Nội Bộ (`Factor`) |
| :--- | :--- | :--- | :--- |
| Khung tên / Chi tiết `1:1` | `mm` (`INSUNITS=4`) | `--drawing-scale 1 --unit mm` | `25.4` |
| Kết cấu Dầm / Trụ cầu `1:50` | `mm` (`INSUNITS=4`) | `--drawing-scale 50 --unit mm` | `1270.0` |
| Kết cấu Tổng thể `1:100` | `mm` (`INSUNITS=4`) | `--drawing-scale 100 --unit mm` | `2540.0` |
| Trắc ngang đường `1:200` | `m` (`INSUNITS=6`) | `--drawing-scale 200 --unit m` | `5.08` |
| Bình đồ tuyến `1:1000` | `m` (`INSUNITS=6`) | `--drawing-scale 1000 --unit m` | `25.4` |

---

## 3. Cú Pháp CLI Thực Chiến (`scripts/kade_pdf_to_dwg_fast.py`)

```powershell
$OutputEncoding = [Console]::OutputEncoding = [System.Text.Encoding]::UTF8

# 1. Kiểm tra nhanh cấu trúc PDF (< 10ms, không mở CAD): phân loại VECTOR / RASTER_SCAN & khổ giấy
python -X utf8 scripts/kade_pdf_to_dwg_fast.py "ban_ve.pdf" --inspect-only

# 2. Chuyển toàn bộ các trang PDF bản vẽ Cầu 1:100 sang DWG chuẩn mm + khôi phục chữ SHX nổ nét
python -X utf8 scripts/kade_pdf_to_dwg_fast.py "ban_ve_cau_1_100.pdf" -o "ban_ve_cau.dwg" --drawing-scale 100 --unit mm --shxtext

# 3. Chuyển trang 1 đến 5 và trang 8 của Bình đồ 1:500 sang hệ đơn vị Mét (m) + xuất JSON Readback
python -X utf8 scripts/kade_pdf_to_dwg_fast.py "binh_do.pdf" -o "binh_do_m.dwg" --pages "1-5,8" --drawing-scale 500 --unit m --json-out "readback.json"

# 4. Hồ sơ PDF pha trộn cả trang Vector lẫn trang Scan giấy (tự gắn nền XREF_PDF_SCAN khóa Layer)
python -X utf8 scripts/kade_pdf_to_dwg_fast.py "ho_so_hon_hop.pdf" -o "ho_so.dwg" --drawing-scale 100 --lock-scan --vectorize-scan
```

---

## 4. Năm Chốt Chặn Kỹ Thuật Chống Treo & Chống Lỗi `100%`

1. **Staging SSD `%TEMP%` thuần ASCII**: Tự động copy tạm PDF sang `%TEMP%` khi chạy `accoreconsole.exe` rồi chép trả `.dwg` về thư mục đích, miễn nhiễm 100% lỗi bảng mã đường dẫn tiếng Việt/chữ Hán trong AutoLISP.
2. **Giữ chuẩn biến hệ thống AutoCAD 2025**: Đặt `PDFIMPORTMODE = 6`, `PDFIMPORTFILTER = 8`, `PDFIMPORTLAYERS = 0` (`pdf`), `PDFSHX = 1`, `PDFOSNAP = 1` (tuyệt đối không gán `PDFIMPORTMODE = 62` gây lỗi rejected).
3. **Chống sập `0xC0000005` với trang `RASTER_SCAN`**: Lệnh `-PDFATTACH` gọi trực tiếp trên `accoreconsole.exe` không có card đồ họa sẽ gây lỗi vùng nhớ `0xC0000005`. Engine giải quyết triệt để bằng cách dựng trước đối tượng `PDFDEFINITION` + `PDFUNDERLAY` (`fade = 35`) trên Layer `XREF_PDF_SCAN` qua `ezdxf` R2018 rồi nạp `/i scan_stage.dxf` gộp chung với các trang `VECTOR` trong cùng 1 phiên.
4. **Pure Core AutoLISP `Readback` (`0%` phụ thuộc COM ActiveX)**: Không gọi `vlax-ename->vla-object` (vốn trả về `nil` trên `accoreconsole`), mà đo trực tiếp hình học DXF (`LINE`, `LWPOLYLINE` có cung tròn bulge, `CIRCLE`, `ARC`) ngay trước lệnh `SAVEAS`.
5. **Chốt thoát tiến trình `_QUIT` + `_Y` + `Timeout`**: Luôn kết thúc `.scr` bằng `_QUIT` kèm `_Y` ở dòng kế tiếp để vượt qua cảnh báo `DBMOD` của `SYSVARMONITOR`, đảm bảo `0%` treo tiến trình ngầm.
