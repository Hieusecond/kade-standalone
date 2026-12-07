# Thiết Kế Corridor, Trắc Ngang Chuẩn TCVN & Bóc Tách Khối Lượng Civil 3D (`highway-corridor-cross-section-design`)

## 1. Kho Template Chuẩn Của Kade (`templates/` — Tái Sử Dụng Mọi Dự Án)
Kade đã đóng gói sẵn bộ **Master Template Trắc Ngang + Trắc Dọc + Subassembly chuẩn TCVN** ngay trong thư mục kỹ năng này (đồng bộ tự động lên Google Drive cho mọi máy):
1. **Bản vẽ Template Style chuẩn Việt Nam**: [`templates/TEMPLATE_TRAC_NGANG_CHUAN.dwg`](../templates/TEMPLATE_TRAC_NGANG_CHUAN.dwg) & [`templates/TEMPLATE_TRAC_NGANG_CHUAN.dwt`](../templates/TEMPLATE_TRAC_NGANG_CHUAN.dwt)
   - Chứa trọn bộ **149 Style chuẩn TCVN** đã làm sạch sẵn:
     - `SectionViewStyle`: **`"Trắc ngang VN"`** (tỷ lệ `1:200`, tiêu đề `"Tim <Tuyến> / CỌC: ... / Km: ..."`, chữ `"MSS:xx.00"` góc trái dưới qua `LeftAxis.TitleStyle`, trục đáy xanh `[-20.40..+20.40m]`).
     - `SectionViewBandSetStyle`: **`"Bảng trắc ngang VN"`** gồm đúng **4 dải Band dưới** (`CAO ĐỘ THIẾT KẾ (M)`, `KHOẢNG CÁCH THIẾT KẾ (M)`, `CAO ĐỘ TỰ NHIÊN (M)`, `KHOẢNG CÁCH MIA (M)`, cao `6.5mm = 1.30m`, ô đầu bảng rộng `30mm = 6.00m` viền xanh `ACI 86`, `Gap = 0.0`, đã gỡ bỏ band rác `"DauCo"`).
     - `MarkerStyle` & Block **`"CO"`**: Cờ đôi tim đường màu hồng (`ACI 212`, `Layer "C-ROAD-MARK"`, `Scale = 0.828`) gắn qua `sv.ProfileGradePoints`.
     - `CodeSetStyle`: **`"MCN_TT"`** đã lọc sạch 100% nhãn trùng lặp (chú ý mã Link phân biệt hoa-thường!): chỉ gắn `"Độ dốc"` (`%` + mũi tên vàng) cho `["MatDuong", "LeGiaCo", "LeDat"]`, gắn `"HL-Dốc Taluy đường"` (`1:m`) cho `["Taluy"]`, và tô hatch 4 lớp KCAĐ (`V_BTN 12.50`, `V_BTN 19.0`, `TJ_CPDDL1`, `V_BTN hạt trung`).
     - `ShapeStyles` & `SectionStyles`: `"Đào nền"` (`AR-SAND ACI 64`), `"CB-Đắp"` (`ANSI31 ACI 252`), `"_No Shading"`, `"12-V3Tools-Đất đắp vỉa hè"` (`AR-SAND ACI 9`), `"Cắt ngang tự nhiên VN"`, `"Cắt ngang thiết kê VN"`, `"Bottom"`, đường gióng `"Giong TK"` (`Weeding = 0.15m`) & `"Giong TN"` (`Weeding = 1.00m`), font `arial` (`XScale = 0.85`), nét `DASHED2`.
     - Tích hợp sẵn cả bộ 9 Band **`"Trắc dọc Giao Thông"`** để dùng chung một Template duy nhất cho cả Trắc dọc lẫn Trắc ngang.
2. **Mẫu Subassembly Tham Số Động Chuẩn TCVN**: [`templates/Sub_DuongOTo_TCVN_Chuan.pkt`](../templates/Sub_DuongOTo_TCVN_Chuan.pkt)
   - **100% tham số động** (`B_PXC`, `i_PXC`, `h1_BTNC125`, `h2_BTNC19`, `h3_CPDD`, `h4_CPTN_PXC`, `B_LGC`, `i_LGC`, `h4_CPTN_LGC`, `B_LD`, `i_LD`, `b_Ranh`, `h_Ranh`, `m_Ranh`, `m_Dao`, `m_Dap` — tùy biến cho mọi cấp đường I..VI, đồng bằng hay miền núi).
   - **Chuẩn hình học vai đường `LEGIACO` + `DAODAPTALUY`**: Kéo dài lớp móng dưới `CPTN_LGC` chạy suốt dưới đáy vai đường/lề đất rồi đóng **thành khuôn thẳng đứng** tại mép vai đường (tuyệt đối không vát chéo `+124%`), tạo Shape kín `DapLeDat` (`Shape_DAPDMR`) cho phần đất đắp vai đường trên lớp móng, và bắn chân taluy đào `SlopeToSurface` trực tiếp từ đáy rãnh ngoài (`P7`) đảm bảo **100% cọc bắt dính mặt đất tự nhiên** (kể cả đào rất nông).

