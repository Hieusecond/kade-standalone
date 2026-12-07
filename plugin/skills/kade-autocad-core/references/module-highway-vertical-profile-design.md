# Kỹ năng Thiết kế & Xử lý Trắc dọc Đường ô tô Thực chiến (`highway-vertical-profile-design`)

Kỹ năng này đúc kết toàn bộ kinh nghiệm thiết kế thực chiến và quy trình can thiệp trực tiếp vào bản vẽ AutoCAD Civil 3D (`.dwg`) bằng .NET API (`AeccDbMgd.dll` / `accoreconsole.exe`) mà **Kade** đã được **người dùng** trực tiếp huấn luyện qua các bài toán xử lý trắc dọc Phương án 1 (`TD1`) và Phương án 2 (`TD2`).

---

## 1. Quy trình 5 Giai đoạn Xử lý Trắc dọc Chuẩn Đồ án & Thực tế Thiết kế

### Giai đoạn 1: Kiểm tra & Làm trơn Đường đen Tự nhiên (`EG Profile Smoothing`) trực tiếp trên Profile Civil 3D
1. **Nhận diện lỗi đường tự nhiên trên Trắc dọc**:
   - **Đoạn đi ngang vô lý (`Flat spot`) tại khe tụ thủy hoặc đỉnh đồi**: Xảy ra khi tuyến cắt liên tiếp qua 2 nhánh của cùng một đường đồng mức trên bề mặt TIN (`TinSurface`), khiến Civil 3D nối phẳng 2 điểm có cùng cao độ (ví dụ `Km4+910` bị phẳng ngang ở `20.00m` dù thực tế là đáy khe tụ thủy `V3`).
   - **Các vi điểm gãy (`Micro-kinks`)**: Các điểm gãy khúc nhỏ trên sườn dốc đều (bước lẻ $\Delta S < 5\text{ m}$ hoặc đổi dốc cục bộ không có đường đồng mức khống chế) làm đường đen bị răng cưa.
2. **Cách can thiệp trực tiếp vào `Profile` trong Civil 3D bằng C# .NET API**:
   - **Không tạo trắc dọc giả**: Mở trực tiếp đối tượng `Autodesk.Civil.DatabaseServices.Profile` (`EG1`, `EG2`) của người dùng.
   - Chuyển chế độ cập nhật từ động sang tĩnh để chỉnh sửa đỉnh PVI:
     ```csharp
     egProfile.UpdateMode = ProfileUpdateMode.Static;
     ```
   - **Khôi phục đáy tụ thủy / đỉnh đồi bị phẳng**: Dùng độ dốc hai sườn kế cận $i_{\text{trái}}, i_{\text{phải}}$ để nội suy cao độ đáy khe thực tế (hoặc đọc từ đường tụ thủy 3D) và cập nhật `pvi.Elevation`.
   - **Làm trơn đường tự nhiên (`Polyline-linear smoothing`)**:
     - Xóa các đỉnh PVI vi mô nằm quá sát nhau ($\Delta S < 3 \div 5\text{ m}$) hoặc các điểm gãy nhỏ nằm giữa 2 điểm chuẩn có độ lệch cao độ $|\Delta z| < 0,15 \div 0,25\text{ m}$ so với đường thẳng nối 2 đầu.
     - **Quy tắc bất di bất dịch**: Đường tự nhiên sau khi làm trơn phải là **các đoạn thẳng nối điểm gãy địa hình thực**, tuyệt đối **không biến đường tự nhiên thành đường cong**.

---

### Giai đoạn 2: Chuẩn hóa & Đổi tên Cọc Đặc biệt (`TD1 - P1 - TC1` tăng dần từ đầu đến cuối tuyến)
1. **Quy ước ký hiệu chuẩn Việt Nam**:
   - Đường cong nằm thứ $k$ ($k = 1, 2, \dots, n$ tính từ `Km0+000` đến cuối tuyến):
     - Tiếp đầu: **`TDk`** (ví dụ `TD1`, `TD2`...)
     - Đỉnh / Phân giác giữa đường cong: **`Pk`** (ví dụ `P1`, `P2`...)
     - Tiếp cuối: **`TCk`** (ví dụ `TC1`, `TC2`...)
