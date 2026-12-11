# Kế hoạch kiểm định · Nhóm Nhom046

Dữ liệu đầu vào kiểm bằng `python check_setup.py --data data --counts` (chỉ xem số frame và số box theo class, chưa mở dữ liệu chi tiết):
- `lo1`: 6 frame (`Car: 142, Cyclist: 69, Pedestrian: 9`) — 220 box
- `lo2`: 6 frame (`Bus: 4, Car: 82, Cyclist: 34, Pedestrian: 14, Truck: 11`) — 145 box
- `lo3`: 6 frame (`Car: 138, Cyclist: 38, Pedestrian: 7`) — 183 box
- `lo4`: 6 frame (`Car: 135, Cyclist: 30, Pedestrian: 5`) — 170 box
- `lo5`: 6 frame (`Car: 123, Cyclist: 49, Pedestrian: 10`) — 182 box
- `lo6`: 6 frame (`Car: 128, Cyclist: 59, Pedestrian: 5`) — 192 box

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

- **H1 (`L-Z` — lệch độ cao cả lô):** Ít nhất một lô bị dịch trục `z` hàng loạt trên các class có đủ mẫu (`n ≥ 10`) do sai tham số hiệu chuẩn độ cao mặt đường hoặc lỗi xuất tọa độ. **Bác bỏ nếu** mọi lô đều có trung vị độ lệch đáy so với mặt đất cục bộ `median(base − ground_z)` nằm trong `±0,25 m` so với mức tham chiếu liên lô (`~0,08 m`) và không chênh `> 0,25 m` so với `REF_BASE` trên lớp `Car`.
- **H2 (`L-SIZE` — co giãn kích thước cả class):** Ít nhất một lô có lớp `Car` hoặc `Cyclist` bị co giãn kích thước đồng loạt (`scale ≠ 1,0`). **Bác bỏ nếu** trung vị `(l, w, h)` của mọi lô trên lớp có `n ≥ 10` đều lệch `≤ 8%` so với trung vị liên lô của các lô cùng nguồn PointPillars và tỉ lệ box nằm trong Bảng 4.3 của lớp `Car` đạt `≥ 30%`.
- **H3 (`L-XY` — lệch vị trí mặt bằng cả lô):** Ít nhất một lô bị dịch đồng loạt theo `(dx, dy)` trên mặt bằng `XY` khiến cụm điểm LiDAR phía trên mặt đất bị lệch khỏi tâm box theo cùng một vector trên nhiều class. **Bác bỏ nếu** phép dịch tối ưu `(dx, dy)` làm cực đại số điểm LiDAR trên mặt đất lọt vào hộp ở mọi lô đều có độ lớn `hypot(dx, dy) < 0,25 m` hoặc mức tăng điểm `< 5%`.
- **H4 (`L-YAW` — ngược hướng hàng loạt trên một class):** Ít nhất một lô có lớp `Cyclist` (hoặc `Car`) bị đảo ngược hướng `180°` so với chiều lưu thông. **Bác bỏ nếu** tỉ lệ `Cyclist` ngược hướng (`> 135°`) so với `Car` gần nhất trong bán kính `8 m` không vượt ngưỡng bất thường (`> 38%` kết hợp đảo chiều rõ rệt theo làn trái/phải) và soi ảnh camera trên `≥ 3` box có vật thật cho thấy đầu box khớp hướng xe.
- **H5 (khác biệt phân bố nguồn ở `lo2` không đồng nghĩa lỗi cả lô):** `lo2` là lô duy nhất có `Bus (4)` và `Truck (11)` và số `Car (82)` thấp hơn các lô khác (`123–142`), có thể đến từ nguồn nhãn/model khác chứ không phải bị cài lỗi hình học. **Bác bỏ nếu** script đo hình học (`L-Z`, `L-SIZE`, `L-XY`, `L-YAW`) phát hiện độ lệch hệ thống trên `lo2` và soi box trên camera xác nhận lỗi lặp.

