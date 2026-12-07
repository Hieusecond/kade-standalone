# Kỹ Năng Đọc Hiểu & Kiểm Soát Cấu Trúc Bản Vẽ Kỹ Thuật AutoCAD (`cad-drawing-comprehension`)

Sử dụng kỹ năng này **mỗi khi anh yêu cầu đọc, phân tích, kiểm tra, bóc tách dữ liệu hoặc chỉnh sửa bất kỳ file bản vẽ `.dwg` nào**. Kỹ năng này được Kade liên tục cập nhật qua từng dự án thực tế (Cầu – Đường – Metro – Nhà ga – Hạ tầng – Dân dụng).

---

## 1. Quy Tắc Tối Thượng Khi Đọc Bản Vẽ `.dwg`

1. **Chạy ngầm 100% (`accoreconsole.exe` hoặc C# `SideDatabase`)**:
   - Tuyệt đối không mở bản vẽ trên cửa sổ AutoCAD anh đang làm việc.
   - Tuyệt đối không mở file `.json` schema hay dùng công cụ làm bật tab file trên màn hình của anh.
2. **Tự động gọi 1 đến 4 Sub-Agent (`invoke_subagent`) chạy song song**:
   - **Tối thiểu 1 Sub-Agent** khi đọc 1 bản vẽ (chia đôi công việc bóc tách không gian / recheck độc lập).
   - **Từ 2 đến 4 Sub-Agent** khi đọc nhiều bản vẽ, bản vẽ có nhiều khung tờ (Multi-sheet Model/Layout) hoặc vừa đọc hiểu vừa đối chiếu/dịch thuật/kiểm toán.
3. **Bắt buộc bóc tách & kiểm soát độc lập 5 Thông Số Cốt Lõi** dưới đây trước khi thực hiện bất kỳ thao tác can thiệp nào.

---

## 2. Năm (05) Thông Số Cốt Lõi Phải Kiểm Soát Riêng Biệt

### (1) Kiểm Soát Khung Tên & Khung Bản Vẽ (`Title Block & Sheet Frame`)
- **Nhận diện mọi dạng Khung tên**:
  - Khung tên dạng `BlockReference` (ví dụ: `KHUNG TEN`, `BD-TKCS`, `A1`, `A3`, `TITLE_BLOCK`...) hoặc `Xref`.
  - Khung tên vẽ rời bằng `LWPOLYLINE` / `LINE` / `HATCH` đóng khung theo khổ giấy chuẩn (`841x594` cho A1, `420x297` cho A3 nhân với hệ số tỷ lệ `S`).
- **Xác định tọa độ bao (`Sheet BoundingBox [Xmin, Ymin, Xmax, Ymax]`)** của từng tờ bản vẽ trên `Model` (nếu xếp nhiều tờ trên Model) và từng tab `Layout`.
- **Tách riêng vùng dữ liệu Khung tên (`TitleBlock Zone`)**: Thường nằm ở dải đáy hoặc cột phải của tờ bản vẽ; khóa bảo vệ nghiêm ngặt để các lệnh chỉnh sửa hàng loạt bên trong hình vẽ không bao giờ làm lệch/đè chữ khung tên.

### (2) Kiểm Soát Tên Bản Vẽ (`Drawing Title`)
- **Tên Bản Vẽ Chính (`Sheet Title`)**:
  - Trích xuất chính xác từ `AttributeReference` của Block Khung tên hoặc từ các `DBTEXT`/`MTEXT` nằm trong ô **TÊN BẢN VẼ / DRAWING TITLE** (thường ở góc phải dưới hoặc chính giữa đáy khung tên).
  - Kiểm soát đồng bộ **Số hiệu bản vẽ (`Drawing No.`)**, **Hạng mục (`Category/Item`)** và **Thứ tự tờ (`Sheet X of Y`)**.
- **Tên các Hình chiếu / Mặt cắt / Chi tiết (`View Titles`)**:
  - Nhận diện riêng các dòng tiêu đề chính trong lòng bản vẽ (`MẶT BẰNG / PLAN`, `MẶT ĐỨNG / ELEVATION`, `MẶT CẮT / SECTION A-A`, `CHI TIẾT / DETAIL`) dựa vào chiều cao chữ lớn hơn chữ thường, gạch chân hoặc nằm ngay trên/dưới từng cụm hình vẽ.

### (3) Kiểm Soát Khung View & Phân Vùng Hình Vẽ (`Viewports & Drawing Zones`)
- **Trên Paper Space (`Layout`)**:
  - Liệt kê toàn bộ `Viewport` (bỏ qua viewport mặc định ID số 1 của tờ giấy).
  - Ghi nhận: tâm khung nhìn trên giấy (`CenterPoint`), kích thước (`Width x Height`), vùng tọa độ thực đang nhìn vào `Model Space` (`Model Window BoundingBox`), trạng thái khóa (`Locked`) và lớp đóng băng riêng (`Frozen Layers`).
- **Trên Model Space (`Multi-View / Multi-Sheet`)**:
  - Tự động gom cụm không gian (`Spatial Zoning`) để tách biệt từng hình chiếu, mặt cắt, chi tiết, bảng thống kê và ghi chú chung thành các `Zone` độc lập.
  - Mọi đối tượng hình học và text đều phải được gắn nhãn thuộc `Sheet_ID` nào và `View_Zone_ID` nào.

### (4) Kiểm Soát Tỷ Lệ Bản Vẽ (`Scale Control`)
- **Thu thập tỷ lệ từ 3 nguồn độc lập để đối chiếu chéo**:
  1. **Tỷ lệ hình học của Khung / Viewport**: Hệ số `ScaleFactors.X` của Block Khung tên trên Model (ví dụ khung A3 `420x297` phóng lên `84000x59400` -> `S = 200`, tức tỷ lệ `1:200`) hoặc `Viewport.CustomScale` trên Layout.
  2. **Tỷ lệ ghi trong Khung tên**: Text trong ô `TỶ LỆ / SCALE` (`1:100`, `1:200`, `1:50`, `NTS`).
  3. **Tỷ lệ cục bộ dưới từng Mặt cắt / Chi tiết**: Ví dụ `MẶT CẮT A-A (1:50)` nằm trong tờ bản vẽ có tỷ lệ khung `1:200`.
- **Quy đổi chuẩn chiều cao chữ & Dim theo Tỷ lệ khung `S` (Quy tắc `3 - 2D - 2`)**:
  - Chữ Tiêu đề (`Title`): `H_title = 3.0 * S`
  - Chữ Kích thước (`Dimension TXT`): `H_dim = 2.0 * S`
  - Chữ Ghi chú / Thuyết minh (`Normal Text`): `H_text = 2.0 * S`

### (5) Kiểm Soát Tách Biệt Tuyệt Đối Các Nhóm Text (`Isolated Text Categories`)
Toàn bộ đối tượng chữ (`DBTEXT`, `MTEXT`, `ATTRIB`, `MLEADER`, `DIMENSION`, `TABLE`) trong bản vẽ **bắt buộc phải được phân loại thành 6 nhóm riêng biệt** (không bao giờ đánh đồng xử lý chung):

| Mã nhóm | Tên nhóm Text | Đặc điểm nhận diện | Quy tắc kiểm soát riêng |
| :--- | :--- | :--- | :--- |
| **`T1_TITLEBLOCK`** | **Text trong Khung tên** | Nằm trong `TitleBlock BoundingBox` hoặc `Block Attribute` của khung tên | Bảo vệ tuyệt đối; chỉ cập nhật đúng ô được yêu cầu (Tên bản vẽ, Ngày, Tỷ lệ...), giữ nguyên căn lề trong ô. |
| **`T2_VIEW_HEADER`** | **Tên hình chiếu / Mặt cắt / Chi tiết** | Nằm độc lập phía trên/dưới hình vẽ, chiều cao lớn (`~3.0 * S`), thường kèm tỷ lệ `(1:100)` | Áp cao độ chuẩn `3.0 * S`, viết IN HOA, giữ nguyên tâm căn giữa theo hình chiếu. |
| **`T3_GENERAL_NOTES`** | **Ghi chú chung / Thuyết minh kỹ thuật** | Khối `MTEXT` dài hoặc danh sách các dòng chữ xếp thẳng cột ở góc bản vẽ (`GHI CHÚ / NOTES`) | Kiểm soát bề rộng cột (`Width`), khoảng cách dòng (`LineSpacing`), tránh tràn vào hình vẽ hoặc đè lên khung tên. |
| **`T4_CALLOUT_LABEL`** | **Chú dẫn cấu tạo / Leader** | Gắn với `MLEADER`, `LEADER` hoặc mũi tên chỉ vào cấu kiện | Áp cao độ `2.0 * S`, giữ nguyên tuyệt đối điểm neo (`Position` / `AlignmentPoint`) và `WidthFactor` để không đè lên nét vẽ. |
| **`T5_TABLE_CELL`** | **Text trong Bảng biểu / Thống kê** | Nằm trong `ACAD_TABLE` hoặc lưới ô kẻ bằng `LINE`/`LWPOLYLINE` | Kiểm soát theo từng ô `(Row, Col)`, canh lề chuẩn trong ô, thu hẹp `WidthFactor` (`0.75-0.85`) nếu chuỗi dài để không tràn vách bảng. |
| **`T6_DIM_TECH_CODE`** | **Kích thước, Cao độ, Lý trình, Trục & Mã kỹ thuật** | `DIMENSION`, số cao độ (`+12.500`), lý trình (`Km0+200`), kí hiệu trục (`A`, `1`), mác vật liệu/cốt thép (`C30/37`, `%%c16@150`) | **Cấm dịch hoặc làm biến dạng con số/mã kỹ thuật**; kiểm soát cao độ `2.0 * S` đồng bộ. |

### (6) Kiểm Soát Đặc Thù Mặt Cắt Ngang Civil 3D (`AeccDbSectionView` & `BandSet`)
Khi đọc hiểu bản vẽ Trắc ngang Civil 3D (như `TRACNGANG_recover.dwg`), ngoài các đối tượng CAD cơ bản, bắt buộc bóc tách thêm qua `AeccDbMgd.dll` + đệ quy `Entity.Explode()` trong `Transaction` chỉ đọc (`tr.Abort()`):
1. **Độ dài trắc ngang (`Swath Width`) & Cao độ `MSS` (`Datum`)**: Đọc `sv.OffsetLeft` / `sv.OffsetRight` (chuẩn TCVN thường `-20.00m..+20.00m`) và `sv.ElevationMin` (`MSS` chẵn nguyên mét thông qua `LeftAxis.TitleStyle`).
2. **Cấu trúc `SectionViewBandSetStyle`**: Kiểm tra số lượng dải Band thực tế (`Cao độ thiết kế`, `Khoảng cách thiết kế`, `Cao độ tự nhiên`, `Khoảng cách mia`), lưu ý lỗi hoán vị thuộc tính `.GradeBreaksLabelStyleId` và `.SampleLineVerticesLabelStyleId` của `AeccDbMgd.dll`.
3. **Kiểm toán `Explode()` độc lập**: Luôn `Explode()` `SectionView`, `CorridorSection`, `MaterialSection`, `SectionDataBandLabelGroup` và `SectionGradeBreakLabelGroup` để xác nhận 0 nhãn dốc trùng lặp (`CodeSetStyle` phân biệt hoa-thường `"Ledat"` vs `"LeDat"`), 0 vạch Band bắn ngược lên đồ thị (`SkyShootingBandLines == 0`), và 0 đường gióng vượt quá khung cao độ.

---

## 3. Cơ Chế Tự Động Cập Nhật Kỹ Năng Liên Tục (`Continuous Skill Evolution`)
- Mỗi khi đọc một bộ bản vẽ mới có quy ước Khung tên mới, cách bố trí Viewport/Model mới, hoặc phát hiện trường hợp đặc biệt về tỷ lệ / chữ viết, Kade **tự động cập nhật bổ sung mẫu nhận diện vào `SKILL.md` này** (đồng bộ cả ở `.agents/skills/cad-drawing-comprehension/` và `1. AUTOCAD/1. KỸ NĂNG/cad-drawing-comprehension/`) để các lần đọc sau đạt độ chính xác 100% ngay từ bước đầu tiên.

### (7) Mẫu Dàn Trang Trắc Dọc Dài Trên Layout Bằng Tổ Hợp 4 Khung `MView` (`4-Viewport Split Profile Sheet`)
- **Cấu trúc nhận diện (mẫu `ACAD-C3D-TK.dwg` – `KT A3`)**:
  - **Tờ 1**: 2 khung `MView` gộp toàn chiều rộng (`W = 380mm`) lấy cả cột Thước cao độ + Đầu bảng bên trái và đoạn đầu tuyến.
  - **Tờ 2 → Tờ N** (xếp ngang cách đều `ΔX_paper = +480mm` trên Layout): Mỗi tờ tách thành **4 khung `MView`**:
    1. `LEFT_RULER` (Trái-Trên): Khóa cố định `ViewCenter.X` vào cột Thước cao độ ở Model; `ViewCenter.Y` dịch đồng bộ `100%` với `RIGHT_GRAPH` (giữ trong phạm vi vạch thước `[MSS .. MaxElev]`).
    2. `LEFT_HEADER` (Trái-Dưới): Khóa cố định cả `ViewCenter.X` và `ViewCenter.Y` vào tiêu đề Bảng trắc dọc.
    3. `RIGHT_GRAPH` (Phải-Trên): Dịch ngang `ViewCenter.X` theo bước cố định (ví dụ `+315m/tờ`, gối mí `~12.5m`), dịch dọc `ViewCenter.Y` theo bậc chẵn mét để ôm trọn đường đen/đường đỏ và nhãn PVI.
    4. `RIGHT_BAND` (Phải-Dưới): Đồng bộ tuyệt đối `ViewCenter.X == RIGHT_GRAPH.ViewCenter.X` (`sai số 0.000mm`), giữ cố định `ViewCenter.Y` tại Bảng trắc dọc.
- **Lưu ý kỹ thuật `SideDatabase`**: Luôn dùng `DeepCloneObjects` từ cụm `MView` mẫu để bảo toàn `ViewTarget` (DCS offset khác `[0,0,0]`), `FrozenLayers` và `XData`, đồng thời đặt `db.Maxactvp = 64` và `Locked = true` toàn bộ.
