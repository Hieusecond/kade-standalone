# Kỹ năng Tính toán Thủy văn & Thủy lực Công trình Thoát nước Đường ô tô (`highway-hydrology-hydraulics`)

Kỹ năng này đúc kết toàn bộ phương pháp luận, công thức toán học và bảng tra chuẩn mực mà Kade đã học từ bài tập thực chiến cùng **người dùng** để sử dụng lâu dài cho mọi đồ án / dự án Thiết kế Đường ô tô & Cầu cống.

---

## 1. Quy trình 7 Bước Tính toán Thủy văn & Thủy lực Chuẩn Đồ án / Dự án

### Bước 1: Xác định thông số đầu vào & Khoanh lưu vực trên Bình đồ
1. **Thông số thiết kế cơ sở**:
   - Đường ô tô cấp I, II, III (`TCVN 4054:2005` Bảng 30): Tần suất tính toán thủy văn cống và cầu nhỏ $p = 4\%$ (rãnh thoát nước $p = 4\%$; cầu trung/lớn $p = 1\%$).
   - Lượng mưa ngày lớn nhất ứng với tần suất thiết kế $H_{p\%}$ (mm) và **Vùng mưa** (`I..XVIII`): Tra Phụ lục B `TCVN 9845:2013` (Ví dụ: Trạm Dầu Giây – Đồng Nai thuộc **Vùng mưa XVIII**, $H_{4\%} = 189\text{ mm}, H_{1\%} = 239\text{ mm}$).
   - Hệ số nhám sườn dốc $m_s = 0,25$ (cỏ mọc trung bình); hệ số nhám lòng suối $m_L = 7,0$ (lòng suối tự nhiên có cây cỏ/đá lẫn); hệ số chiết giảm hồ ao $\delta = 1,0$ (khi không có hồ ao).
2. **Nguyên tắc khoanh lưu vực & Loại trừ vùng không ảnh hưởng**:
   - Chỉ khoanh phần diện tích địa hình có hướng dốc mặt đất $-\nabla Z$ chảy về phía thượng lưu công trình cắt qua nền đường.
   - **Loại trừ**: Các nhánh suối đổ vào sông chính ở phía hạ lưu sau khi tuyến đã vượt sông, hoặc các sườn đồi chảy xuôi ra kênh tiêu hạ lưu không cắt qua nền đường.
   - **Với lưu vực có suối chính (`LV1, LV2, LV3`)**: Chia thành 3 tiểu lưu vực `A, B, C`:
     - `A` (`1 sườn`): Sườn đồi phía trước cống chảy xuống rãnh biên dọc tuyến về cửa cống.
     - `B` (`2 sườn`): Lưu vực chính của lòng suối tự nhiên (2 sườn đồi hai bên thung lũng).
     - `C` (`1 sườn`): Sườn đồi phía sau cống (từ đỉnh phân thủy kế tiếp chảy ngược dọc rãnh biên về cống).
   - **Với lưu vực khe tụ thủy nhỏ (`LV4, LV5`)**: Chia đôi tại khe tụ thủy thành `A` (`1 sườn trái`) và `B` (`1 sườn phải`).
   - Tổng lưu lượng đỉnh lũ đổ về công trình: $Q_p = \sum q_i = q_A + q_B + q_C$.

---

### Bước 2: Tự động đo Độ dốc trung bình lòng suối $J_L (\text{‰})$ và sườn dốc $J_S (\text{‰})$ từ Bình đồ CAD
Công thức tổng quát theo đường đồng mức (`TCVN 9845:2013`):
$$J_L, J_S = \frac{\sum_{i=1}^{n} (h_{i-1} + h_i) l_i}{\left(\sum_{i=1}^{n} l_i\right)^2} \times 1000 \quad (\text{‰})$$
- **Cách đo $J_L (\text{‰})$**:
  - Với tiểu lưu vực sườn dọc tuyến (`1 sườn` – `1A, 1C, 2A, 2C, 3A, 3C, 4A, 4B, 5A, 5B`): Lấy độ dốc dọc theo rãnh biên/tim tuyến từ đỉnh phân thủy ($Z_{\text{đỉnh}}$) về vị trí cống ($Z_c$): $J_L = \frac{Z_{\text{đỉnh}} - Z_c}{L_{\text{dọc tuyến}}} \times 1000\text{ (‰)}$.
  - Với lưu vực lòng suối chính (`2 sườn` – `1B, 2B, 3B`): Lập bảng các mức cao độ đường đồng mức cắt qua lòng suối $Z_i = Z_c, 20, 25, 30, 35\dots\text{ m}$, tính $h_i = Z_i - Z_c$, chiều dài đoạn suối giữa 2 ĐĐM $l_i$ (m), và tích số $(h_{i-1}+h_i)l_i$.