## 2. Thống kê sẽ tính (script)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
|---|---|---|---|
| Trung vị độ lệch đáy `median(base − ground_z)` và `median(base)` | Car, Cyclist, Pedestrian, Truck, Bus (`n ≥ 10`) | Mặt đất cục bộ `ctx.ground_z(box)` và trung vị liên lô (`~0,08 m`) | `\|median(base − ground_z)\| > 0,30 m` (trên class có `n ≥ 15`, tránh mẫu nhỏ `Pedestrian`) |
| Trung vị kích thước `(l, w, h)` & tỉ lệ trong Bảng 4.3 | Car, Cyclist, Pedestrian, Truck, Bus (`n ≥ 10`) | Bảng 4.3 và trung vị chuẩn PointPillars (`Car ~4,05 × 1,73 × 1,50 m`) | Tỉ lệ `Car` trong Bảng 4.3 `< 0,20` hoặc trung vị `l, w, h` đồng loạt lệch `> 10%` so với ngưỡng tham chiếu |
| Vector dịch mặt bằng `(dx, dy)` tối ưu mật độ điểm LiDAR (`z > ground_z + 0,30 m`) và độ lệch tâm điểm trong box | Car, Cyclist, Pedestrian (`d ≤ 35 m`, `n ≥ 10`) | Đám mây điểm LiDAR vật thể trong frame (`ctx.points`) | `hypot(dx, dy) ≥ 0,25 m` kèm mức tăng điểm lọt box `≥ 6%` (và nhất quán trên `≥ 2` class) |
| Tỉ lệ `Cyclist` ngược hướng (`> 135°`) so với `Car` gần nhất trong `8 m` & tỉ lệ ngược chiều làn (`y ≤ 2` vs `y ≥ 4`) | Cyclist (`n ≥ 10`, `n_pairs ≥ 10`) | `ctx.neighbors(box, 8)` (lớp `Car`) và hướng làn đường | Tỉ lệ ngược hướng `> 0,38` (gợi ý `L-YAW`, bắt buộc soi camera `≥ 2` box thật để xác nhận) |
| Tỉ lệ cờ từng box theo mã `E2`, `E3`, `E6` | Mọi class | Các quy tắc `rule_base`, `rule_size`, `rule_points` (Day 24) | Ghi vào `evidence` và `flags.csv` để xếp hạng box cần mở trước |

## 3. Ngân sách 40 lần mở box

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
|---|---:|---:|---:|---:|---:|
| lo1 | 0 | 3 | 2 | 2 | 7 |
| lo2 | 0 | 3 | 2 | 1 | 6 |
| lo3 | 0 | 3 | 2 | 2 | 7 |
| lo4 | 0 | 3 | 2 | 2 | 7 |
| lo5 | 0 | 3 | 2 | 1 | 6 |
| lo6 | 0 | 3 | 2 | 2 | 7 |
| **Cộng** | **0** | **18** | **12** | **10** | **40** |

Cách rút box: ưu tiên mở **3 box bị script cảnh báo rõ nhất** (khoảng cách gần `d < 25 m`, có ảnh camera rõ để tránh box ma trên cây) ở Vòng 2; với lô không bị cảnh báo mở **3–4 box ngẫu nhiên/nghi ngờ nhất** (có đại diện từng class, đặc biệt kiểm tra class có mẫu nhỏ như `Pedestrian` ở `lo5` hay `Car`/`Cyclist` ở `lo2`) để chống bỏ sót; sau khi sửa cả lô ở Vòng 2, mở **ít nhất 2 box khác** (không trùng Vòng 2) ở Vòng 3 để xác minh phép sửa cải thiện thực sự.

## 4. Khi nào dừng, khi nào kết luận

- Script cảnh báo một batch: mở tối đa **3 box** (xem cả góc nhìn bên/BEV và ảnh camera) để xác nhận lỗi có lặp nhất quán trên vật thể thật trước khi áp dụng `fix_lot.py` cho cả lô.
- Coi batch **không có lỗi hàng loạt (`L-NONE`)** khi không có quy tắc `batch_rule_*` nào vượt ngưỡng trên class có đủ mẫu (`n ≥ 15`) và mọi nghi vấn trên mẫu nhỏ đã được giải thích bằng lỗi lẻ; vẫn mở kiểm tra tối thiểu **3–4 box** trên camera/LiDAR để tránh bỏ sót.
- Kết luận là **lỗi hàng loạt (`L-Z`, `L-SIZE`, `L-XY`, `L-YAW`)** khi đồng thời thỏa mãn: (a) chỉ số toàn lô vượt ngưỡng và lệch rõ rệt so với các lô còn lại, và (b) **ít nhất 2–3 box thật** mở xem trực tiếp trên camera + LiDAR đều lặp cùng một kiểu lỗi với cùng chiều/độ lớn.
- Dừng mở thêm box trên một lô khi đã xác nhận đủ bằng chứng cho chẩn đoán + xác minh sau sửa (`≥ 2` box khác), giữ tổng `opened=Y` toàn nhóm `≤ 40`.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

- `15:55`: Phân bổ thực tế giữ đúng tổng ngân sách `≤ 40` (`36/40` lượt soi, còn dư `4` lượt; mọi lô đều không vượt hạn mức riêng: `lo1=6/7`, `lo2=4/6`, `lo3=7/7`, `lo4=7/7`, `lo5=6/6`, `lo6=6/7`). Cụ thể: ở `lo5` dùng thêm `3` lượt trong phần dự phòng/Vòng 3 (tổng 6 lượt Vòng 2) để soi kỹ 3 box `Pedestrian` có `base − ground_z = +0,494 m` và xác minh đó là box ma trên thân cây (`E6`), không phải lỗi cả lô `L-Z`; ở `lo2` và `lo5` không sửa cả lô nên không tốn lượt Vòng 3 xác minh sau sửa.
