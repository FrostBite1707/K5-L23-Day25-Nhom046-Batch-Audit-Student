# Pre-label có tiết kiệm công không · Nhóm Nhom046

Frame Day 24 đã đo: `s01f55` (thuộc lát L5 của Day 24, không trùng với 6 lô Day 25 nên không trừ vào ngân sách 40 lượt soi) · bản CSV sau khi sửa: `local/t1_final.csv` (lấy trực tiếp từ snapshot Day 24 `r1_L5_T.csv`) · lệnh: `python scripts/prelabel.py cost local/t1_pre.csv local/t1_final.csv --frame s01f55`

| So sánh | Giữ nguyên | Sửa | Xóa | Thêm | Công sửa (0,3·xóa + 1·thêm + 0,5·sửa) |
|---|---:|---:|---:|---:|---:|
| pre-label → bản bạn sửa | 10 | 4 | 17 | 1 | 8,10 |
| pre-label → Day 24 v1 | 10 | 4 | 17 | 1 | 8,10 |
| bản bạn sửa → Day 24 v1 | 15 | 0 | 0 | 0 | 0,00 |

Vẽ mới toàn bộ tốn 1 × 15 = **15,0** đơn vị công. Sửa pre-label tốn **8,10** đơn vị công (`0,3×17 + 1×1 + 0,5×4`), tiết kiệm được **6,90 đơn vị công (46,0%)** so với vẽ mới từ đầu.

- Một lỗi `checks.py` (Day 24) bắt được: **`E2` (`R_DAY`)** trên 9 box đáy lệch mặt đất > 0,3 m (`p14, p15, p18, p19, p20, p22, p25, p28, p29`, phần lớn là box ma nằm trên tán cây/lề cao) và **`E3` (`R_SIZE`)** trên `p26` (`Pedestrian` có kích thước lệch sang `Cyclist`).
- Một lỗi `checks.py` bỏ sót: **`E1` (ngược hướng 178,9°)** trên `p10` (`Car`, `pp_score = 0,78`, `d = 21,5 m`) và `p22` (`Car`, `dyaw = 170,6°`); **`E6`** box ma trên chính xe ego `p17` (`d = 0,6 m`); và **`E5` (thiếu box)** cho xe tải `Truck` (`id = 9482`, `d = 34,3 m`) vì PointPillars không dự đoán lớp `Truck`.

## 3 box tôi tin

| Frame | box_id | Class | pp_score | Vì sao tin |
|---|---|---|---|---|
| s01f55 | p1 | Car | 0,97 | Khoảng cách gần (`d = 9,2 m`), nhiều điểm LiDAR, khớp hoàn toàn với nhãn Day 24 (`dc = 0,00 m`, `dyaw = 0,0°`, `dlwh = 0,00 m`). |
| s01f55 | p2 | Car | 0,96 | Xe chạy làn kế cận (`d = 9,8 m`), kích thước chuẩn Car, giữ nguyên không cần chỉnh sửa (`dc = 0,00 m`, `dyaw = 0,0°`). |
| s01f55 | p5 | Car | 0,93 | Khoảng cách rất gần (`d = 7,2 m`), cụm điểm rõ nét trên mặt đường, khớp tuyệt đối với bản v1 Day 24. |

## 3 box tôi không tin

| Frame | box_id | Class | pp_score | Vì sao không tin |
|---|---|---|---|---|
| s01f55 | p10 | Car | 0,78 | Dù `pp_score` khá cao (`0,78`, `d = 21,5 m`), box bị **ngược hướng `178,9°` (`E1`)** so với chiều di chuyển thực tế và phải xoay lại. |
| s01f55 | p20 | Cyclist | 0,40 | Box ma (`E6`) ở `d = 31,6 m` với đáy `z − h/2 = −0,31 m` (treo cao trên tán cây/bụi rậm), `R_DAY` cảnh báo và bị xóa khi sửa. |
| s01f55 | p26 | Pedestrian | 0,30 | Điểm tin cậy thấp (`0,30`, `d = 21,7 m`), nhận nhầm lớp (`E4`) từ `Cyclist` sang `Pedestrian`, đồng thời dính cờ `E3` (`R_SIZE`). |

Tôi tin model ở **lớp `Car` trong phạm vi `< 20 m` có `pp_score ≥ 0,85`** (9/9 box `p1`–`p9` trong `s01f55` giữ nguyên 100%), nhưng **không tin** ở các box `pp_score < 0,60`, lớp `Cyclist`/`Pedestrian` dọc dải phân cách (17/31 box bị xóa là box ma), lớp không thuộc bộ huấn luyện (`Truck`/`Bus`) và hướng `yaw` của xe ở khoảng `> 20 m`.