- **Cách đo $J_S (\text{‰})$**:
  - Kẻ các đường dốc sườn vuông góc với các đường đồng mức `DM` ($\Delta h = 5\text{ m}$ nên $h_i = 0, 5, 10, 15, 20, 25\text{ m}$).
  - Với khu vực `1 sườn`: Đo 1 đường dốc sườn đại diện.
  - Với khu vực `2 sườn`: Đo 2–3 đường dốc sườn đại diện hai bên bờ suối rồi lấy trung bình cộng $J_{S,\text{tb}}$.

---

### Bước 3: Tính Hệ số địa mạo $\Phi_s, \tau_{sd}, \Phi_L$, mô đun đỉnh lũ $A_p\%$ và Lưu lượng $Q_p$
1. **Hệ số dòng chảy lũ $\varphi$ (Bảng A.1 / Bảng `tphi`)**:
   - Với **Đất cấp III**, $H_p = 189\text{ mm}$ ($151 \div 200\text{ mm}$):
     - $F \le 0,10\text{ km}^2 \implies \varphi = 0,92$
     - $0,10 < F \le 1,00\text{ km}^2 \implies \varphi = 0,85$
     - $1,00 < F \le 10,00\text{ km}^2 \implies \varphi = 0,72$
2. **Bề rộng sườn $B$ và Chiều dài sườn dốc $b_s = L_{sd}$**:
   $$B = 0,75 \cdot \frac{F}{2 L} \text{ (km)}, \qquad b_s = L_{sd} = \begin{cases} \dfrac{1000 \cdot F}{0,9 \cdot (L + \sum l_{\text{nh}})} & \text{(1 sườn)} \\[8pt] \dfrac{1000 \cdot F}{1,8 \cdot (L + \sum l_{\text{nh}})} & \text{(2 sườn)} \end{cases} \text{ (m)}$$
3. **Hệ số địa mạo sườn dốc $\Phi_s$ và Thời gian nước chảy trên sườn dốc $\tau_{sd}$ (phút)**:
   $$\Phi_s = \frac{b_s^{0,6}}{m_s \cdot J_S^{0,3} \cdot (\varphi H_p)^{0,4}} \xrightarrow{\text{Nội suy Bảng A.2 theo Vùng mưa}} \tau_{sd}\text{ (phút)}$$
   - *Bảng A.2 (Vùng mưa XVIII)*:
     - $\Phi_s = [1,0;\; 1,5;\; 2,0;\; 2,5;\; 3,0;\; 4,0;\; 5,0;\; 6,0;\; 7,0;\; 8,0;\; 9,0;\; 10,0;\; 12,0;\; 15,0;\; 17,0;\; 20,0;\; 25,0;\; 30,0;\; 35,0]$
     - $\tau_{sd} = [9,2;\; 9,3;\; 9,5;\; 9,7;\; 12,0;\; 20,0;\; 23,0;\; 30,0;\; 40,0;\; 60,0;\; 70,0;\; 80,0;\; 83,0;\; 100,0;\; 130,0;\; 165,0;\; 230,0;\; 300,0;\; 370,0]$
4. **Hệ số địa mạo lòng suối $\Phi_L$ và Nội suy 2 chiều mô đun đỉnh lũ $A_p\%$ (Bảng A.3)**:
   $$\Phi_L = \frac{1000 \cdot L}{m_L \cdot J_L^{1/3} \cdot F^{1/4} \cdot (\varphi H_p)^{1/4}}$$
   - Nội suy tuyến tính 2 chiều (`X, Y, M, N, Z = Ap%`) từ Bảng A.3 theo cặp $(\tau_{sd}, \Phi_L)$.
5. **Lưu lượng đỉnh lũ thiết kế $Q_p$ ($\text{m}^3/\text{s}$)**:
   $$q_i = A_{p,i}\% \cdot \varphi_i \cdot H_p \cdot F_i \cdot \delta_i, \qquad Q_p = \sum q_i$$

---

