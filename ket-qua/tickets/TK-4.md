# TK-4 · Sai độ cao L-Z (bay lơ lửng +0,45 m) trên toàn bộ lô lo6

- **Mã:** TK-4
- **Batch:** lo6
- **Mức:** nang
- **Trạng thái:** mở
- **Kiểu:** L-Z
- **Hiện tượng:** Toàn bộ 192 box thuộc cả 3 lớp (`128 Car`, `59 Cyclist`, `5 Pedestrian`) của `lo6` đều bị nâng cao lên khỏi mặt đường khoảng `+0,45 m`, làm `70,3%` box trong lô dính cờ `E2`.
- **Bằng chứng:** `batch_report.json` (`batch_rule_base` cảnh báo `lo6:L-Z`: `median_base_car = −1,230 m`, `base − ground_z = +0,518 m` so với chuẩn `+0,080 m`; `median_base_cyclist = −0,890 m`, `base − ground_z = +0,555 m` so với `+0,108 m`; `rate_e2 = 70,3%`); `audit_log.csv` dòng 31–34 (soi camera `cam06`, `cam07`, `cam05` thấy đáy cả 3 `Car` và 1 `Cyclist` đều lơ lửng ngang trục bánh xe, nóc hộp vượt hẳn lên trên mui xe/đầu người). Sau khi hạ `dz = −0,45 m`, `Car base − ground_z` về `+0,068 m`, `Cyclist` về `+0,105 m`, tổng cờ `E2` giảm từ `70,3%` xuống `38,0%`, và 2/2 box Vòng 3 (`audit_log.csv` dòng 42–43) chạm đúng mặt đường.
- **Ví dụ:** `s05f41:p1` (`Car`, `cam06`, `d = 4,5 m`), `s05f41:p7` (`Car`, `cam07`, `d = 6,3 m`, Tesla trắng), `s01f43:p19` (`Car`, `cam05`, `d = 6,4 m`), `s01f43:p23` (`Cyclist`, `cam07`, `d = 9,5 m`).
- **Tác động:** Ảnh hưởng 100% (`192/192` box) trong `lo6`; nếu Release bản gốc, gần như toàn bộ box đều sai cao độ `> 0,3 m` (`E2`) và làm hỏng ước lượng khoảng cách/mặt đường của hệ thống nhận thức 3D.
- **Đề nghị:** Kiểm tra chiều cao lắp đặt cảm biến LiDAR (extrinsic `z`) và tham số mặt phẳng nền khi chạy inference / chuyển đổi hệ tọa độ cho `lo6`.
- **Đã làm:** Nhóm đã chạy `scripts/fix_lot.py` với `--dz -0.45` cho toàn bộ 192 box thành `ket-qua/lo6_fixed.json` và xác minh lại 2 box khác (`s04f47:p3`, `s01f43:p10`); không còn cảnh báo `L-Z` sau sửa.
