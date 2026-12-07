# Module: KADE TOOLS v3.6.1 — Chuẩn Hóa Tỷ Lệ 1:1, Đồng Bộ Text/Font & Đổi Khung Tên XREF Toàn Dự Án (1 Click)

## 1. Phạm Vi & Kiến Trúc Tích Hợp Vào KADE TOOLS (`KadeTools_v361.dll`)
- **Plugin nguồn C# (.NET 8 — AutoCAD 2025–2027)**: `%APPDATA%\Autodesk\ApplicationPlugins\HieuInfraCadTool.bundle\`
- **Bundle cài đặt tự động khởi chạy**: `%APPDATA%\Autodesk\ApplicationPlugins\HieuInfraCadTool.bundle\Contents\Win64\KadeTools_v361.dll` (`PackageContents.xml` v3.6.1)
- **Bố cục Ribbon gọn 2 Panel trên Tab `KADE TOOLS`**:
  1. **Panel `CẤU KIỆN HẠ TẦNG`** → Nút lớn **`CẤU KIỆN HẠ TẦNG`** (`KADE_CAUKIEN` / `CAUKIEN`) → mở bảng chọn 6 thẻ (`InfraSelectorWindow`: Cống hộp `VECONG2`, Hố ga 3 tờ A3 `VEHOGA`, Rãnh `VERANH`, Tường chắn `VETUONGCHAN`, Mương `VEMUONG`, Cống tròn `VECONGTRON`). Toàn bộ 16 lệnh tắt cũ vẫn giữ nguyên.
  2. **Panel `CHUẨN HÓA BẢN VẼ`**:
     - Nút **`CHUẨN HÓA TỶ LỆ & TEXT`** (`KADE_CHUANHOA` / `CHUANHOA` / `KADE_SCALE11` / `KADE_TEXT`) → mở `DrawingStandardizeWindow` Tab 1 (Scale 1:1 + Chiều cao/Width Text + Sửa lỗi Font).
     - Nút **`ĐỔI KHUNG TÊN DỰ ÁN`** (`KADE_DOIKHUNG` / `DOIKHUNG` / `KADE_THAYKHUNG`) → mở thẳng `DrawingStandardizeWindow` Tab 2 (Đổi khung tên toàn dự án bằng 1 click).

## 2. Cơ Chế 4 Mũi Nhọn Của KADE TOOLS v3.6.0

### 2.1. Đồng Bộ Tỷ Lệ Bản Vẽ Về 1:1 (`DrawingStandardizeEngine.cs`)
- Chỉ dùng Dim tuyến tính không ghi đè text (`DimensionText` rỗng hoặc `<>`) để xác định `DIMLFAC` thực của từng cụm.
- **Đơn tỷ lệ (`×40`, `×10`...)**: Scale đồng nhất ModelSpace, ép `Dimlfac = 1.0`, nhân `Dimscale = oldDsc * sf`, gọi `RecomputeDimensionBlock(true)`, nhân `Leader.Dimscale` và `LTSCALE`, chuẩn hóa mọi `DimStyle` về `Dimlfac = 1.0`.
- **Đa tỷ lệ nhiều khung**: Tự phân khung tên / cụm đảo hình học; trong mỗi khung phóng khung & cụm lớn nhất theo $S_{\max}$, dịch tâm mọi cụm nhỏ hơn ($s_j < S_{\max}$) vào đúng ô đã phóng $S_{\max}$ rồi scale theo $s_j$ → **đảm bảo toán học 0% chồng đè**; nhiều khung xếp ngang giãn cách `10%`.

### 2.2. Đồng Bộ Chiều Cao & Width Factor Của Text (2 Cấp: Đầu Mục Lớn & Chữ Chi Tiết)
- Phân loại `PreClassifyTexts` TRƯỚC khi scale để không bị lệch ngưỡng trên bản vẽ đa tỷ lệ.
- Tách **Đầu mục lớn** (`Height >= Threshold` hoặc tiêu đề ngắn `%%u`, `\L`, `MẶT CẮT`, `MẶT BẰNG`, `CHI TIẾT`, `SƠ ĐỒ`, loại trừ dòng `TỶ LỆ: 1/...` và ghi chú > 90 ký tự) vs **Chữ chi tiết**; bóc sạch `\H...;` & `\W...;` cứng trong `MText.Contents`.

