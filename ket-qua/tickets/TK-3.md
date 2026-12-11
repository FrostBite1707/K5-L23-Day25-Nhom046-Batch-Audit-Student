# TK-3 · Thu nhỏ kích thước ~0,85x L-SIZE trên toàn bộ lớp Car ở lô lo4

- **Mã:** TK-3
- **Batch:** lo4
- **Mức:** nang
- **Trạng thái:** mở
- **Kiểu:** L-SIZE
- **Hiện tượng:** Toàn bộ 135 box lớp `Car` trong `lo4` bị thu nhỏ kích thước đồng đều khoảng `0,85×` trên cả 3 chiều `(l, w, h)` (`3,54 × 1,49 × 1,27 m` so với mức chuẩn PointPillars `4,05 × 1,73 × 1,50 m`), khiến `0/135` box (`0,0%`) nằm trong Bảng 4.3, trong khi đáy hộp vẫn nằm gần mặt đường.
- **Bằng chứng:** `batch_report.json` (`batch_rule_size` cảnh báo `lo4:L-SIZE`: `median_lwh_car = [3,54, 1,486, 1,274]`, `in_table_4_3_car = 0,000`, `rate_e3 = 28,8%`, còn `Cyclist` đạt `96,7%` trong Bảng 4.3); đo đỉnh cụm điểm LiDAR `roof_p98 − box_top = +0,104 m` (so với `−0,085 m` ở `lo3` và `−0,112 m` ở `lo5`) trong khi `base − ground_z = +0,091 m` cho thấy hộp bị co kích thước và giữ nguyên đáy; `audit_log.csv` dòng 20–23 (soi camera `cam08`, `cam05`, `cam09` xác nhận 3/3 `Car` đều bị cắt thân và thiếu chiều cao, còn `Cyclist` bình thường). Sau khi nhân `1,1765×` kèm `--keep-base`, `Car` đạt `4,16 × 1,75 × 1,50 m`, `in_table_4_3` tăng lên `64,4%`, `rate_e3` giảm từ `28,8%` xuống `1,2%`, và 2/2 box Vòng 3 (`audit_log.csv` dòng 40–41) ôm sát xe thật.
- **Ví dụ:** `s04f07:p6` (`Car`, `cam08`, `d = 5,0 m`, MPV nâu), `s04f27:p7` (`Car`, `cam05`, `d = 6,5 m`, sedan đen), `s03f52:p31` (`Car`, `cam09`, `d = 6,7 m`, Audi trắng).
- **Tác động:** Ảnh hưởng toàn bộ 135 box `Car` (`79,4%` tổng số box của `lo4`); nếu Release bản gốc, mọi box `Car` đều lệch cạnh `> 0,2 m` (`E3`) và mất biên xe trên dữ liệu huấn luyện.
- **Đề nghị:** Đội model/pipeline kiểm tra cấu hình kích thước anchor hoặc hệ số scale đầu ra lớp `Car` trong khâu hậu xử lý trước khi xuất JSON.
- **Đã làm:** Nhóm đã chạy `scripts/fix_lot.py` với `--class Car --scale-l 1.1765 --scale-w 1.1765 --scale-h 1.1765 --keep-base` cho 135 box thành `ket-qua/lo4_fixed.json` và xác minh lại 2 box khác (`s03f52:p42`, `s02f06:p31`); chỉ còn lỗi lẻ (ví dụ box ma cột đèn `s03f52:p6`).
