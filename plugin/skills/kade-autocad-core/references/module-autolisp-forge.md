---
name: autolisp-forge
description: Tự động lập trình, chuẩn hóa an toàn, kiểm thử và lưu trữ/tổng hợp các tiện ích AutoLISP (.lsp) vào kho Google Drive của Kade để tăng tốc thiết kế AutoCAD.
---

# AutoLISP Craft & Catalog Skill - Kade AI

Kỹ năng chuyên sâu giúp Kade lập trình các tiện ích AutoLISP (.lsp) nhanh, chuẩn kỹ thuật, an toàn tuyệt đối và tự động tổng hợp vào kho lưu trữ trên Google Drive.

---

## 🛡️ Nguyên tắc Vàng khi Lập trình AutoLISP

1. **Bảo toàn Bắt điểm & Môi trường vẽ (Crucial)**:
   - Luôn lưu các biến hệ thống quan trọng trước khi can thiệp: `CMDECHO`, `OSMODE`, `CLAYER`, `ORTHOMODE`, `HIGHLIGHT`.
   - **BẮT BUỘC** định nghĩa hàm bẫy lỗi `(defun *error* (msg) ...)` trong hàm chính để nếu người dùng nhấn `ESC` hoặc gặp lỗi, các biến hệ thống trên phải được phục hồi 100%, không làm mất bắt điểm (`OSNAP`) của người dùng!
2. **Ưu tiên Visual LISP (ActiveX)**:
   - Luôn gọi `(vl-load-com)` đầu hàm.
   - Ưu tiên các hàm `vla-*`, `vlax-*` vì tốc độ nhanh hơn và ổn định hơn so với việc gọi `command` truyền thống.
3. **An toàn Bản vẽ**:
   - Nghiêm cấm mọi lệnh xóa toàn bộ bản vẽ (`ERASE ALL`, `ssget "X"` kết hợp xóa không điều kiện).
   - Không can thiệp vào các sysvar bảo mật của AutoCAD (`SECURELOAD`, `TRUSTEDPATHS`).
4. **Trải nghiệm Người dùng (UX)**:
   - Đặt tên lệnh tắt ngắn gọn, dễ nhớ (1-3 ký tự, ví dụ: `TL`, `NN`, `LISO`).
   - Có thông báo in ra dòng lệnh (Command line) rõ ràng ở đầu và cuối lệnh.

---

## 🔄 Quy trình 3 bước BẮT BUỘC mỗi khi Kade tạo LISP mới

Khi anh yêu cầu viết một tiện ích hoặc Kade nhận thấy một thao tác lặp đi lặp lại cần viết Lisp:

1. **Bước 1: Viết mã nguồn và Lưu vào nhóm tương ứng trên Drive**:
   - Thư mục gốc: `%LOCALAPPDATA%\Kade-Standalone\lisps\`
   - Phân loại:
     - `geometry/`: Hình học, đo đạc, tim tuyến, diện tích, góc...
     - `text-dim/`: Xử lý text, mtext, đánh số tăng dần, căn lề, kích thước...
     - `layer-block/`: Quản lý layer, block thuộc tính, đổi tên...
     - `qa-utilities/`: Dọn rác, kiểm tra lỗi bản vẽ, chuẩn hóa...
2. **Bước 2: Tự động Cập nhật Danh mục `LISP_CATALOG.md`**:
   - Mở tệp `%LOCALAPPDATA%\Kade-Standalone\lisps\LISP_CATALOG.md`.
   - Bổ sung ngay 1 dòng mới vào bảng danh mục với đầy đủ: Lệnh tắt, Tên tệp, Nhóm, Công dụng, Cách dùng, Ngày tạo.
3. **Bước 3: Bàn giao & Hướng dẫn Anh sử dụng**:
   - Thông báo lệnh tắt (ví dụ: `Gõ lệnh: TL`).
   - Báo đường dẫn file trên Drive để anh biết.
   - Sẵn sàng dùng `forge_exec_lisp` nạp thẳng vào AutoCAD đang mở nếu anh cần test ngay.

---

## 📁 Cấu trúc Chuẩn của 1 tệp AutoLISP của Kade

```lisp
;;; ==========================================================================
;;; LISP: <TEN_FILE>.lsp
;;; LỆNH: <LENH_TAT>
;;; CÔNG DỤNG: <Mo_ta_ngan_gon>
;;; TÁC GIẢ: Kade AI (AI Pair Programmer)
;;; ==========================================================================

(defun c:<LENH_TAT> ( / <danh_sach_bien_cuc_bo> *error* oldEcho oldOsm)
  (vl-load-com)

  ;; Bẫy lỗi và phục hồi biến hệ thống
  (defun *error* (msg)
    (if oldEcho (setvar "CMDECHO" oldEcho))
    (if oldOsm (setvar "OSMODE" oldOsm))
    (if (and msg (not (wcmatch (strcase msg t) "*break*,*cancel*,*exit*")))
      (princ (strcat "\n[Kade-CAD] Lỗi: " msg))
    )
    (princ)
  )

  (setq oldEcho (getvar "CMDECHO"))
  (setq oldOsm (getvar "OSMODE"))
  (setvar "CMDECHO" 0)

  ;; --- NỘI DUNG XỬ LÝ CHÍNH ---

  ;; Phục hồi và kết thúc
  (setvar "CMDECHO" oldEcho)
  (setvar "OSMODE" oldOsm)
  (princ)
)

(princ "\n[Kade-CAD] Đã nạp <TEN_FILE>.lsp - Lệnh tắt: '<LENH_TAT>'.")
(princ)
```
