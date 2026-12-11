# Báo cáo cá nhân · Day 25 · Nguyễn Hoàng Diệu (`P4`)

- **Họ và tên:** Nguyễn Hoàng Diệu
- **MSSV:** `2A202603174` (mã số đối chiếu `labkit`: `202603174`)
- **Mã vai:** `P4` · Nhóm `Nhom046` (`K5-L23`)
- **Phần việc chính:** Phụ trách QC 60 box có seed (`qc_sample.py`, `ket-qua/qc.csv`), tổng hợp `ket-qua/decision.md` và `ket-qua/diagnosis.json`; Vòng 1 đọc báo cáo `lo5`; Vòng 2 mở box & sửa `lo4`; Vòng 3 xác minh `lo3`.

## Phiếu cá nhân (T1–T4)

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu (`s01f55`) | Dùng trực tiếp snapshot Day 24 (`r1_L5_T.csv`) trên lát `L5` của mình cho công sửa `8,10` (tiết kiệm `46,0%` so với vẽ mới `15,0`). | `Car` gần `< 20 m` giữ nguyên 9/9 (`p1`–`p9`), nhưng phải xóa `17` box ma và sửa `E1` trên `p10`, `p22`. | Không dùng `s01f29` (vì trùng `lo1`) mà chọn `s01f55` để giữ sạch ngân sách 40 lượt soi. |
| Lô của tôi ở vòng 1 (`lo5`) | `lo5` không bị script cảnh báo (`L-NONE`), nhưng cần lưu ý nhóm `Pedestrian` (`n = 10`) có `b−gz = +0,494 m`. | `Car` (`4,12 × 1,74 × 1,50 m`, `b−gz = +0,143 m`) và `Cyclist` (`b−gz = +0,026 m`) đều chuẩn; chỉ `Pedestrian` nhô cao. | Bàn giao `lo5` cho `P5` mở camera kiểm kỹ 3 box `Pedestrian` ở Vòng 2 trước khi kết luận. |
| Lô của tôi ở vòng 2 (`lo4`) | `lo4` mắc `L-SIZE` (~`0,85×`) riêng trên `Car` (`135` box), đáy hộp vẫn giữ sát mặt đường. | Soi 3 `Car` (`s04f07:p6`, `s04f27:p7`, `s03f52:p31`) đều quá nhỏ so với thân xe; đo `b−gz = +0,091 m` (bình thường) nhưng `roof_p98 − box_top = +0,104 m`; `Cyclist s04f27:p14` bình thường. | Chạy `fix_lot.py --class Car --scale-l 1.1765 --scale-w 1.1765 --scale-h 1.1765 --keep-base` tạo `lo4_fixed.json`. |
| Lô của tôi ở vòng 3 (`lo3`) | Phép xoay `dyaw = +3,1416 rad` cho `Cyclist` ở `lo3` hoàn toàn chính xác. | Soi 2 `Cyclist` mới (`s05f24:p30` xe máy nâu hướng phải và `s04f59:p14` xe đạp hướng trái) đều khớp mũi tên hướng đầu (`2/2 OK`). | Tiến hành rút mẫu QC 60 box với `seed = "Nhom046"` trên bộ tệp cuối. |
| Một cảnh báo của script mà tôi cho là nhầm | Ở `lo4`, `s03f52:p6` (`Cyclist`) không bị `rule_points` cảnh báo vì có nhiều điểm LiDAR nhưng thực chất là box ma trên cột đèn đường. | Mở ảnh `cam07` (`d = 12,6 m`) thấy khung bao quanh cột biển báo kim loại, không có người đi xe đạp. | Ghi lỗi lẻ `E6` vào `audit_log.csv` và gộp vào phiếu lỗi model `TK-5`. |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | Khi sửa `lo4`, nếu chỉ nhân `scale = 1,1765` không có `--keep-base` thì đáy xe sẽ bị tụt âm `−0,11 m` xuống dưới mặt đường. | Đối chiếu `base − ground_z` (`+0,091 m`) và `roof_p98 − box_top` (`+0,104 m`) chứng tỏ lỗi gốc đã co giãn quanh đáy hộp. | Thêm cờ `--keep-base` để khôi phục đúng cả 3 cạnh lẫn cao độ nóc và đáy xe. |

**Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu:** Trong bước sửa `lo4`, việc kiểm tra đồng thời `base − ground_z` và đỉnh cụm điểm LiDAR giúp tôi quyết định thêm cờ `--keep-base` thay vì scale quanh tâm `z`, đưa cả đáy (`+0,091 m`) lẫn nóc (`−0,122 m`) về khớp chuẩn liên lô tới sai số `~1 cm`.

## Exit ticket

1. **Lỗi cả lô của lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận của bạn.**
   Lỗi một box chỉ xảy ra rải rác trên từng hộp riêng biệt (như một box ma trên bụi cây hoặc một xe bị che khuất đo thiếu cạnh), trong khi lỗi cả lô ảnh hưởng đồng loạt đến cả một lớp hoặc toàn bộ lô theo cùng một quy luật hình học. Ví dụ: mã **`L-SIZE`** trên lớp `Car` của **`lo4`**, đo bằng `batch_rule_size`: trung vị `(l, w, h)` của `135 Car` là **`[3,54, 1,486, 1,274] m`**, tỉ lệ nằm trong Bảng 4.3 là **`0,0%` (`0/135`)** và tỉ lệ cờ `E3` là **`28,8%`** (trong khi `Cyclist` cùng lô đạt `96,7%` trong Bảng 4.3).

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**
   Ta giữ phép sửa khi chạy lại script đo cả lô xác nhận lô hết cờ (`batch_report_sau_sua.json = L-NONE`), chỉ số mục tiêu tiến sát phân bố chuẩn và **≥ 2 box độc lập** mở xem ở Vòng 3 khớp vật thể thật trên ảnh camera; ngược lại nếu chỉ số xấu hơn hoặc lệch thêm thì hoàn tác ngay. Ví dụ ở `lo4` sau `scale = 1,1765 --keep-base`: trung vị `Car` tăng từ **`3,54 × 1,49 × 1,27 m` → `4,16 × 1,75 × 1,50 m`**, tỉ lệ trong Bảng 4.3 tăng từ **`0,0%` → `64,4%`**, `rate_e3` giảm từ **`28,8%` → `1,2%`**; kiểm chứng trên 2 box mới ở Vòng 3 (`s03f52:p42`, `s02f06:p31`) đều ôm sát xe từ bánh tới nóc (`2/2 OK`).

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   Nhóm chọn quyết định **`Hold`** (và giữ nguyên `Hold` đến khi nộp bài), chấm hết toàn bộ 7 box đó (bù 1 box từ lô khác để đủ tối thiểu 60 box QC), và ghi rõ lý do vào trường **`qc_shortfall`** của lô đó trong tệp **`ket-qua/diagnosis.json`**.