---

## 2. Nguyên Tắc Bất Di Bất Dịch (0 Gán Cứng & Chạy Ngầm 100%)
1. **Không bao giờ gán cứng con số của dự án cũ**: Mọi bề rộng mặt/lề/vai, chiều dày lớp áo đường, độ dốc ngang/taluy, lý trình ngắt nhịp cầu, bước cọc và bề rộng lấy mẫu đều đọc động từ `corridor_project_config.json` của từng dự án (theo mẫu [`corridor_project_config.template.json`](./corridor_project_config.template.json)).
2. **Chạy ngầm 100% qua `AccoreConsole` (`BelowNormal`) + 1–4 Sub-Agent**:
   - Tuyệt đối không dùng `read_file`/`edit_file`/`write_file` trực tiếp, không đọc `.json` MCP schema, không gọi `forge_view_capture` hay can thiệp cửa sổ Civil 3D anh đang mở.
   - Nếu bản vẽ nguồn đang có file khóa `.dwl`/`.dwl2`, copy sang thư mục tạm `%TEMP%\Kade-Standalone\` để xử lý ngầm qua `C:\Program Files\Autodesk\AutoCAD 2025\accoreconsole.exe /i "<dwg>" /s "<scr>" /product C3D /language en-US`.

---

## 3. Quy Trình Chuẩn 5 Bước Thực Thi Tự Động Từ A–Z

### Bước 1: Quét Tự Động Bản Vẽ Nguồn (`RICH_C3D_INSPECT_CORRIDOR`)
- Dùng Sub-Agent đọc ngầm bản vẽ `.dwg` để kiểm kê chính xác tên `Alignment`, `Surface` (`EG`), `Profile` (Đường đen `EG1` / Đường đỏ `DTK1`), `SampleLineGroup` cọc hiện hữu (`COC1`), vị trí các Cống/Cầu trên tuyến và tọa độ vùng trống trên ModelSpace.
- **Bảo vệ `SampleLineGroup` gốc**: Chỉ mở `SampleLineGroup` cũ ở chế độ `OpenMode.ForRead` để lấy danh sách `(Name, Station)` của toàn bộ cọc (tuyệt đối không bật/tắt `IsSampled` trên nhóm cọc cũ để tránh lỗi `ErrorStatus = 53 / FilerError`), sau đó tạo `SampleLineGroup` mới sạch sẽ với tiền tố `"CỌC: " + st.Name`.

### Bước 2: Clone Bộ Style Trắc Ngang Chuẩn Việt Nam Từ `TEMPLATE_TRAC_NGANG_CHUAN.dwg`
- Gọi `TcvnSectionStyling.CloneStylesFromReferenceTemplate` sử dụng `StyleBase.ExportTo(exportIds, destDb, StyleConflictResolverType.Override)` từ [`templates/TEMPLATE_TRAC_NGANG_CHUAN.dwg`](../templates/TEMPLATE_TRAC_NGANG_CHUAN.dwg).
- **Lý do kỹ thuật cốt lõi**: Trong `AeccDbMgd.dll`, hai thuộc tính `.GradeBreaksLabelStyleId` và `.SampleLineVerticesLabelStyleId` của `SectionDataBandStyle` bị đảo con trỏ nội bộ; clone trực tiếp qua `ExportTo` giữ nguyên 100% cấu trúc C++ gốc, chữ không bị xô lệch và không sinh vạch trắng bắn ngược lên đồ thị.

### Bước 3: Dựng Assembly, Chạy Corridor Đa Phân Đoạn & Tạo Bề Mặt Shrink-Wrap (`Top` & `Datum`)
- Nạp [`templates/Sub_DuongOTo_TCVN_Chuan.pkt`](../templates/Sub_DuongOTo_TCVN_Chuan.pkt) cho 2 phía Phải/Trái (thiết lập đồng thời `sub.Side` và `sub.ParamsLong["Side"].Value` theo quy tắc đảo bit của SAC).
- Chia `BaselineRegion` tự động ngắt qua nhịp Cầu (`bridge_gaps`), chèn thêm mặt cắt sát mố cầu (`±0.01m`), gán `SubassemblyTargetInfo` tới bề mặt tự nhiên `EG` và gọi `corridor.Rebuild()`.
- Tạo 2 bề mặt `CorridorSurface` (`Top` từ mã `"Top"`, `Datum` từ mã `"Datum"`), bọc biên tự động `Boundaries.AddCorridorExtentsBoundary(...)` và gọi `corridor.Rebuild()` (**cấm gọi `TinSurface.Rebuild()` sau đó** để không làm mất đường biên Shrink-Wrap!).

### Bước 4: Cắt SampleLines (`-20m..+20m`), Tính QTO 3 Bề Mặt & Xuất Lưới SectionViews `1:200`
- Thiết lập `db.Cannoscale = "1:200"` và `UnitZoneSettings.DrawingScale = 0.2` **trước** khi xuất mặt cắt; bật sẵn `IsSampled = true` trên 4 nguồn (`EG`, `Corridor`, `Top`, `Datum`) trước khi gọi `SampleLine.Create`.
- **Độ dài trắc ngang chuẩn**: Mặc định `-20.00m` đến `+20.00m` (`40.00m`), tự động mở rộng cộng biên an toàn `+3.0m` nếu có cọc đào sâu/đắp cao vươn quá `18.0m`.
- **Kiến trúc QTO 3 Bề Mặt (`Dao_Nen` + `Dao_Khuon` + `Dap_Nen`)**:
  - `Dao_Nen` (`Cut`: `Below EG & Above Top`, `ShapeStyle = "Đào nền"` `AR-SAND ACI 64`): chỉ tô hatch chấm cát phía trên mặt đường/rãnh thiết kế, không bao giờ đè bẩn lên 4 lớp hatch KCAĐ!
  - `Dao_Khuon` (`Cut`: `Below EG & Below Top & Above Datum`, `ShapeStyle = "_No Shading"`): cộng đủ 100% thể tích đào khuôn đường vào `AreaResult.CutArea` nhưng tắt hatch để nhường chỗ cho hatch KCAĐ của `CorridorSection`.
  - `Dap_Nen` (`Fill`: `Above EG & Below Datum`, `ShapeStyle = "CB-Đắp"` `ANSI31 ACI 252`) + 9 vật liệu Structure (`8` lớp KCAĐ tắt `AreaFill` chống chồng hatch + `DapLeDat` dùng `"12-V3Tools-Đất đắp vỉa hè"`).
- **Bố trí Lưới SectionViews & Gắn Band**: Xếp lưới `9` cột (`DX = 80.0m`, `DY = -40.0m`), cao độ `ElevationMin = Floor(minZ) - 2.0` (`MSS` nguyên mét), gắn cờ tim `"CO"` qua `sv.ProfileGradePoints`, và trỏ `Section1Id = Top`, `Section2Id = EG` cho cả 4 dải Band dưới.

- **Bắt buộc chạy lệnh `RICH_C3D_AUDIT_SECTIONS`** mở lại file `.dwg` ở phiên `AccoreConsole` thứ hai (`_QUIT / Y`) và đệ quy `Entity.Explode()` để kiểm tra 5 chỉ tiêu `0 lỗi`:
  1. `MissingDaylight == 0` (`100%` cọc bắt dính mặt đất).
  2. Thành ngoài khuôn đường thẳng đứng tại mép vai đường, có đủ Shape `DapLeDat`.
  3. Nhãn độ dốc xuất đúng 1 lần (`2.00%`, `2.00%`, `6.00%` + `1:1.0` / `1:1.5`), không chồng chữ, không ghi `0.00%` ở đáy rãnh.
  4. `SkyShootingBandLines == 0` & `OutOfBoundsDropLines == 0`.
  5. Chênh lệch thể tích giữa Civil 3D QTO và tích phân hình học `cp.XYZ.Z` `< 0.05%`.

---

## 4. Tài Nguyên Mã Nguồn, Template & Tham Chiếu Trong Skill
- **Templates chuẩn TCVN**:
  - Bản vẽ Style mẫu: [`templates/TEMPLATE_TRAC_NGANG_CHUAN.dwg`](../templates/TEMPLATE_TRAC_NGANG_CHUAN.dwg) & [`templates/TEMPLATE_TRAC_NGANG_CHUAN.dwt`](../templates/TEMPLATE_TRAC_NGANG_CHUAN.dwt)
  - Mẫu Subassembly động: [`templates/Sub_DuongOTo_TCVN_Chuan.pkt`](../templates/Sub_DuongOTo_TCVN_Chuan.pkt)
- **C# .NET 8 Civil 3D Cross-Section & QTO Engine**:
  - Bộ engine đầy đủ (Build + Clone Style + QTO + Explode Audit): [`scripts/RichTcvnSectionEngine/`](../scripts/RichTcvnSectionEngine/) (`RichTcvnSectionEngine.dll` — lệnh `RICH_C3D_BUILD_SECTIONS_QTO` & `RICH_C3D_AUDIT_SECTIONS`)
  - Engine quét kiểm kê nhanh: [`scripts/RichCorridorCrossSectionEngine.cs`](../scripts/RichCorridorCrossSectionEngine.cs) (`RICH_C3D_INSPECT_CORRIDOR`)
- **Mẫu Cấu Hình & Tài Liệu API Sâu**:
  - Cấu hình mẫu dự án: [`references/corridor_project_config.template.json`](./corridor_project_config.template.json)
  - Cẩm nang API & 8 bài học xương máu Civil 3D: [`references/civil3d-full-api-capabilities.md`](./civil3d-full-api-capabilities.md)