2. **Cách đổi tên an toàn trong Civil 3D (`SampleLineGroup.SampleLines`)**:
   - Duyệt toàn bộ `SampleLine` trong `SampleLineGroup`, sắp xếp theo `Station` tăng dần.
   - Nhận diện các cọc đặc biệt bằng khoảng cách lý trình đối với các điểm hình học của `Alignment` (`StartStation`, `MidStation`, `EndStation` của từng cụm đường cong) hoặc tên cọc gốc (`TD`, `P`, `TC`, `ND`, `NC`).
   - **Đổi tên 2 bước (Two-pass rename)**:
     - Bước 1: Đổi sang tên tạm `TMP_REN_...` để tránh lỗi trùng tên (`Duplicate Key`) trong `SampleLineGroup`.
     - Bước 2: Gán tên chính thức `TD1, P1, TC1, TD2, P2, TC2...` theo đúng thứ tự lý trình.

---

### Giai đoạn 3: Đặt Block Cống/Cầu (`CONG_THOAT_NUOC_TK`) trên Đường tự nhiên & Xác định Cao độ Khống chế $H_{\text{kc}}$
1. **Quy luật tỷ lệ trong `ProfileView` của Civil 3D**:
   - Gọi `pv.FindXYAtStationAndElevation(sta, elev, ref x, ref y)` để đổi từ `(Lý trình, Cao độ)` sang tọa độ ModelSpace `(X, Y)`.
   - Khung trắc dọc chuẩn thường có hệ số phóng đại đứng **`V_SCALE = 20.0`** ($1\text{ m}$ lý trình ngang $= 1,0\text{ unit}$ theo trục $X$; $1\text{ m}$ cao độ đứng $= 20,0\text{ units}$ theo trục $Y$).
   - Khi tạo `BlockTableRecord` cho ô vuông Cống hộp $N \times (B \times H)$ đặt tại đáy tụ thủy $(X_{\text{đáy}}, Y_{\text{đáy}})$, phải nhân kích thước ngang ($B$ và bề dày thành $\delta$) với `V_SCALE = 20.0` và nhân kích thước đứng ($H, \delta, H_w, H_{\text{kc}}$) với `V_SCALE = 20.0` để ô cống hiển thị đúng hình vuông trực quan trên trắc dọc.
2. **Công thức bắt buộc khi tính Cao độ khống chế Cống ($H_{\text{kc}}$)**:
   - Phải kiểm tra và cộng **đầy đủ 4 thành phần cấu tạo** từ đáy suối $Z_{\text{đáy}}$ lên tới đỉnh mặt đường hoàn thiện tại tim tuyến:
     1. Chiều cao thông thủy trong lòng cống: $H_{\text{cống}}$ (hoặc đường kính trong $D$).
     2. **Bề dày thành cống / bản nắp đỉnh cống**: $\delta_{\text{thành}} \approx 0,10 \cdot H_{\text{cống}}$ (ví dụ: cống $1,5\text{ m} \Rightarrow \delta = 0,15\text{ m}$; cống $2,0\text{ m} \Rightarrow \delta = 0,20\text{ m}$; cống $3,0\text{ m} \Rightarrow \delta = 0,30\text{ m}$; cống $4,0\text{ m} \Rightarrow \delta = 0,40\text{ m}$).
     3. **Chiều dày lớp đất đệm tối thiểu trên đỉnh vỏ cống**: $h_{\text{đất đệm}} = 0,50\text{ m}$ (để phân bố tải trọng bánh xe và lu lèn).
   - **Hai mức cao độ khống chế vẽ trực tiếp trong Block Cống**:
     - **Vạch Vàng (`Hkc 0 đệm`)**:
       $$H_{\text{kc,0}} = Z_{\text{đáy}} + H_{\text{cống}} + \delta_{\text{thành}} + H_{\text{áo đường}}$$
     - **Vạch Tím (`Hkc có đệm 0,5m` – Cao độ khống chế chuẩn)**:
       $$H_{\text{kc,0.5}} = \max\Big(Z_{\text{đáy}} + H_{\text{cống}} + \delta_{\text{thành}} + 0,50 + H_{\text{áo đường}};\quad Z_{\text{đáy}} + H_w + 0,50 + \Delta h_{\text{tim-vai}}\Big)$$

