# TK-1 · Lệch vị trí mặt bằng L-XY trên toàn bộ lô lo1

- **Mã:** TK-1
- **Batch:** lo1
- **Mức:** nang
- **Trạng thái:** mở
- **Kiểu:** L-XY
- **Hiện tượng:** Toàn bộ 220 box của `lo1` (gồm 142 `Car`, 69 `Cyclist`, 9 `Pedestrian`) bị dịch lệch đồng loạt khoảng `(+0,40, −0,35) m` trên mặt bằng `XY` so với đám mây điểm LiDAR và hình ảnh xe thật.
- **Bằng chứng:** `batch_report.json` (`batch_rule_xy` cảnh báo `lo1:L-XY`: `best_fix_xy_car = [-0,30, +0,30]` với `xy_shift = 0,424 m`, tăng `+8,0%` điểm LiDAR; `best_fix_xy_cyclist = [-0,40, +0,40]` với `xy_shift = 0,566 m`, tăng `+23,6%`); `audit_log.csv` dòng 8–10 (soi camera `cam09`, `cam07`, `cam08` thấy cả `Car` và `Cyclist` đều trượt khỏi thân xe theo cùng vector); sau khi dịch `dx = −0,40 m, dy = +0,35 m`, `xy_shift` về `0,000 m`, `rate_e6` giảm từ `8,2%` xuống `2,3%`, và 3/3 box Vòng 3 (`audit_log.csv` dòng 35–37) khớp khít xe thật.
- **Ví dụ:** `s01f59:p15` (`Car`, `cam09`, `d = 6,2 m`), `s04f15:p1` (`Car`, `cam07`, `d = 6,5 m`), `s03f49:p7` (`Cyclist`, `cam08`, `d = 7,9 m`).
- **Tác động:** Ảnh hưởng 100% (`220/220` box, mọi class) trong `lo1`; nếu Release bản gốc, phần lớn box sẽ lệch tâm `> 0,3 m` (`E7`) và phải chỉnh tay toàn bộ, làm mất lợi ích pre-label.
- **Đề nghị:** Đội pipeline/model kiểm tra lại ma trận ngoại tham số / phép cộng offset tọa độ mặt bằng `(x, y)` khi xuất pre-label cho `lo1` trước khi đẩy lên CVAT.
- **Đã làm:** Nhóm đã chạy `scripts/fix_lot.py` với `--dx -0.40 --dy 0.35` cho toàn bộ 220 box thành `ket-qua/lo1_fixed.json` và xác minh lại 3 box khác (`s01f29:p2`, `s03f21:p7`, `s04f15:p25`); chỉ còn các lỗi lẻ tự nhiên của PointPillars (box ma trên cây ở dải phân cách).
