# Kỹ Năng Trình Bày & Dàn Trang Tự Động Trắc Dọc Tuyến Dài Trên Layout (`highway-profile-layout-presentation`)

Kỹ năng này chuẩn hóa quy trình dàn trang hàng loạt hàng chục tờ bản vẽ Trắc dọc thiết kế (ví dụ tuyến dài `13,38 km` = **43 tờ A3** trong `ACAD-C3D-TK.dwg`) trên PaperSpace (`Layout`) chỉ trong **< 15 giây** bằng **C# `.NET 10 SideDatabase` + Python Planner + `accoreconsole.exe`**, đảm bảo độ chính xác hình học tuyệt đối `0.000000 mm` và không đụng vào cửa sổ AutoCAD người dùng đang mở.

---

## 1. Cấu Trúc Tổ Hợp 4 Khung `MView` Chuẩn Trình Bày Trắc Dọc (`4-Viewport Split Profile Sheet`)

Trên bản vẽ Trắc dọc xuất sang AutoCAD (`Export to AutoCAD` từ Civil 3D, tỷ lệ Model thường là **Ngang `1m = 1 unit` (`1:1.000`), Đứng `1m = 10 units` (`1:100`)**):

1. **Tờ 1 (Đầu tuyến – `Km0+000`)**:
   - Dùng **2 khung `MView` gộp toàn chiều rộng lòng khung** (`W = 380.00 mm` trên khổ `KT A3`) nhìn trực tiếp từ mép trái cột Thước + Đầu bảng đến hết đoạn đầu tuyến (`~Km0+312`).
2. **Từ Tờ 2 → Tờ Cuối Tuyến (`Tờ N`)**:
   - Khung tên **`KT A3`** xếp ngang liên tiếp cách đều trên `Layout` với bước chuẩn **`ΔX_paper = +480.00 mm/tờ`**.
   - Mỗi tờ gồm **4 khung `MView` (Layer `3` – màu xanh lá, `CustomScale = 1:1`, `Locked = True`)**:

| Ký hiệu vai trò | Vị trí trên tờ A3 | Kích thước mẫu (`mm`) | Quy tắc điều khiển `ViewCenter` (trong `ModelSpace`) |
|---|---|---|---|
| **`LEFT_RULER`** | Trái – Trên (Thước cao độ) | `W = 52.4639`, `H = 148.7147` | **Giữ cố định `X`** tại cột Thước cao độ bên trái; **dịch `Y` đồng bộ 100% (`0.000 mm`) với `RIGHT_GRAPH`**. |
| **`LEFT_HEADER`** | Trái – Dưới (Đầu bảng trắc dọc) | `W = 52.4639`, `H = 102.8423` | **Giữ cố định tuyệt đối cả `X` và `Y`** tại tiêu đề 9 dòng Bảng trắc dọc. |
| **`RIGHT_GRAPH`** | Phải – Trên (Đồ thị trắc dọc) | `W = 327.5361`, `H = 148.7147` | **Dịch ngang `X` cách đều `+315.00 m/tờ`** (gối mí `~12.54 m`); **dịch dọc `Y` tự động theo bậc chẵn mét** bám theo đường đỏ/đường đen & nhãn PVI. |
| **`RIGHT_BAND`** | Phải – Dưới (Số liệu bảng trắc dọc) | `W = 327.5361`, `H = 102.8423` | **Đồng bộ tuyệt đối `X == RIGHT_GRAPH.X` (`sai số 0.000 mm`)** để thẳng cọc/lý trình; **giữ cố định `Y`** tại Bảng trắc dọc. |

---

## 2. Hai Chế Độ Dàn Trang & Thuật Toán Tự Động Bám Cao Độ (`PA2 Hysteresis Tracking`)

### Chế độ PA1 — Trượt Thuần Phương Ngang (`Pure Horizontal Step`)
- Giữ cố định `dY = 0` cho toàn bộ các tờ (áp dụng khi địa hình bằng phẳng, chênh cao toàn tuyến `< 12m` nằm gọn trong chiều cao khung đồ thị `14.87m`).

### Chế độ PA2 (Mặc định Tối ưu) — Trượt Ngang Đều + Nhảy Bậc Cao Độ `Y` Đồng Bộ Thước & Đồ Thị
Khi tuyến dài có các đoạn lên dốc cầu cạn/đồi cao (`+26m ÷ +31.9m`) hoặc hạ thấp xuống vùng trũng (`+2.6m ÷ +4.0m`) vượt quá chiều cao khung `148.71 mm` (`14.87 m`):
1. **Quét bao hình nội dung thực (`Content Envelope`) trên từng tờ `[X_min .. X_max]`**:
   - Tập hợp toàn bộ cao độ Đường đỏ (`FG`), Đường đen (`EG`) và hộp bao `BoundingBox` của các nhãn đỉnh PVI / đường cong đứng (`TĐ-S`, `TC-S`, `R=... K=... L=... P=... T=...`) có `Y > Y_BandTop`.
   - **Loại trừ** nhãn tiêu đề tổng của Profile View (`C-ROAD-PROF-TITL`, ví dụ `'Trắc dọc: TT_QL13...'`) nằm lơ lửng phía trên trần lưới.
2. **Giữ ổn định cao độ giữa các tờ kế tiếp (`Hysteresis Deadband`)**:
   - Chỉ đổi `dY` khi nội dung tờ mới vi phạm khoảng hở an toàn: lề dưới `< 10.0 units` (`1.0 m`) hoặc lề trên `< 5.0 units` (`0.5 m`).