---

### Giai đoạn 4: Nghệ thuật Kẻ và Tối ưu Đường đỏ Thiết kế (`PVI Optimization`)
1. **Quy tắc chọn 1 mái dốc hay 2 mái dốc khi đi qua vùng tụ thủy**:
   - **Thung lũng suối sâu & rộng, hai bên là đồi cao**: Đi **2 mái dốc** ($i_1 < 0$ xuống suối $\to i_2 > 0$ lên đồi kế tiếp), đặt đỉnh đổi dốc lõm ngay tại cống để giảm tối đa khối lượng đắp ở bụng suối và đào ở hai đồi kế cận.
   - **Khe tụ thủy nhỏ nằm trên sườn dốc một chiều**: Đi **1 mái dốc xuyên qua khe** (miễn là cao độ đường đỏ tại khe $\ge H_{\text{kc,0.5}}$) để **giảm số đỉnh PVI** và giữ chiều dài đổi dốc lớn.
   - **Vị trí Cầu nhỏ / Cầu trung**: Không đặt đáy đường cong đứng lõm ($i = 0\%$) ngay trên mặt cầu không có đất đắp để tránh đọng nước mặt cầu; ưu tiên đi 1 mái dốc qua cầu.
2. **Tuyệt chiêu hạ đỉnh PVI bằng phân cự $E$ của đường cong đứng lõm**:
   - Khi đặt đỉnh PVI lõm tại vị trí cống và bo đường cong đứng bán kính $R_{\text{lõm}}$, mặt đường thực tế tại tim cống sẽ cao hơn đỉnh tiếp tuyến PVI một đoạn phân cự:
     $$E = \frac{T^2}{2 R_{\text{lõm}}} = \frac{L_{\text{cđ}} \cdot \Delta i}{8} \approx +0,35 \div +0,80\text{ m}$$
   - Vì vậy, khi kẻ đường tiếp tuyến PVI, chỉ cần đặt **$Z_{\text{PVI}} \approx H_{\text{kc,0.5}} - E$** (nằm trên vạch Vàng $H_{\text{kc,0}}$ khoảng $+0,10 \div +0,15\text{ m}$). Sau khi bo đường cong đứng lõm, cao độ đường đỏ thực tế $Z_{\text{cong}} = Z_{\text{PVI}} + E$ sẽ tự động vượt lên trên vạch Tím $H_{\text{kc,0.5}}$, giúp **giảm $0,4 \div 0,7\text{ m}$ chiều cao đất đắp trên toàn bộ thung lũng**!
