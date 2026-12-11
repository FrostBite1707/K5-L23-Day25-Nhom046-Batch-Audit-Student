# Báo cáo nhóm · Day 25

- **Mã nhóm:** Nhom046
- **Level / Lớp:** K5-L23 (Lớp 2A)
- **Phân công chi tiết:** xem [TEAM.md](../../TEAM.md) (`P1` Lê Vân Phi, `P2` Nguyễn Trọng Bình, `P3` Lê Đức Tường, `P4` Nguyễn Hoàng Diệu, `P5` Nguyễn Minh Hiếu)

## 1. Bảng tổng hợp 6 batch

| Batch | Chẩn đoán ban đầu | Phép sửa giữ lại (`fix_lot.py`) | Kết quả sau sửa (`batch_report_sau_sua.json`) | Kết quả QC (`qc.csv`, `n = 60`, `seed = "Nhom046"`) | Quyết định cuối |
|---|---|---|---|---|---|
| **lo1** | `L-XY` (toàn lô, 220 box) | `--dx -0.40 --dy 0.35` → `lo1_fixed.json` | `L-NONE` (`xy_shift 0,424/0,566 → 0,000 m`; `rate_e6 8,2% → 2,3%`) | `n = 9`, `0` nặng, `3` chính (`E6: 2/9`, `E7: 1/9`), `0` lỗi mặt bằng lặp | **Release** |
| **lo2** | `L-NONE` (lô sạch 5 lớp) | Giữ nguyên bản gốc (`""`) | `L-NONE` (`Car 4,39 × 1,83 × 1,56 m`; `b−gz = +0,079 m`) | `n = 10`, `0` nặng, `0` chính (`8 OK`, `2 nhe`) | **Release** |
| **lo3** | `L-YAW` (`Cyclist`, 38 box) | `--class Cyclist --dyaw 3.1416` → `lo3_fixed.json` | `L-NONE` (`opp_car8m 41,2% → 17,6%`; `opp_lane 83,3% → 16,7%`) | `n = 9`, `0` nặng, `3` chính (`E6: 2/9`, `E4: 1/9`), `0/9` lỗi `E1` | **Release** |
| **lo4** | `L-SIZE` (`Car`, 135 box) | `--class Car --scale-l 1.1765 --scale-w 1.1765 --scale-h 1.1765 --keep-base` → `lo4_fixed.json` | `L-NONE` (`Car 3,54/1,49/1,27 → 4,16/1,75/1,50 m`; Bảng 4.3 `0% → 64,4%`; `rate_e3 28,8% → 1,2%`) | `n = 9`, `0` nặng, `2` chính (`E6: 2/9`), `0/9` lỗi `E3` | **Release** |
| **lo5** | `L-NONE` (PointPillars sạch) | Giữ nguyên bản gốc (`""`) | `L-NONE` (`Car b−gz = +0,143 m`; `Cyclist +0,026 m`; 3/3 `Pedestrian` soi là box ma cây `E6`) | `n = 12`, `0` nặng, `3` chính (`E6: 3/12 = 25,0% ≤ 30%`) | **Release** |
| **lo6** | `L-Z` (toàn lô, 192 box) | `--dz -0.45` → `lo6_fixed.json` | `L-NONE` (`Car b−gz +0,518 → +0,068 m`; `Cyclist +0,555 → +0,105 m`; `rate_e2 70,3% → 38,0%`) | `n = 11`, `0` nặng, `3` chính (`E6: 3/11 = 27,3% ≤ 30%`), `0/11` lỗi `E2` | **Release** |

## 2. Dẫn chứng trong thư mục bài nộp

Toàn bộ bằng chứng được lưu trong [ket-qua/](../../ket-qua/) và [src/batch_checks.py](../../src/batch_checks.py):