### Bước 4: Chọn loại công trình & Khẩu độ thoát nước (Phụ lục 16 & 17)
- **Khi $Q_p \le 15 \div 20\text{ m}^3/\text{s}$**: Ưu tiên **Cống tròn BTCT** ($N = 1 \div 3$ cửa, $\Phi = 1,00; 1,25; 1,50; 1,75; 2,00\text{ m}$, chiều dày $\delta = \Phi/10$).
  - Lưu lượng yêu cầu 1 cửa: $q_{yc} = \frac{Q_p}{N} \le [Q]$. Tra **Phụ lục 16** để lấy chiều cao nước dâng $H_{\text{tra}}$ (m) và vận tốc $V_{\text{tra}}$ (m/s).
- **Khi $20 < Q_p \le 65\text{ m}^3/\text{s}$**: Ưu tiên **Cống hộp BTCT** ($N = 2 \div 3$ cửa, $B \times H = 2,0\times 2,0;\; 2,5\times 2,5;\; 3,0\times 3,0\text{ m}$, chiều dày $\delta = H/10$).
  - Lưu lượng đơn vị trên $1\text{ m}$ bề rộng: $q_{yc} = \frac{Q_p}{N \cdot B} \le [q]$. Tra **Phụ lục 17** để lấy $H_{\text{tra}}$ (m) và $V_{\text{tra}}$ (m/s).
- **Khi $Q_p > 65\text{ m}^3/\text{s}$ (Suối chính lớn)**: Ưu tiên **Cầu nhỏ BTCT DƯL** ($L_d = 12,5\text{ m}$ hoặc $18,6\text{ m}$) hoặc Cống hộp khẩu độ lớn nhiều cửa ($3 \times 4,0\times 4,0\text{ m}$).

---

### Bước 5: Kiểm tra Chế độ Kiểm soát Thượng lưu & Hạ lưu của Cống (Mục 6.1 & 6.2)
1. **Chế độ kiểm soát thượng lưu**:
   - Từ $Q/N$ (cống tròn) hoặc $Q/(NB)$ (cống hộp), xác định tỷ số $H_w/D \implies H_w = (H_w/D) \cdot D$.
   - Cao độ mực nước dâng thượng lưu: $EL_{hd1} = EL_{sf} + H_w$.
   - Cao độ mép nền khống chế: $EL_{\text{mép}} = EL_{hd1} + 0,50\text{ m}$.
2. **Chế độ kiểm soát hạ lưu**:
   - Mái dốc hai bên lòng suối $m_1 = \frac{1000}{J_{L,A}}, m_2 = \frac{1000}{J_{L,C}} \implies \beta = \frac{m_1+m_2}{2}, \rho = \sqrt{1+m_1^2}+\sqrt{1+m_2^2}$.
   - Chiều sâu dòng chảy tự nhiên hạ lưu:
     $$TW = \left(\frac{Q_p \cdot n \cdot \rho^{2/3}}{\beta^{5/3} \cdot \sqrt{i}}\right)^{3/8} \quad (\text{với } n = 0,012)$$
   - Chiều sâu phân giới $d_c$ và chiều sâu cửa ra sơ bộ: $d_0 = \max\left(TW,\; \frac{D + d_c}{2}\right)$.
   - Cao độ đáy cống cửa ra $EL_0 = EL_{sf} - L_{\text{cống}} \cdot i$, $EL_{h0} = EL_0 + d_0$.
   - Cột nước thượng lưu tính lại theo hạ lưu: $HW_{\text{tính lại}} = H_f + d_0 - L_{\text{cống}} \cdot i \implies EL_{hd2} = EL_{sf} + HW_{\text{tính lại}}$.
3. **Đánh giá chế độ chảy**:
   - Nếu $EL_{hd1} \ge EL_{hd2} \implies$ Cống làm việc ở **Chế độ kiểm soát THƯỢNG LƯU** ($EL_{hd} = EL_{hd1}$).
   - Nếu $EL_{hd1} < EL_{hd2} \implies$ Cống làm việc ở **Chế độ kiểm soát HẠ LƯU** ($EL_{hd} = EL_{hd2}$).

---

