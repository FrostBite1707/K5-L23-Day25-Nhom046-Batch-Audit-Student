# Báo cáo lỗi model · Nhóm Nhom046

## 1. Tóm tắt

Trong 6 lô pre-label (`lo1`–`lo6`, tổng `1.092` box gốc, `1.060` box trong bán kính `≤ 50 m`), nhóm phát hiện **4 lô mắc lỗi cả lô** gồm: **`lo1`** dịch mặt bằng `L-XY` (`~(+0,40, −0,35) m` trên cả 3 lớp, 220 box), **`lo3`** ngược hướng `180°` `L-YAW` trên lớp `Cyclist` (38 box), **`lo4`** thu nhỏ kích thước `L-SIZE` khoảng `0,85×` trên lớp `Car` (135 box, giữ nguyên đáy hộp), và **`lo6`** nâng độ cao `L-Z` thêm `+0,45 m` trên mọi lớp (192 box). Hai lô **`lo2`** (nguồn nhãn chuẩn/model khác, `score = null`, có đủ 5 lớp) và **`lo5`** (PointPillars sạch) **không mắc lỗi cả lô (`L-NONE`)**. Sau khi áp dụng 4 phép sửa toàn lô bằng `scripts/fix_lot.py`, `batch_report_sau_sua.json` sạch `0/6` cảnh báo lô và tổng số cờ box giảm từ `516` xuống `395` (−23,4%); phần lỗi còn lại là lỗi lẻ cố hữu của model PointPillars (box ma trên thân cây/cột đèn và thiếu lớp `Truck`/`Bus`), đã được lập phiếu gửi đội model (`TK-1`–`TK-5`).

## 2. Lỗi theo class × khoảng cách × batch

Số liệu dưới đây tổng hợp số box bị cảnh báo bởi các quy tắc tự động (`E2`, `E3`, `E6` trong `ket-qua/flags.csv`, trước sửa) chia theo khoảng cách ngang đến cảm biến LiDAR, kèm tổng số cờ còn lại sau sửa (`local/flags_sau_sua.csv`) và kết quả soi trực tiếp (`audit_log.csv`):

| Batch | Class | `< 15 m` (cờ/tổng) | `15–30 m` (cờ/tổng) | `30–50 m` (cờ/tổng) | Sau sửa (tổng cờ) | Nguồn số |
|---|---|---:|---:|---:|---:|---|
| lo1 | Car | 10/29 (34%) | 22/55 (40%) | 24/57 (42%) | 55 | `flags.csv` + `batch_report.json` (`L-XY`) |
| lo1 | Cyclist | 7/9 (78%) | 23/35 (66%) | 8/25 (32%) | 38 | `flags.csv` + `batch_report.json` (`L-XY`) |
| lo1 | Pedestrian | 0/1 (0%) | 2/3 (67%) | 4/5 (80%) | 5 | `flags.csv` + `batch_report.json` (`L-XY`) |
| lo2 | Car | 1/17 (6%) | 3/17 (18%) | 4/27 (15%) | 8 | `flags.csv` (lô sạch `L-NONE`) |
| lo2 | Cyclist | 0/3 (0%) | 5/16 (31%) | 4/11 (36%) | 9 | `flags.csv` (lô sạch `L-NONE`) |
| lo2 | Pedestrian | 1/3 (33%) | 0/5 (0%) | 1/5 (20%) | 2 | `flags.csv` (lô sạch `L-NONE`) |
| lo2 | Truck | 0/3 (0%) | 1/3 (33%) | 0/2 (0%) | 1 | `flags.csv` (lô sạch `L-NONE`) |
| lo2 | Bus | 0/0 (—) | 0/0 (—) | 1/2 (50%) | 1 | `flags.csv` (lô sạch `L-NONE`) |
| lo3 | Car | 4/31 (13%) | 6/43 (14%) | 23/64 (36%) | 33 | `flags.csv` (`Car` đúng hướng) |
| lo3 | Cyclist | 4/9 (44%) | 5/15 (33%) | 6/14 (43%) | 15 | `flags.csv` + `batch_rule_yaw` (`L-YAW`: `10/12` ngược làn) |
| lo3 | Pedestrian | 0/0 (—) | 1/3 (33%) | 2/4 (50%) | 3 | `flags.csv` |
| lo4 | Car | 17/28 (61%) | 24/51 (47%) | 24/56 (43%) | 39 | `flags.csv` + `batch_rule_size` (`L-SIZE`: `0%` trong Bảng 4.3 → `64,4%`) |
| lo4 | Cyclist | 3/4 (75%) | 10/16 (62%) | 1/10 (10%) | 14 | `flags.csv` (`Cyclist` bình thường) |
| lo4 | Pedestrian | 0/0 (—) | 0/2 (0%) | 2/3 (67%) | 2 | `flags.csv` |
| lo5 | Car | 8/29 (28%) | 17/36 (47%) | 16/58 (28%) | 41 | `flags.csv` (lô sạch `L-NONE`) |
| lo5 | Cyclist | 3/4 (75%) | 9/24 (38%) | 6/21 (29%) | 18 | `flags.csv` (lô sạch `L-NONE`) |
| lo5 | Pedestrian | 2/2 (100%) | 3/6 (50%) | 2/2 (100%) | 7 | `flags.csv` + `audit_log.csv` (3/3 soi camera là box ma cây `E6`) |
| lo6 | Car | 29/32 (91%) | 32/51 (63%) | 32/45 (71%) | 39 | `flags.csv` + `batch_rule_base` (`L-Z`: cờ giảm `93 → 39`) |
| lo6 | Cyclist | 9/9 (100%) | 25/31 (81%) | 6/19 (32%) | 34 | `flags.csv` + `batch_rule_base` (`L-Z`: `b−gz` từ `+0,555 → +0,105 m`) |
| lo6 | Pedestrian | 0/0 (—) | 2/3 (67%) | 2/2 (100%) | 4 | `flags.csv` + `batch_rule_base` (`L-Z`) |

