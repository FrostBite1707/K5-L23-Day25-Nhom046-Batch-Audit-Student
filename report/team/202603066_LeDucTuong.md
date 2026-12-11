# Báo cáo cá nhân · Day 25 · Lê Đức Tường (`P3`)

- **Họ và tên:** Lê Đức Tường
- **MSSV:** `2A202603066` (mã số đối chiếu `labkit`: `202603066`)
- **Mã vai:** `P3` · Nhóm `Nhom046` (`K5-L23`)
- **Phần việc chính:** Phụ trách nhật ký `audit_log.csv`, `fix_log.csv`, theo dõi ngân sách 40 lượt soi, viết `model_defect_report.md` và 5 phiếu lỗi `TK-1`–`TK-5`; Vòng 1 đọc báo cáo `lo4`; Vòng 2 mở box & sửa `lo3`; Vòng 3 xác minh `lo1, lo2`; tham gia chấm QC `lo1`.

## Phiếu cá nhân (T1–T4)

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu (`s01f55`) | PointPillars tiết kiệm `46,0%` công trên `s01f55`, nhưng tạo nhiều box ma `E6` (`17/31` bị xóa) và sót `Truck` (`id = 9482`). | So sánh trực tiếp với Day 24 (`audit_log_r1.csv`), nhóm thấy cả lỗi người gán lẫn lỗi model đều hay vướng xe cỡ lớn `Truck`/`Bus`. | Đưa đối chiếu 2 điểm yếu Day 24 vào báo cáo lỗi model T5. |
| Lô của tôi ở vòng 1 (`lo4`) | `lo4` mắc lỗi cả lô `L-SIZE` riêng trên lớp `Car` (`135` box). | `Car` trung vị `3,54 × 1,49 × 1,27 m` (`0,0%` trong Bảng 4.3, tỉ lệ `~0,85×`), trong khi `Cyclist` đạt `96,7%` trong Bảng 4.3. | Chuyển `lo4` sang `P4` ở Vòng 2 kiểm tra camera và đo xem đáy hộp có bị dịch hay giữ nguyên. |
| Lô của tôi ở vòng 2 (`lo3`) | `lo3` mắc `L-YAW` (`180°`) **chỉ trên lớp `Cyclist`** (`38` box), còn `Car` đúng hướng 100%. | Soi `s03f14:p19`, `s04f59:p12` (`Car`) đều đúng đầu xe; soi 3 `Cyclist` thật (`s03f45:p2`, `s05f24:p9`, `s03f45:p34`) trên `cam08` cả 3 đều ngược `180°`. | Chạy `fix_lot.py --class Cyclist --dyaw 3.1416` tạo `lo3_fixed.json` và chuyển `P4` xác minh Vòng 3. |
| Lô của tôi ở vòng 3 (`lo1`, `lo2`) | `lo1_fixed.json` sửa `L-XY` thành công (`3/3 OK`); `lo2` giữ nguyên bản gốc sạch. | Soi 3 box mới trên `lo1` (`s01f29:p2`, `s03f21:p7`, `s04f15:p25`) trên `cam01/cam06/cam09` đều cân giữa thân xe, không còn lệch ngang. | Chốt nhật ký `audit_log.csv` (`36/40` lượt) và `fix_log.csv` (4 dòng sửa). |
| Một cảnh báo của script mà tôi cho là nhầm | Ở `lo3`, cờ mức box `E2` và `E6` không bắt được lỗi ngược hướng `L-YAW`, trong khi một số `Cyclist` bị cờ `E2` thực ra là box ma trên cột đèn (`s03f45:p38`). | Phải dựa vào `batch_rule_yaw` kết hợp mở ảnh camera chọn đúng `Cyclist` có người lái thật mới tránh nhiễu từ box ma. | Ghi rõ ví dụ `s03f45:p38` vào phiếu `TK-5` và `s03f45:p2`, `s05f24:p9` vào `TK-2`. |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | Khi mới xem thống kê `lo3`, tôi nghi cả lô có thể bị đảo hướng, nhưng soi 2 box `Car` (`s03f14:p19`, `s04f59:p12`) cho thấy `Car` hoàn toàn đúng. | Nếu không soi 2 box `Car` để khoanh phạm vi, việc xoay `dyaw = π` cho toàn lô sẽ làm hỏng 138 box `Car`. | Chỉ áp `--class Cyclist` trong `fix_lot.py` (`38` box). |

**Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu:** Nhờ mở thêm 2 box `Car` ở `lo3` trước khi sửa, tôi thu hẹp phạm vi từ toàn lô xuống đúng `--class Cyclist`, giúp giữ nguyên 138 box `Car` đúng hướng và chỉ sửa đúng 38 box bị lỗi.

## Exit ticket

1. **Lỗi cả lô của lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận của bạn.**
   Lỗi một box là sai sót cục bộ trên từng đối tượng riêng lẻ (ví dụ một box bị nhận nhầm lớp `E4` hay một xe bị ngược đầu `E1`), không phản ánh sai lệch chung của cả tập dữ liệu; trái lại, lỗi cả lô là lỗi mang tính hệ thống lặp trên toàn bộ một lớp hoặc cả lô do lỗi pipeline/hiệu chuẩn. Ví dụ: mã **`L-YAW`** trên lớp `Cyclist` của **`lo3`**, được đo bằng `batch_rule_yaw`: tỉ lệ `Cyclist` ngược hướng `> 135°` so với `Car` gần nhất trong `8 m` là **`7/17 (41,2%)`** và tỉ lệ ngược chiều làn đường là **`10/12 (83,3%)`**, kèm xác nhận camera `3/3` xe hai bánh thật (`s03f45:p2`, `s05f24:p9`, `s03f45:p34`) quay ngược `180°`.

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**
   Bằng chứng để giữ phép sửa là chỉ số thống kê toàn lô quay về ngưỡng an toàn (`batch_report_sau_sua.json = L-NONE`), không làm phát sinh lỗi mới trên lớp khác, và kiểm chứng trực tiếp trên **≥ 2 box mới khác với Vòng 2** đều đúng trên ảnh camera; ngược lại nếu chỉ số xấu đi hoặc box mới bị lệch thêm thì hoàn tác. Ví dụ trên `lo3` sau `--class Cyclist --dyaw 3.1416`: `cyclist_opp_car8m` giảm từ **`7/17 (41,2%)` → `3/17 (17,6%)`**, `cyclist_opp_lane_flow` giảm từ **`10/12 (83,3%)` → `2/12 (16,7%)`**; xác minh trên 2 box mới (`s05f24:p30`, `s04f59:p14`) thấy mũi tên đầu box chỉ đúng hướng xe máy/xe đạp (`2/2 OK`).

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   Nhóm chọn quyết định **`Hold`**, kiểm tra hết cả 7 box đủ điều kiện (và bù thêm 1 box từ lô khác cho đủ 60 box QC), đồng thời ghi lý do vào trường **`qc_shortfall`** của lô đó trong **`ket-qua/diagnosis.json`** và giữ `Hold` tới mốc `submit-d25`.
