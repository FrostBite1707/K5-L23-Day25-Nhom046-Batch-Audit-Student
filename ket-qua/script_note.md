# Ghi chú script · Nhóm Nhom046

## 1. Quy tắc đo cả batch bắt được gì, với ngưỡng nào

Nhóm triển khai 4 quy tắc `batch_rule_*` trong [src/batch_checks.py](../src/batch_checks.py) (áp dụng cho box trong bán kính ngang `≤ 50 m`, kết hợp xuất tỉ lệ cờ box `E2/E3/E6` vào `evidence` và `ket-qua/flags.csv`):

| Quy tắc | Mã lỗi | Chỉ số đo | Ngưỡng cảnh báo | Kết quả trên 6 lô gốc (`batch_report.json`) |
|---|---|---|---|---|
| `batch_rule_base` | `L-Z` | Trung vị độ cao đáy so với mặt đất cục bộ `median(base − ground_z)` theo class (`n ≥ 12`, `n_ground ≥ 10`) | `\|median(base − ground_z) − 0,08\| > 0,28 m` | Bắt đúng **`lo6:L-Z`** (`Car: +0,518 m`, `Cyclist: +0,555 m`, `rate_e2 = 0,703`). |
| `batch_rule_size` | `L-SIZE` | Trung vị `(l, w, h)` và tỉ lệ box nằm trong Bảng 4.3 theo class (`n ≥ 12`) | `in_table_4_3 < 0,25` và ít nhất `2/3` chiều trung vị nằm ngoài Bảng 4.3 | Bắt đúng **`lo4:L-SIZE`** trên `Car` (`lwh = [3,54, 1,486, 1,274]`, `in_table_4_3 = 0,000`, `rate_e3 = 0,288`). |
| `batch_rule_xy` | `L-XY` | Vector dịch tối ưu `(dx, dy)` làm cực đại số điểm LiDAR trên mặt đất (`z > ground_z + 0,30 m`) lọt vào box (`d ≤ 35 m`, `n ≥ 10`) và độ lệch tâm điểm `points_in` | `hypot(dx, dy) ≥ 0,25 m` và mức tăng điểm `xy_point_gain ≥ 6%` | Bắt đúng **`lo1:L-XY`** trên cả `Car` (`[-0,30, +0,30]`, `shift = 0,424 m`, `+8,0%`) và `Cyclist` (`[-0,40, +0,40]`, `shift = 0,566 m`, `+23,6%`). |
| `batch_rule_yaw` | `L-YAW` | Tỉ lệ `Cyclist` lệch yaw `> 135°` so với `Car` gần nhất trong `8 m` (`ctx.neighbors`) kết hợp tỉ lệ ngược chiều làn (`y ∈ [-12, 2]` vs `y ∈ [4, 25]`) | `opp_car8m ≥ 0,38` (`n ≥ 10`) và `opp_lane_flow ≥ 0,65` (`n ≥ 8`) | Bắt đúng **`lo3:L-YAW`** trên `Cyclist` (`opp_car8m = 7/17 = 41,2%`, `opp_lane_flow = 10/12 = 83,3%`). |

Hai lô sạch **`lo2`** và **`lo5`** đều trả về `L-NONE` (`flag = false`).

## 2. Cảnh báo nhầm đã thấy (batch nào, vì sao)