- **T1 (Đo mốc đối chiếu):** [ket-qua/prelabel_report.md](../../ket-qua/prelabel_report.md) — đo trên frame `s01f55` (Day 24 L5), công sửa `8,10` so với vẽ mới `15,0` (tiết kiệm `46,0%`), 0 lượt mở thuộc 6 lô Day 25.
- **T2 (Kế hoạch & ngân sách):** [ket-qua/audit_plan.md](../../ket-qua/audit_plan.md) — 5 giả thuyết có cách bác bỏ, ngân sách 40 lượt soi, cập nhật thay đổi tại mục 5.
- **T3 (Script đo cả lô):** [src/batch_checks.py](../../src/batch_checks.py), [ket-qua/batch_report.json](../../ket-qua/batch_report.json), [ket-qua/flags.csv](../../ket-qua/flags.csv) (`516` cờ box), [ket-qua/script_note.md](../../ket-qua/script_note.md) — bắt đúng 4/4 lô hỏng, 0/2 báo nhầm.
- **T4 (Mở box, sửa, xác minh):** [ket-qua/audit_log.csv](../../ket-qua/audit_log.csv) (`36/40` lượt soi, dư 4 lượt), [ket-qua/fix_log.csv](../../ket-qua/fix_log.csv), [ket-qua/batch_report_sau_sua.json](../../ket-qua/batch_report_sau_sua.json) (`6/6 L-NONE`, tổng cờ box giảm `516 → 395`), các tệp sửa `lo1_fixed.json`, `lo3_fixed.json`, `lo4_fixed.json`, `lo6_fixed.json`.
- **T5 (Báo cáo lỗi model & phiếu lỗi):** [ket-qua/model_defect_report.md](../../ket-qua/model_defect_report.md) và 5 phiếu [TK-1](../../ket-qua/tickets/TK-1.md), [TK-2](../../ket-qua/tickets/TK-2.md), [TK-3](../../ket-qua/tickets/TK-3.md), [TK-4](../../ket-qua/tickets/TK-4.md), [TK-5](../../ket-qua/tickets/TK-5.md).
- **T6 (QC & quyết định khóa):** [ket-qua/qc.csv](../../ket-qua/qc.csv), [ket-qua/decision.md](../../ket-qua/decision.md), [ket-qua/diagnosis.json](../../ket-qua/diagnosis.json).
- **T8 (Slide trình bày):** [ket-qua/present.pdf](../../ket-qua/present.pdf) (5 slide chỉ dùng bảng, biểu đồ và sơ đồ; không chèn ảnh camera/CVAT/BEV).

## 3. Kết luận sau phản biện và điều nhóm bỏ sót

- **Giữ nguyên quyết định `Release` cho cả 6 lô:** Không tạo `verdict_revised.json` và giữ nguyên toàn bộ tệp đã khóa ở tag `lock-d25`. Bằng chứng bảo vệ: `batch_report_sau_sua.json` sạch `0/6` cảnh báo lô, 9/9 box xác minh Vòng 3 đạt `OK`, và mẫu QC 60 box (`seed = "Nhom046"`) không có lỗi nặng (`0/60`) hay mã lỗi chính nào vượt ngưỡng `30%` (các lỗi `E6` `22,2%–27,3%` lặp đều trên cả 5 lô PointPillars do box ma cây/bụi rậm — là lỗi cố hữu của model đã ghi ở `TK-5`, không phải lỗi riêng của lô).
- **Điều nhóm bỏ sót:**
  1. Chưa đếm định lượng tổng số `Truck`/`Bus` bị PointPillars bỏ sót (`E5`) trên toàn bộ 30 frame của 5 lô (`lo1, lo3, lo4, lo5, lo6`).
  2. Chưa viết quy tắc lọc tự động cho box ma đặt ngay trên xe ego ở bán kính `< 2 m` (`lo3 s03f14:p12` và `lo5 s01f18:p16`, `d = 1,3 m`) — chỉ phát hiện khi rút mẫu QC T6.
  3. Chưa kiểm định 31 box ngoài bán kính `50 m` của `lo2` và mới soi chủ yếu vùng `< 25 m` trong T4 (vùng `35–50 m` chỉ phủ qua mẫu QC 60 box).

## 4. Báo cáo cá nhân của các thành viên

- `P1` · Lê Vân Phi (`2A202603185`): [202603185_LeVanPhi.md](202603185_LeVanPhi.md)
- `P2` · Nguyễn Trọng Bình (`2A202603099`): [202603099_NguyenTrongBinh.md](202603099_NguyenTrongBinh.md)
- `P3` · Lê Đức Tường (`2A202603066`): [202603066_LeDucTuong.md](202603066_LeDucTuong.md)
- `P4` · Nguyễn Hoàng Diệu (`2A202603174`): [202603174_NguyenHoangDieu.md](202603174_NguyenHoangDieu.md)
- `P5` · Nguyễn Minh Hiếu (`2A202603089`): [202603089_NguyenMinhHieu.md](202603089_NguyenMinhHieu.md)