### 2.3. Sửa Lỗi Font Tiếng Việt (`VietnameseFontConverter.cs`)
- Đọc bảng mã gốc của từng `TextStyle` TRƯỚC khi đổi font (nhận diện `TCVN3` `.Vn*`/`.Vn*H`, `VNI-Windows`, kèm heuristic), bỏ qua chuỗi đã là Unicode chuẩn để không chuyển mã kép, bảo toàn 100% mã điều khiển CAD (`%%c`, `%%d`, `%%p`, `%%u`, `\P`, `\L`, `\U+XXXX`).
- Xóa `\f...;` cứng trong `MText`, chuẩn hóa toàn bộ `TextStyle` (`DBText`, `MText`, `Dimension`, `MLeader`, `Attribute`, `Table`, Block) về Font Unicode (`Arial`, `Times New Roman`, `Tahoma`, `Segoe UI`, `Calibri`).

### 2.4. Đổi Khung Tên Toàn Bộ Dự Án Thành XREF Bằng 1 Click (`TitleBlockSwapEngine.cs`)
- **Chế độ mặc định — Gắn dạng XREF (giống `Select New Path`)**:
  - Tự động chuyển **cả Khung tên XREF cũ lẫn Block khung tên nhúng cũ** sang **XREF khung tên mới** (`AttachXref` hoặc `OverlayXref`), tự `DetachXref` khung XREF cũ / `Purge` Block cũ, đổi tên XREF mới đúng theo tên file khung tên, tự tính **Relative Path** (`.\KHUNG.dwg`, `..\KHUNG.dwg`) hoặc **Full Path** chuẩn xác trên cả thư mục con (vẫn giữ tùy chọn `Block nhúng` khi cần gửi file độc lập).
  - Quét đồng thời cả **ModelSpace** lẫn **tất cả các Layout (PaperSpace)**, khớp tọa độ & tỷ lệ chính xác `0.0000 mm`, đưa khung mới xuống dưới cùng (`DrawOrder → Back`), tự bỏ qua chính file khung tên nguồn và sao lưu 100% bản gốc vào `%LOCALAPPDATA%\HieuInfraCadTool\TitleBlockBackup\`.
- **Quy tắc bắt buộc khi xử lý `SideDatabase`**: Luôn chuyển `HostApplicationServices.WorkingDatabase = sideDb` trong khối `try/finally`; gắn XREF bằng đường dẫn tuyệt đối trước rồi mới gán `newBtr.PathName = relativePath` ở Transaction cuối trước `SaveAs` để mở lại trong thư mục dự án luôn ở trạng thái **`Loaded`**.

## 3. Lệnh Chạy Ngầm Cho Kade (`accoreconsole.exe`)
- **Chuẩn hóa Tỷ lệ / Text / Font**:
```
_.NETLOAD
"%APPDATA%/Autodesk/ApplicationPlugins/HieuInfraCadTool.bundle/Contents/Win64/KadeTools_v361.dll"
KADE_BATCH_CHUANHOA
1,1,1,2.2,25.0,0.85,16.0,0.78,Arial,arial.ttf
_.SAVEAS

"output.dwg"
```
- **Đổi khung tên XREF hàng loạt toàn thư mục dự án (1 click ngầm)**:
```
_.NETLOAD
"%APPDATA%/Autodesk/ApplicationPlugins/HieuInfraCadTool.bundle/Contents/Win64/KadeTools_v361.dll"
KADE_BATCH_SWAPTB
"C:/Path/To/NewTitleBlock.dwg"
"C:/Path/To/ProjectFolder"
```
- **Kết quả kiểm định thực tế (v3.6.1)**:
  - Chuẩn hóa tỷ lệ & Text/Font: `508/508` Dim đạt `non1 = 0`, `disp_diffs = 0`, `63/63` TextStyle về `arial.ttf`, chuyển mã TCVN3/VNI chuẩn 100%.
  - Đổi khung tên sang XREF trên thư mục nhiều thư mục con (gồm cả file XREF cũ ở Model + Layout lẫn file Block nhúng cũ): **`3/3` file, `7/7` khung chuyển thành XREF (`isXref=YES`, `isLoaded=LOADED`, Relative Path `.\...` & `..\...`), sai số `0.0000 mm`, `0` lỗi**.