- **Starter `batch_rule_base` cảnh báo nhầm `L-Z` trên `lo1`, `lo3`, `lo4`:** quy tắc mẫu ban đầu chỉ so `median(base)` với `REF_BASE` theo ngưỡng `0,25 m` cho mọi class `n ≥ 5`, nên các box `Cyclist`/`Pedestrian` do PointPillars nhận nhầm trên dải phân cách/vỉa hè cao (`lo1 Cyclist base = −1,18 m`, `lo4 Cyclist base = −1,14 m`, `lo3 Pedestrian base = −1,73 m`) kích hoạt báo giả. Nhóm đã chuyển sang đo so với mặt đất cục bộ `ctx.ground_z(box)` và yêu cầu `n ≥ 12`, loại bỏ hoàn toàn báo giả ở mức lô.
- **Bẫy mẫu nhỏ `Pedestrian` ở `lo5`:** `lo5` có `n = 10` box `Pedestrian` với `median(base − ground_z) = +0,494 m`. Nếu hạ ngưỡng xuống `n ≥ 5`, script sẽ cảnh báo nhầm `lo5:L-Z`. Khi mở xem 4 box trên ảnh camera (`s01f40:p29`, `s01f18:p21`, `s02f33:p18`, `s05f19:p7`), tất cả đều là **box ma (`E6`) trên thân cây và bụi rậm dọc dải phân cách cao**, không phải lỗi `L-Z` của cả lô.
- **Cảnh báo nhầm ở mức từng box (`flags.csv`, 516 cờ):**
  - `rule_points` (`E6`, `< 5` điểm) cảnh báo nhầm xe thật ở khoảng cách xa `35–50 m` hoặc bị che khuất một phần (`occluded`), trong khi bỏ qua các box ma bám trên thân cây/cột đèn có hàng chục đến hàng trăm điểm (ví dụ `lo5 s01f40:p29` có `353` điểm trên thân cây).
  - `rule_base` (`E2`, `|base − ground_z| > 0,3 m`) cảnh báo nhầm một số box thật đứng gần dải phân cách hoặc mặt đường nghiêng nơi vòng `0–4 m` lấy nhầm cao độ lề đường.
  - `lo2` có `Car` kích thước trung vị `4,39 × 1,83 × 1,56 m` và `score = null` (nguồn khác PointPillars, có thêm `Truck`, `Bus`); nếu viết quy tắc so `lo2` với trung vị PointPillars (`4,05 m`) hoặc kiểm thiếu `score` sẽ báo nhầm trên lô sạch này.

## 3. Thứ script không bắt được và cách nhóm bù bằng cách mở box

- **Xác nhận hướng thật (`E1` / `L-YAW`) trên ảnh camera:** quy tắc `batch_rule_yaw` chỉ dùng tương quan với `Car` lân cận và chiều làn mặc định (giả định đường hai chiều chuẩn); nó sẽ suy yếu ở ngã tư, xe quay đầu hoặc nếu cả `Car` lẫn `Cyclist` cùng ngược `180°`. Nhóm bù bằng cách mở soi trực tiếp **ít nhất 3 box vật thật có ảnh camera rõ** ở `lo3` (`s03f45:p2`, `s03f45:p34`, `s05f24:p9`) để thấy rõ người lái quay đầu ngược hẳn mũi tên hướng của box trước khi xoay `dyaw = +3,1416 rad`, và soi lại 2 box khác ở Vòng 3 sau sửa.
- **Box ma có mật độ điểm cao (`E6` trên cây, cột đèn, lan can):** vì vật thể nền có rất nhiều điểm LiDAR, `rule_points` không bắt được. Nhóm bù bằng soi ảnh camera ở các box nghi ngờ (đặc biệt `Pedestrian` và `Cyclist` gần dải phân cách ở `lo1`, `lo3`, `lo5`).
- **Thiếu box (`E5`) và sai class (`E4`):** script chỉ chạy trên các box hiện có trong `prelabel.json` nên không thể phát hiện vật thể bị model bỏ sót (như `Truck`, `Bus` trong các lô PointPillars `lo1, lo3, lo4, lo5, lo6`) hoặc nhầm class khi kích thước nằm trong vùng giao nhau. Nhóm bù bằng kiểm tra ngữ cảnh camera khi mở box ở T4 và rút mẫu ngẫu nhiên 60 box ở T6 QC, đồng thời tổng hợp các lỗi lẻ của model vào báo cáo T5 và phiếu lỗi `TK-1`–`TK-4`.
