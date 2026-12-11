# Báo cáo cá nhân · Day 25 · Nguyễn Minh Hiếu (`P5`)

- **Họ và tên:** Nguyễn Minh Hiếu
- **MSSV:** `2A202603089` (mã số đối chiếu `labkit`: `202603089`)
- **Mã vai:** `P5` · Nhóm `Nhom046` (`K5-L23`)
- **Phần việc chính:** Thành viên thứ 5 — điều phối tiến độ, nhắc giờ, quản lý đổi vòng 5 người, rà soát cấu trúc tên tệp & kiểm soát mốc Git (`plan`, `lock-d25`, `submit-d25`), thiết kế 5 slide `ket-qua/present.pdf`; Vòng 1 đọc báo cáo `lo6`; Vòng 2 mở box `lo5`; Vòng 3 xác minh `lo4`; tham gia chấm QC `lo3` và `lo4`.

## Phiếu cá nhân (T1–T4)

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu (`s01f55`) | Pre-label giảm gần một nửa công sức (`46,0%`), nhưng vẫn cần kiểm thủ công các box `score` trung bình–thấp. | Sửa pre-label tốn `8,10` công so với `15,0` vẽ mới; nhiều box ma `E6` tập trung ở dải phân cách. | Nhắc cả nhóm ghi rõ không mở box thuộc 6 lô trong T1 để bảo toàn đủ 40 lượt soi. |
| Lô của tôi ở vòng 1 (`lo6`) | `lo6` mắc lỗi cả lô `L-Z` rõ rệt trên cả `Car` và `Cyclist`. | `batch_rule_base` báo `Car base = −1,23 m` (`b−gz = +0,518 m`), `Cyclist base = −0,89 m` (`b−gz = +0,555 m`), `rate_e2 = 70,3%`. | Bàn giao `lo6` cho `P1` ở Vòng 2 soi camera xác nhận độ nâng `+0,45 m` trên cả 3 lớp. |
| Lô của tôi ở vòng 2 (`lo5`) | `lo5` là **lô sạch (`L-NONE`)**; không sửa cả lô. | Soi 3 box `Car`/`Cyclist` (`s01f18:p26`, `s04f13:p12`, `s04f58:p10`) đều `OK`; dùng thêm 3 lượt dự phòng soi `Pedestrian` (`s01f40:p29`, `s01f18:p21`, `s02f33:p18`) xác nhận 3/3 là box ma trên thân cây/bụi rậm (`E6`). | Cập nhật mục 5 của `audit_plan.md` giải trình 3 lượt dùng thêm và chuyển bằng chứng cây sang `TK-5`. |
| Lô của tôi ở vòng 3 (`lo4`) | Phép sửa `lo4_fixed.json` (`scale = 1,1765 --keep-base`) đạt chuẩn, sẵn sàng QC. | Soi 2 box mới `s03f52:p42` (`cam01`, xe trắng) và `s02f06:p31` (`cam09`, sedan đỏ) đều ôm khít chiều rộng, chiều dài và chiều cao (`2/2 OK`). | Chạy `labkit --checkpoint audit` và tổng hợp số liệu sang 5 slide `present.pdf`. |
| Một cảnh báo của script mà tôi cho là nhầm | Ở `lo5`, nếu không lọc mẫu nhỏ `n ≥ 12`, `Pedestrian` (`n = 10`, `b−gz = +0,494 m`) sẽ gây báo giả `L-Z`. | Cả 3 box `Pedestrian` soi camera đều có đáy cao hơn mặt đường do thân cây mọc trên dải phân cách cao, trong đó `s01f40:p29` có tới `353` điểm LiDAR. | Đưa ví dụ này lên Slide 3 và Slide 5 làm minh chứng kinh điển về bẫy mẫu nhỏ & điểm LiDAR dày. |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | Khi mới xem số `lo5 Pedestrian`, tôi từng nghĩ cần hạ `dz` cho riêng lớp `Pedestrian` ở `lo5`; sau khi xem ảnh camera mới thấy đó là box ma cây nên tuyệt đối không hạ `dz`. | Hạ `dz` cho các box ma trên cây sẽ không biến cây thành người mà còn làm sai lệch dữ liệu gốc của lô sạch. | Giữ nguyên `lo5` (`final_file = ""`), tránh bị trừ điểm báo nhầm lô sạch. |

**Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu:** Quyết định dùng thêm 3 lượt dự phòng để soi kỹ nhóm `Pedestrian` của `lo5` giúp nhóm tránh được bẫy báo nhầm `L-Z` trên lô sạch — đồng thời giúp tôi nhận ra cần luôn kiểm soát rò rỉ dữ liệu (`tracked_leaks`) và chỉ dùng bảng, biểu đồ, sơ đồ trong `present.pdf`.

## Exit ticket

1. **Lỗi cả lô của lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh kết luận của bạn.**
   Lỗi một box là lỗi đơn lẻ xuất hiện rời rạc ở từng đối tượng (ví dụ một box ma trên cây ở `lo5 s01f40:p29`), còn lỗi cả lô là sai lệch mang tính hệ thống lặp đều trên cả một class hoặc toàn bộ lô, thể hiện rõ qua phân bố thống kê toàn lô so với mặt đất/Bảng 4.3/các lô khác. Ví dụ: mã **`L-Z`** ở **`lo6`**, được xác minh qua `batch_rule_base`: trung vị độ cao đáy so với mặt đất `median(base − ground_z)` đạt **`+0,518 m`** trên `Car` (`n = 117`) và **`+0,555 m`** trên `Cyclist` (`n = 56`), tỉ lệ cờ `E2 = 70,3%` (gấp đôi mức nền ~`30–38%` của các lô sạch).

2. **Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**
   Chỉ giữ phép sửa khi chạy lại `src/batch_checks.py data --fixed ket-qua` cho thấy toàn bộ cảnh báo lô về `L-NONE`, chỉ số lỗi giảm rõ rệt mà không kéo hỏng chỉ số khác, đồng thời người kiểm Vòng 3 xác minh trực tiếp trên **≥ 2 box khác** (chưa mở ở Vòng 2) đạt `OK`; nếu chỉ số xấu đi hoặc box mới bị sai thêm thì phải hoàn tác. Ví dụ ở `lo4` sau `scale = 1,1765 --keep-base`: tỉ lệ `Car` trong Bảng 4.3 tăng từ **`0,0%` → `64,4%`**, `rate_e3` giảm từ **`28,8%` → `1,2%`**; tôi đã xác minh trực tiếp trên 2 box khác (`s03f52:p42`, `s02f06:p31`) trên camera `cam01`/`cam09` đều đạt `OK`.

3. **Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**
   Nhóm chọn quyết định **`Hold`** (và giữ nguyên `Hold` cho đến mốc `submit-d25`), xem hết cả 7 box đủ điều kiện (bù thêm 1 box từ lô khác để đủ 60 box QC), đồng thời ghi rõ nguyên nhân thiếu mẫu vào trường **`qc_shortfall`** của lô đó trong **`ket-qua/diagnosis.json`**.