3. **Chiến lược tối giản số đỉnh PVI và xử lý Đào / Đắp ở Đầu tuyến & Cuối tuyến**:
   - **Nguyên tắc tối giản PVI**: Giữ số đỉnh PVI ít nhất có thể (khoảng cách giữa các đỉnh $L_{\text{dốc}} = 350 \div 2.200\text{ m} \gg 150\text{ m}$), chỉ đặt PVI tại các bụng suối chính và các đỉnh đồi lớn giữa 2 suối.
   - **Xử lý Đầu tuyến bị đào sâu / đào quá dài** (khi mặt đất tự nhiên từ `Km0+000` vồng lên đồi cao rồi mới dốc xuống suối `C1`):
     - Thêm **1 đỉnh PVI lồi ngay tại đỉnh đồi đầu tuyến** (ví dụ `Km0+350`, $i_1 = +0,60\%$) rồi mới kéo dốc xuống `C1`. Đường đỏ sẽ ôm sát sườn đồi tự nhiên ($\pm 1\text{ m}$), xóa bỏ hoàn toàn vệt đào sâu kéo dài.
   - **Xử lý Cuối tuyến bị đắp quá nhiều** (khi mặt đất tự nhiên từ suối cuối đi thoải dài rồi mới dựng đứng lên mốc khống chế cuối tuyến):
     - Tuyệt đối không kéo thẳng 1 đường từ suối cuối lên điểm cuối tuyến (sẽ tạo mảng đắp tam giác dày $5 \div 7\text{ m}$).
     - Phải thêm **1 đến 2 đỉnh PVI ở đoạn thoải cuối tuyến** theo dạng **dốc răng cưa thoát nước** ($i = +0,60\% \to -0,60\%$, đảm bảo $|i| > i_{\min} = 0,50\%$ và vẫn vượt trên $H_{\text{kc,0.5}}$ của cống phụ cuối tuyến) để ghìm đường đỏ sát mặt đất tự nhiên tới tận chân dốc cuối (`Km6+500 ~ Km6+600`), sau đó mới kéo dốc $+1,6\% \div +2,6\%$ bám sườn đồi về điểm cuối tuyến.

---

### Giai đoạn 5: Đặt Đường cong đứng Lồi / Lõm & Kiểm tra Đoạn chêm thẳng (`Vertical Curves & Tangent Inserts`)
1. **Các điều kiện tiêu chuẩn bắt buộc (`TCVN 4054:2005` & Thuyết minh Đồ án, $V_{tk} = 60\text{ km/h}$)**:
   - **Độ dốc dọc**: $0,50\% \le |i| \le 7,00\%$ (ưu tiên $0,60\% \div 2,60\%$).
   - **Hiệu đại số 2 độ dốc liền kề**: $\Delta i = |i_1 - i_2| \ge 1,00\%$ phải bố trí đường cong đứng.
   - **Bán kính đường cong đứng tối thiểu**:
     - ĐCĐ Lồi: $R_{\text{lồi}} \ge R_{\text{lồi,yc}} = 2.813\text{ m}$ (ưu tiên đạt mức thông thường $R_{\text{lồi}} \ge 4.000\text{ m}$, thực tế chọn $5.400 \div 13.300\text{ m}$).
     - ĐCĐ Lõm: $R_{\text{lõm}} \ge R_{\text{lõm,yc}} = 1.500\text{ m}$ (thực tế chọn $6.000 \div 13.200\text{ m}$).
   - **Chọn chiều dài đường cong đứng $K = L_{\text{cđ}}$ chẵn bội số $40\text{ m}$**:
     - Chọn $L_{\text{cđ,lồi}} = 160\text{ m}$ ($T = 80\text{ m}$) và $L_{\text{cđ,lõm}} = 200\text{ m}$ ($T = 100\text{ m}$).
     - Nhờ $T$ là bội số của $20\text{ m}$, mọi lý trình `TĐCĐ = LT_PVI - T` và `TCCĐ = LT_PVI + T` đều rơi vào **lý trình chẵn chục / chẵn cọc $20\text{ m}$**!
   - **Điều kiện Chiều dài đổi dốc ($L_{\text{dốc}}$) và Đoạn chêm thẳng ($d_{\text{chêm}}$)**:
     - Khoảng cách giữa 2 đỉnh PVI liên tiếp: $L_{\text{dốc}} \ge 150\text{ m}$.
     - Chiều dài **đoạn chêm thẳng** giữa `TCCĐ` trước và `TĐCĐ` sau:
       $$d_{\text{chêm}} = L_{\text{dốc}} - \left(T_{\text{đầu}} + T_{\text{cuối}}\right) \ge 150\text{ m}$$
     - Nếu bất kỳ đoạn nào có $d_{\text{chêm}} < 150\text{ m}$ hoặc $|i| < 0,50\%$, phải tự động dịch chuyển lý trình/cao độ PVI hoặc điều chỉnh $L_{\text{cđ}}$ cho đến khi toàn tuyến đạt $100\%$.