**Nhận xét chính theo khoảng cách & class:**
- Trước khi sửa, hai lỗi hình học rõ nhất bùng nổ ngay ở vùng gần `< 15 m` (nơi lẽ ra model phải chính xác nhất): `lo6 Car` dính cờ `91%` (`29/32`) và `lo6 Cyclist` dính `100%` (`9/9`) do nâng `Z`; `lo4 Car` dính `61%` (`17/28`) do co kích thước `0,85×`.
- Sau khi sửa các lỗi cả lô, sự chênh lệch theo khoảng cách quay về quy luật tự nhiên của LiDAR thưa dần theo cự ly: `Car` có tỉ lệ cờ thấp nhất ở `< 15 m`, tăng mạnh ở `30–50 m` (ví dụ `lo3 Car`: `13%` ở `< 15 m` lên `36%` ở `30–50 m`).
- Riêng lớp `Cyclist` và `Pedestrian` trên cả 5 lô PointPillars (`lo1, lo3, lo4, lo5, lo6`) có tỉ lệ cờ cao bất thường ngay ở `< 15 m` (`44%–100%`) do model sinh nhiều **box ma (`E6`) bám vào thân cây, cột đèn, hàng rào dọc dải phân cách cao** — hoàn toàn trái ngược với `lo2` (`Car < 15 m` chỉ `6%`, `Cyclist < 15 m` là `0%`).

## 3. Nguyên nhân gốc

| Batch | Nguyên nhân (`nhãn` / `model` / `cảm biến` / `quy trình`) | Bằng chứng |
|---|---|---|
| lo1 | `quy trình` | Toàn bộ 3 lớp (`Car`, `Cyclist`, `Pedestrian`, 220 box) đều lệch cùng một vector mặt bằng `(+0,40, −0,35) m` trong hệ tọa độ thế giới (`best_fix_xy_car = [-0,30, +0,30]`, `best_fix_xy_cyclist = [-0,40, +0,40]`); hình dáng và hướng box hoàn toàn bình thường — đặc trưng của sai lệch chuyển đổi tọa độ/offset xuất lô trong quy trình tiền gán nhãn. |
| lo2 | `nhãn` *(lô sạch `L-NONE`, không lỗi cả lô)* | Không chỉ số nào vượt ngưỡng (`L-NONE`); `score = null`, có đủ 5 lớp gồm `Truck (11)` và `Bus (4)`, kích thước `Car` trung vị `4,39 × 1,83 × 1,56 m` khớp nhãn chuẩn VF, 4/4 box soi camera đạt `OK`. |
| lo3 | `quy trình` | Chỉ riêng lớp `Cyclist` (38 box) bị đảo ngược đúng `180°` (`opp_lane_flow = 10/12 = 83,3%`; 3/3 `Cyclist` thật soi camera đều quay ngược mũi tên), trong khi `Car` (138 box) cùng lô hoàn toàn đúng hướng — dấu hiệu lỗi đảo dấu/bù góc `π` riêng cho nhánh hậu xử lý lớp `Cyclist`. |
| lo4 | `quy trình` | Chỉ riêng lớp `Car` (135 box) bị nhân hệ số kích thước `~0,85×` đồng đều cả 3 chiều (`3,54 × 1,49 × 1,27 m`, `0%` nằm trong Bảng 4.3) nhưng vẫn giữ đáy sát mặt đường (`base − ground_z = +0,091 m`), còn `Cyclist` hoàn toàn bình thường (`96,7%` trong Bảng 4.3) — lỗi hệ số co giãn trong pipeline hậu xử lý lớp `Car`. |
| lo5 | `model` *(lô sạch `L-NONE`, chỉ còn lỗi lẻ model)* | Không có lỗi cả lô (`Car` `4,12 × 1,74 × 1,50 m`, `b−gz = +0,143 m`; `Cyclist` `b−gz = +0,026 m`). Các lỗi còn lại là lỗi lẻ cố hữu của PointPillars: box ma trên thân cây/bụi rậm (`Pedestrian` `s01f40:p29`, `s01f18:p21`, `s02f33:p18`) và thiếu lớp `Truck`/`Bus`. |
| lo6 | `cảm biến` | Toàn bộ 3 lớp (`Car`, `Cyclist`, `Pedestrian`, 192 box) đồng loạt bay cao hơn mặt đường `+0,45 m` (`Car b−gz = +0,518 m`, `Cyclist b−gz = +0,555 m`, `rate_e2 = 70,3%`); dịch `dz = −0,45 m` đưa tất cả lớp về đúng mặt đường — đặc trưng của sai lệch chiều cao gắn cảm biến LiDAR / mặt phẳng nền. |

