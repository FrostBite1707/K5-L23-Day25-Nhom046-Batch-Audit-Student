# TK-2 · Ngược hướng 180 độ L-YAW trên toàn bộ lớp Cyclist ở lô lo3

- **Mã:** TK-2
- **Batch:** lo3
- **Mức:** nang
- **Trạng thái:** mở
- **Kiểu:** L-YAW
- **Hiện tượng:** Toàn bộ 38 box lớp `Cyclist` trong `lo3` bị đảo ngược hướng `yaw` khoảng `180°` (`π rad`) so với hướng di chuyển thật, trong khi 138 box lớp `Car` cùng lô có hướng hoàn toàn đúng.
- **Bằng chứng:** `batch_report.json` (`batch_rule_yaw` cảnh báo `lo3:L-YAW`: `cyclist_opp_car8m = 7/17 = 41,2%` và `cyclist_opp_lane_flow = 10/12 = 83,3%`, cao vượt trội so với mọi lô còn lại); `audit_log.csv` dòng 15–19 (soi camera `cam06`/`cam07` thấy `s03f14:p19` và `s04f59:p12` lớp `Car` đúng hướng, nhưng 3/3 `Cyclist` thật trên `cam08` đều có mũi tên box chỉ ngược 180° ra sau lưng người lái). Sau khi xoay `dyaw = +3,1416 rad`, `cyclist_opp_car8m` giảm từ `41,2%` xuống `17,6%`, `cyclist_opp_lane_flow` giảm từ `83,3%` xuống `16,7%`, và 2/2 box Vòng 3 (`audit_log.csv` dòng 38–39) khớp đúng chiều xe.
- **Ví dụ:** `s03f45:p2` (`Cyclist`, `cam08`, `d = 8,3 m`, xe tay ga trắng), `s05f24:p9` (`Cyclist`, `cam08`, `d = 13,4 m`, xe máy điện xanh), `s03f45:p34` (`Cyclist`, `cam08`, `d = 13,7 m`, xe đạp trắng).
- **Tác động:** Ảnh hưởng toàn bộ 38 box `Cyclist` của `lo3`; nếu Release bản gốc sẽ gây sai dự đoán quỹ đạo và lỗi hướng nặng `E1` trên 100% phương tiện hai bánh thật.
- **Đề nghị:** Đội model kiểm tra quy ước góc `yaw` (offset `+π`) ở nhánh giải mã / hậu xử lý riêng cho đầu ra lớp `Cyclist`.
- **Đã làm:** Nhóm đã chạy `scripts/fix_lot.py` với `--class Cyclist --dyaw 3.1416` cho 38 box thành `ket-qua/lo3_fixed.json` và xác minh lại 2 box khác (`s05f24:p30`, `s04f59:p14`); chỉ còn một số lỗi ngược hướng đơn lẻ (ví dụ `s03f45:p17`) và box ma trên cột đèn (`s03f45:p38`).