2. **Kỹ thuật vẽ Đường cong đứng Parabol vào `ProfileView` (hệ số phóng đại đứng `V_SCALE = 20.0`)**:
   - Vì `ProfileView` phóng đại trục $Y$ gấp $20$ lần trục $X$, một cung tròn đơn lẻ trong ModelSpace sẽ bị biến dạng thành elip ở hệ tọa độ thực khi $|i_1| \ne |i_2|$.
   - **Giải pháp chuẩn xác 100%**:
     - Chia mỗi đường cong đứng từ `sTD` đến `sTC` thành các bước $20\text{ m}$ (trùng khít cọc $20\text{ m}$).
     - Tại mỗi bước $20\text{ m}$, tính cao độ parabol chính xác:
       $$z(x) = z_{\text{TĐ}} + g_1 x \pm \frac{x^2}{2 R} \quad (\text{dấu } + \text{ cho ĐCĐ Lõm, dấu } - \text{ cho ĐCĐ Lồi})$$
     - Đổi sang tọa độ ModelSpace $(X_1, Y_1), (X_M, Y_M), (X_2, Y_2)$ qua `pv.FindXYAtStationAndElevation` và gán độ phồng cung tròn `Bulge` cho từng nhịp $20\text{ m}$:
       $$\text{Bulge} = \pm \frac{2 \cdot |Y_M - 0,5(Y_1+Y_2)| \cdot (X_2 - X_1)}{(X_2 - X_1)^2 + (Y_2 - Y_1)^2}$$
     - Tạo đồng thời 3 Layer chuyên biệt trên `ProfileView`:
       - `DUONG_DO_TK` (Màu Đỏ, `LineWeight035`): Đường đỏ thiết kế đã bo cong đứng mượt mà qua các điểm `TĐCĐ -> Đỉnh cong -> TCCĐ` và nối thẳng trên các `Đoạn chêm`.
       - `DUONG_DO_PVI_TK` (Màu Vàng, `LineWeight020`): Đường nối các đỉnh PVI tiếp tuyến kèm vòng tròn đánh dấu đỉnh PVI để bắt điểm `OSNAP` khi tạo `Layout Profile`.
       - `CONG_DUNG_TK` (Màu Xanh lá, `LineWeight025`): Ký hiệu `TĐCĐ`, `TCCĐ`, thanh phân cự $E$, nhãn thông số `DCDk (LOI/LOM): R=...m | K=...m | T=...m | E=...m` và nhãn `i=...% | Ldoc=...m (d_chem=...m)`.
   - **Lưu ý khi chạy `accoreconsole.exe` trên file đang mở trong Civil 3D**:
     - Kiểm tra và xóa các file khóa tạm `*.dwl` / `*.dwl2` trước khi chạy `accoreconsole.exe` để tránh chế độ `Read-Only` khiến lệnh `QSAVE` không ghi được xuống đĩa; đồng thời nhắc người dùng đóng tab cũ (chọn `No`) và mở lại file `.dwg` để nạp bản mới từ ổ đĩa.

---

## 2. Bộ Script & Plugin Mẫu Tham Chiếu
- Plugin C# đặt Block Cống/Cầu, vẽ đường tiếp tuyến PVI và bo Đường cong đứng Lồi/Lõm trên Trắc dọc Civil 3D:
  - `RichPlaceCulvertBlocks.cs` (engine biên dịch sẵn)
- Plugin C# kiểm tra và làm trơn đường đen tự nhiên (`EG1`, `EG2`):
  - `RichSmoothBoth.cs` (engine biên dịch sẵn)
- Plugin C# đổi tên cọc đặc biệt `TD1-P1-TC1` tăng dần:
  - `RichRenameStakes.cs` (engine biên dịch sẵn)
- Script Python tính toán, kiểm tra tự động điều kiện đường cong đứng, đoạn chêm và xuất hình ảnh Preview:
  - [design_vertical_curves.py](../scripts/design_vertical_curves.py)
  - [plot_culvert_blocks_preview.py](../scripts/plot_culvert_blocks_preview.py)