3. **Chọn bậc nhảy `dY` chẵn theo vạch chia chính của Thước (`20.0 units = 2.0 m`) & Kẹp biên Thước (`Ruler Clamp`)**:
   - Chọn `dY` thuộc tập bội số `20.0 units` (`..., -140, -100, -60, -40, 0, +20, ...`) sao cho cân bằng khoảng hở trên và dưới.
   - **Ràng buộc biên cứng (`RulerOOB == 0`)**:
     - Đáy khung `Y_win_min > Y_MSS + 10.0` (tuyệt đối không để chữ `MSS: -6.00` hoặc vạch Bảng trắc dọc lọt vào khung Đồ thị / Thước).
     - Đỉnh khung `Y_win_max <= Y_RulerTop` (ví dụ `Elev +32.00m`, để thanh Thước cao độ bên trái luôn chạy kín đến sát mép trên khung `MView`, không bị hụt khoảng trắng phía trên vạch `32`; nếu PVI sát trần `+31.91m` thì cho phép `dY_max` chạm khít `Y_RulerTop`).

---

## 3. Sáu (06) Quy Tắc Kỹ Thuật Bất Di Bất Dịch Khi Lập Trình `AcDbViewport` (`SideDatabase`)

1. **Bẫy Hệ Tọa Độ `DCS` vs `WCS` (`ViewTarget != (0,0,0)`)**:
   - Bản vẽ xuất từ Civil 3D thường có `vp.ViewTarget` khác `(0,0,0)` (ví dụ `[83780.0769, 1023997.1206, -146.0227]`).
   - `vp.ViewCenter` lưu tọa độ **2D `DCS`**, liên hệ với `WCS` qua `WCS = ViewTarget + ViewCenter_DCS` (khi `TwistAngle == 0`).
   - **Luôn tính bước dịch từ `baseVp.ViewCenter` (DCS)**: `new Point2d(baseRG_Dcs.X + modelDX, baseRG_Dcs.Y + modelDY)`. Tuyệt đối không gán trực tiếp tọa độ `WCS` vào `vp.ViewCenter`!
2. **Luôn dùng `db.DeepCloneObjects` từ cụm tờ mẫu chuẩn cuối cùng**:
   - Clone đồng thời 5 `ObjectId` (`KT A3`, `LEFT_RULER`, `LEFT_HEADER`, `RIGHT_GRAPH`, `RIGHT_BAND`) vào `Layout.BlockTableRecordId` để bảo toàn 100% `ViewTarget`, `ViewDirection`, `TwistAngle`, `FrozenLayers`, `Layer` và `XData` (`ACAD` `MVIEW`).
3. **Chuẩn hóa Tỷ lệ `1:1` tuyệt đối & Khóa `Locked = true`**:
   - Mở khóa tạm `cVp.Locked = false`, gán `CenterPoint`, ép `cVp.ViewHeight = cVp.Height` cho `LEFT_RULER` và `RIGHT_GRAPH` (triệt tiêu sai số `1:1.0001`), gán `ViewCenter`, sau đó khóa cứng `cVp.Locked = true` (đồng thời khóa luôn mọi `MView` ở các tờ mẫu trước đó nếu bị quên khóa).
4. **Bảo vệ Viewport Camera tổng của PaperSpace**:
   - Không bao giờ xóa hoặc dịch chuyển `Viewport` tổng của Layout (`Layer == "0"`, `Target == [0,0,0]` hoặc `Number == 1` khi mở Active). Chỉ lọc các `MView` thuộc Layer khung nhìn (ví dụ `Layer == "3"`).
5. **Tối ưu `db.Maxactvp = 64` & Kích hoạt Cache qua `accoreconsole.exe`**:
   - Gán `db.Maxactvp = 64` khi lưu `SideDatabase`, sau đó mở lại file kết quả bằng `accoreconsole.exe /i "<out.dwg>"` chuyển `CTAB` sang `Layout1`, chạy lệnh `VERIFY_PROFILE_SHEETS` và `QSAVE` để AutoCAD cấp phát `Viewport.Number` chuẩn và lưu cache Layout.
6. **Chạy ngầm 100% & An toàn File đang mở**:
   - Nếu người dùng đang mở file gốc `.dwg` trên AutoCAD (có `.dwl`/`.dwl2`), bắt buộc copy qua `FileShare.ReadWrite` sang bản tạm trong `scratch/`, xử lý ngầm và lưu thành `<TenFile>_PA2_315m.dwg` ngay cùng thư mục gốc — tuyệt đối không đụng vào phiên AutoCAD đang mở.

---

## 4. Quy Trình Thực Thi Tốc Độ Cao "One-Shot" (`< 15 Giây`)

Sử dụng bộ công cụ dựng sẵn đã biên dịch sẵn `.dll` trong `scripts/` và `1. AUTOCAD/2. LISP & TOOLS/civil3d-csharp/RichProfileLayoutEngine/`:
1. **`DUMP_PROFILE_LAYOUT`**: Xuất JSON thông số các tờ mẫu trên `Layout` + text cao độ/nhãn trắc dọc trên `Model`.
2. **`plan_profile_sheets.py`**: Tự động nhận diện tờ mẫu cuối cùng, tính số tờ cần thêm đến hết tuyến, lập mảng `DyPlan` theo PA2 và xuất `job_config.json`.
3. **`GENERATE_PROFILE_SHEETS` + `VERIFY_PROFILE_SHEETS`**: Sinh hàng loạt tờ mới trong 1 Transaction và kiểm toán Readback đạt 5 tiêu chí tuyệt đối: `Locked = 100%`, `Step_PaperX = 480.0mm`, `Step_ModelX = 315.0m`, `|Graph.X - Band.X| = 0.000mm`, `|Ruler.Y - Graph.Y| = 0.000mm`, `ClippedItems = 0`, `RulerOOB = 0`.
