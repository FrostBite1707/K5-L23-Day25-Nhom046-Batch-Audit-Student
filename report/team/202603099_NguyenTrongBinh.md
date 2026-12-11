# Báo cáo cá nhân · Day 25 · Nguyễn Trọng Bình (`P2`)

- **Họ và tên:** Nguyễn Trọng Bình
- **MSSV:** `2A202603099` (mã số đối chiếu `labkit`: `202603099`)
- **Mã vai:** `P2` · Nhóm `Nhom046` (`K5-L23`)
- **Phần việc chính:** Phụ trách script `src/batch_checks.py` (`batch_rule_base`, `batch_rule_size`, `batch_rule_xy`, `batch_rule_yaw`), vận hành `scripts/fix_lot.py` và viết `ket-qua/script_note.md`; Vòng 1 đọc báo cáo `lo3`; Vòng 2 mở box & sửa `lo1, lo2`; Vòng 3 xác minh `lo6`; tham gia chấm QC `lo6`.

## Phiếu cá nhân (T1–T4)

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu (`s01f55`) | `checks.py` Day 24 bắt được `E2` (9 box) và `E3` (`p26`), nhưng bỏ sót `E1` ngược hướng (`p10`, `p22`) và `E6` trên xe ego (`p17`). | Công sửa `8,10` thấp hơn vẽ mới `15,0` (`−46,0%`), chủ yếu nhờ giữ nguyên được 10 box `Car` gần. | Bổ sung quy tắc mức cả lô cho đủ 4 trục `Z`, `SIZE`, `XY`, `YAW` thay vì chỉ lọc từng box. |
| Lô của tôi ở vòng 1 (`lo3`) | `lo3` mắc lỗi cả lô `L-YAW` riêng trên lớp `Cyclist` (`38` box). | `batch_rule_yaw` ghi nhận `cyclist_opp_car8m = 7/17 (41,2%)` và `cyclist_opp_lane_flow = 10/12 (83,3%)`, vượt hẳn các lô khác (`≤ 52%`). | Giao `P3` mở ảnh camera kiểm tra cả `Car` và `Cyclist` thật ở Vòng 2 trước khi xoay `π`. |
| Lô của tôi ở vòng 2 (`lo1`, `lo2`) | `lo1` mắc `L-XY` trên toàn bộ 220 box (`dx = −0,40, dy = +0,35`); `lo2` hoàn toàn sạch (`L-NONE`). | Ở `lo1`, tối ưu mật độ điểm LiDAR cho `Car (−0,35, +0,30)` và `Cyclist (−0,42, +0,40)`; soi `s01f59:p15`, `s04f15:p1`, `s03f49:p7` đều trượt lệch cùng vector. Ở `lo2`, 4/4 box khớp khít. | Chạy `fix_lot.py` tạo `lo1_fixed.json` và chuyển `P3` xác minh Vòng 3; giữ nguyên `lo2`. |
| Lô của tôi ở vòng 3 (`lo6`) | Phép sửa `dz = −0,45 m` trên `lo6` đạt chuẩn, giữ lại `lo6_fixed.json`. | Soi 2 box mới `s04f47:p3` (`cam05`, `d = 9,6 m`) và `s01f43:p10` (`cam01`, `d = 8,1 m`) đều thấy đáy hộp chạm mặt đường, nóc sát mui xe (`2/2 OK`). | Đưa `lo6_fixed.json` vào nhóm tệp cuối để rút mẫu QC T6. |
| Một cảnh báo của script mà tôi cho là nhầm | Starter `batch_rule_base` gắn cờ `L-Z` cho `lo1, lo3, lo4` do dùng ngưỡng cố định `REF_BASE` cho cả class nhiều box ma. | Sau khi chuyển sang `median(base − ground_z)` và `n ≥ 12`, cả `lo1, lo3, lo4` và `lo5` đều hết báo giả, chỉ còn đúng `lo6:L-Z`. | Ghi rõ phân tích báo giả và điểm mù vào `ket-qua/script_note.md`. |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | Với `lo1`, ban đầu tối ưu theo `Car` cho `(-0,30, +0,30)`, nhưng khi kiểm thêm `Cyclist` (`-0,40, +0,40`) và soi camera, chọn `(-0,40, +0,35)` ôm khít cả hai lớp. | Sau khi chỉnh thành `dx = −0,40, dy = +0,35`, lưới tinh chỉnh `batch_rule_xy` trên cả `Car` lẫn `Cyclist` về đúng `[0,0, 0,0]`. | Xác minh trên 3 box mới ở Vòng 3 và giữ nguyên tham số này. |

**Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu:** Khi mới chạy starter thấy `lo1` bị cảnh báo `L-Z`, tôi suýt tập trung chỉnh độ cao cho `lo1`; nhờ viết thêm `batch_rule_xy` dựa trên cụm điểm LiDAR phía trên mặt đất, tôi phát hiện lỗi thật của `lo1` là `L-XY` (`dx = −0,40, dy = +0,35 m`).

## Exit ticket

1. **Lỗi cả lô của lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận của bạn.**
   Lỗi một box xuất hiện ngẫu nhiên, độc lập từng vật thể nên phải chỉnh tay từng hộp; lỗi cả lô là sai lệch lặp có hệ thống theo cùng tham số trên cả một class hoặc toàn bộ lô, có thể phát hiện bằng thống kê toàn lô và sửa đồng loạt bằng một phép biến đổi. Ví dụ: mã **`L-XY`** ở **`lo1`**, đo bằng phép tìm vector dịch `(dx, dy)` làm cực đại số điểm LiDAR trên mặt đất (`z > ground_z + 0,30 m`) lọt vào hộp trong `batch_rule_xy`: trên `lo1`, `Car` (`n = 97`) có `best_fix = [−0,30, +0,30] m` (`xy_shift = 0,424 m`, tăng `+8,0%` điểm) và `Cyclist` (`n = 56`) có `best_fix = [−0,40, +0,40] m` (`xy_shift = 0,566 m`, tăng `+23,6%` điểm), trong khi mọi lô khác đều tăng `< 4%`.

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**
   Ta chỉ giữ phép sửa khi chạy lại `src/batch_checks.py data --fixed ket-qua` cho thấy cảnh báo lô biến mất (`L-NONE`), các chỉ số phụ (như tỉ lệ cờ box `E2/E3/E6`) cải thiện hoặc giữ ổn định, và người kiểm ở Vòng 3 xác minh trực tiếp trên **≥ 2 box khác** không trùng Vòng 2 đạt `OK`; nếu chỉ số tệ đi thì hoàn tác ngay. Ví dụ ở `lo1` với `--dx -0.40 --dy 0.35`: `xy_shift` của `Car` và `Cyclist` giảm từ **`0,424 m / 0,566 m` → `0,000 m / 0,000 m`**, `rate_e6` giảm từ **`8,2%` → `2,3%`**; xác minh trên 3 box mới (`s01f29:p2`, `s03f21:p7`, `s04f15:p25`) ở Vòng 3 cả 3 đều ôm khít thân xe.

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   Nhóm chọn quyết định **`Hold`** (giữ nguyên đến lúc nộp `submit-d25`), kiểm tra toàn bộ 7 box đó (bù 1 box từ lô khác cho đủ 60 box), và ghi giải trình thiếu mẫu vào trường **`qc_shortfall`** của lô tương ứng trong **`ket-qua/diagnosis.json`**.