## 4. So với Day 24

Đối chiếu trực tiếp với kết quả thực hành Day 24 của Nhóm Nhom046 (`D:\VinAI\Day24\ket-qua\audit_log_r1.csv`, `guideline_v0.md` và đo mốc T1 trên frame `s01f55` thuộc lát `L5`):

1. **Điểm yếu Day 24 #1 — Nhầm lớp và bỏ sót phương tiện cỡ lớn (`E4`, `E5`):** Ở Day 24 (`audit_log_r1.csv`, dòng 2, frame `s01f13`, `box_id = 18476`), tác giả đã gán nhầm lớp `Car` cho xe buýt `Bus` (`12,98 × 3,90 × 3,76 m`) và trên `s01f55` (T1) phải vẽ thêm `Truck` (`id = 9482`) đồng thời sửa 2 `Pedestrian` thành `Cyclist` (`p26, p31`). Ở Day 25, điểm yếu này của model lặp lại y nguyên ở quy mô 5 lô PointPillars (`lo1, lo3, lo4, lo5, lo6` đều có **`0` box `Truck` và `0` box `Bus`**, trong khi `lo2` có `11 Truck` và `4 Bus`), cho thấy việc phụ thuộc pre-label PointPillars dễ khiến người gán bỏ sót xe tải/xe buýt nếu không đối chiếu camera.
2. **Điểm yếu Day 24 #2 — Ngược hướng `yaw` (`E1`) ở khoảng trung–xa và nhiễu box ma trên cây/dải phân cách (`E6`):** Ở Day 24 (`s01f55`), người gán phải sửa ngược hướng `178,9°` (`p10`, `d = 21,5 m`) và `170,6°` (`p22`, `d = 19,8 m`), đồng thời xóa tới `17/31` box ma `E6` nằm dọc hàng cây/lề cao. Ở Day 25, lỗi lẻ này xuất hiện trên toàn bộ 5 lô PointPillars (đặc biệt `Pedestrian` ở `lo5` và `Cyclist` trên cột đèn ở `lo3`/`lo4`), và còn bị khuếch đại thành lỗi cả lô ở `lo3` (`L-YAW` trên toàn bộ `Cyclist`).
3. **Khác biệt giữa lỗi người gán (Day 24) và lỗi cả lô (Day 25):** Lỗi người gán ở Day 24 mang tính rời rạc trên từng hộp đơn lẻ (quên kiểm `occluded`, lỡ gán nhầm một xe buýt, cắt thiếu đuôi xe bị che), còn lỗi cả lô ở Day 25 là sai lệch đồng loạt có cấu trúc (`L-XY`, `L-YAW`, `L-SIZE`, `L-Z`) làm hỏng hàng trăm box cùng lúc nhưng sửa được triệt để chỉ bằng một phép biến đổi toán học có kiểm chứng.

## 5. Chưa xem

- **Các box ngoài bán kính `50 m`:** `lo2` có `31` box ở cự ly `> 50 m` (`145` box gốc so với `114` box `≤ 50 m`) và `lo1` có `1` box `> 50 m` không thuộc phạm vi đánh giá Day 25 nên nhóm chưa mở kiểm tra.
- **Lớp `Bus` (`n = 2` trong `≤ 50 m` ở `lo2`) và `Truck` (`n = 8` ở `lo2`):** mẫu quá nhỏ để kiểm định thống kê ở mức lô; các lô PointPillars (`lo1, lo3, lo4, lo5, lo6`) không sinh box nào cho hai lớp này nên nhóm chưa rà soát toàn bộ vật bị bỏ sót (`E5`) trên cả 36 frame.
- **Nhóm `Car` xa `35–50 m` bị che khuất nặng (`occluded`):** nhóm ưu tiên ngân sách 36/40 lượt soi cho các box `< 25 m` rõ trên camera để xác nhận chính xác lỗi cả lô và tham số sửa; cự ly `35–50 m` mới chỉ kiểm tra qua lấy mẫu ngẫu nhiên trong T6 QC (`60` box).