### Bước 6: Xác định Cao độ khống chế Đường đỏ tại Cống, Chiều dài cống & Gia cố chống xói
1. **Cao độ thiết kế khống chế tối thiểu tại tim đường ($H_{\text{khống chế}}$)**:
   - Theo điều kiện mực nước dâng trước cống (cách mép nền $\ge 0,50\text{ m}$):
     $$H_{tk1} = EL_{sf} + H_w + 0,50 + \Delta h_{\text{tim}} \quad (\text{với } \Delta h_{\text{tim}} = 0,5 \times 0,06 + i_n \times (B_{\text{mặt}}/2 + B_{\text{lề gia cố}}) = 0,12\text{ m})$$
   - Theo điều kiện chiều dày kết cấu cống + đệm đất đắp tối thiểu ($0,50\text{ m}$) + kết cấu áo đường ($H_{\text{ad}}$):
     $$H_{tk2} = EL_{sf} + D + \delta + 0,50 + H_{\text{ad}} \quad (\text{cống hộp chịu lực trực tiếp có thể bỏ } 0,50\text{ m đệm đất})$$
   - **Cao độ khống chế tại tim đường**: $H_{\text{khống chế}} = \max(H_{tk1}, H_{tk2})$.
   - **Chiều dài cống**: $L_{\text{cống}} = B_{\text{nền}} + 2 \cdot m_{\text{ta luy}} \cdot \max(0;\; H_{\text{đỏ}} - EL_{sf} - \Delta h_{\text{tim}} - D - \delta)$.
2. **Gia cố thượng/hạ lưu cống**:
   - Chiều dài sân gia cố hạ lưu: $L_{gc-HL} = 3 \cdot D$; thượng lưu: $L_{gc-TL} = 0,4 \cdot L_{gc-HL} = 1,2 \cdot D$.
   - Chiều sâu xói cục bộ hạ lưu: $h_s = 2 \cdot H_{\text{hc}} \sqrt{\frac{D}{D + 2,5 \cdot L_{gc-HL}}}$.
   - Chiều sâu tường chân khay chống xói tối thiểu: $h_{t,\min} = h_s + 0,50\text{ m}$.

---

1. **Kiểm tra chế độ chảy**:
   - Tính $TW, A_0 = \frac{1}{2}\beta \cdot TW^2, V_0 = \frac{Q_p}{A_0}$.
   - Với bê tông mác 150 ($V_{cp} = 7,0\text{ m/s}$), $m = 0,33, N = 0,83, k_1 = 0,47, \Psi = 0,78, \Psi^2 = 0,62, M = m\sqrt{2g} = 1,46, (2m^2)^{1/3} = 0,60$:
     $$H = \frac{\Psi^2 V_{cp}^2}{g(2m^2)^{1/3}} = 5,161\text{ m}, \qquad H_0 = H + \frac{V_0^2}{2g}$$
   - Nếu $TW < N \cdot H \implies$ **Chảy tự do**.
2. **Xác định khẩu độ cầu nhỏ & Chiều sâu nước dâng trước cầu $H_1$**:
   - Khẩu độ tính toán: $L_{oc} = \frac{Q_p}{M \cdot H_0^{3/2}}$.
   - Chọn chiều dài dầm định hình $L_{dh} = 12,5\text{ m}$ (hoặc $18,6\text{ m}$) $\implies$ Khẩu độ thoát nước thực tế $L_{oc1} = L_{dh} - 3,5\text{ m} = 9,0\text{ m}$.
   - Chiều sâu nước dâng trước cầu: $H_1 = H_0 \left(\frac{L_{oc}}{L_{oc1}}\right)^{2/3} < H_0$.
   - Chiều sâu dòng chảy dưới cầu $h_t = k_1 \cdot H_1$; vận tốc dưới cầu $V_t = \frac{Q_p}{h_t \cdot L_{oc1}} < V_{cp} = 7,0\text{ m/s}$.
3. **Cao độ khống chế tại Cầu nhỏ**:
   - Theo mép nền đường đầu cầu: $H_{\text{mép}} = EL_{sf} + \max(H_1 + 0,50;\; H_1 + H_{\text{ad}})$.
   - Theo mặt cầu tối thiểu (khổ tĩnh không $1,50\text{ m}$): $H_{\text{mặt cầu}} = EL_{sf} + 0,88 H_1 + 1,50 + K$ (với $K = h_{\text{dầm}} + 0,20 + H_{\text{ad}}$).

---

## 2. Xuất Dữ Liệu Hình Học Lưu Vực Sạch (JSON/CSV)
- Sau khi đo `F, JL, JS` và đặt Block Cống/Cầu trên bản vẽ `.dwg`, xuất thông số ra `.json`/`.csv` để bàn giao đầu ra chuẩn hóa.
