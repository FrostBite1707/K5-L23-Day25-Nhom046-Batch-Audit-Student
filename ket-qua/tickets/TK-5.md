# TK-5 · Lỗi cố hữu của PointPillars: box ma E6 trên cây/cột đèn và thiếu hoàn toàn Truck/Bus (E5)

- **Mã:** TK-5
- **Batch:** lo1, lo3, lo4, lo5, lo6
- **Mức:** chinh
- **Trạng thái:** mở
- **Kiểu:** E6
- **Hiện tượng:** Trên cả 5 lô sinh từ PointPillars (`lo1, lo3, lo4, lo5, lo6`), model liên tục tạo box ma `Pedestrian`/`Cyclist` bám lên thân cây, bụi rậm và cột đèn dọc dải phân cách (có tới hàng trăm điểm LiDAR nên lọt qua lọc mật độ điểm) và bỏ sót 100% phương tiện lớp `Truck`/`Bus` (`0` box so với `11 Truck + 4 Bus` ở `lo2`).
- **Bằng chứng:** `audit_log.csv` dòng 24, 28–30 (`lo4 s03f52:p6 Cyclist` đặt thẳng lên cột đèn đường `cam07`; `lo5 s01f40:p29 Pedestrian` có `353` điểm LiDAR đặt lên thân cây trên dải phân cách `cam07`, `s01f18:p21` và `s02f33:p18` đặt lên gốc cây/bụi rậm); `check_setup.py --counts` xác nhận `0 Truck, 0 Bus` trên cả 5 lô PointPillars (`947` box `≤ 50 m`) trong khi `lo2` có `8 Truck + 2 Bus` trong `≤ 50 m`; T1 (`prelabel_report.md`, `s01f55`) cũng ghi nhận xóa `17/31` box ma và phải vẽ thêm `Truck` (`id = 9482`).
- **Ví dụ:** `lo5 s01f40:p29` (`Pedestrian`, `cam07`, `d = 7,0 m`, thân cây), `lo5 s01f18:p21` (`Pedestrian`, `cam01`, `d = 14,2 m`, gốc cây), `lo4 s03f52:p6` (`Cyclist`, `cam07`, `d = 12,6 m`, cột đèn), `lo3 s03f45:p38` (`Cyclist`, `cam07`, `d = 12,7 m`, cột biển báo).
- **Tác động:** Gây nhiễu `Pedestrian`/`Cyclist` nghiêm trọng ở dải phân cách (làm `lo5 Pedestrian` có `b−gz = +0,494 m` dễ gây báo giả `L-Z`), tốn công xóa box ma trong CVAT (chiếm phần lớn công sửa ở T1), và bỏ sót xe tải/xe buýt lớn trên đường.
- **Đề nghị:** Đội model bổ sung dữ liệu âm (hard negative mining) cho thân cây/cột đèn trên dải phân cách, nâng ngưỡng lọc `score` riêng cho lớp `Pedestrian`/`Cyclist`, và huấn luyện mở rộng taxonomy đủ 5 lớp gồm `Truck` và `Bus`.
- **Đã làm:** Đây là lỗi lẻ cố hữu xuất hiện đồng đều ở mọi lô PointPillars (không phải lỗi cài riêng của từng lô), nên nhóm không xóa hàng loạt bằng quy tắc mù mà giữ quyết định `Release` cho các lô đã sạch lỗi cả lô và chuyển toàn bộ bằng chứng qua phiếu này cho đội model.
