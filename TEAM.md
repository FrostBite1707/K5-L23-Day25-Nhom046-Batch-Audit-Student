# TEAM · Day 25

- Mã nhóm: Nhom046
- Lớp: K5-L23

Mỗi người có một mã vai `P1` … `P5`; dùng đúng mã này trong mọi nhật ký. T4 có 3 vòng, sau mỗi vòng lô chuyển sang người kế tiếp, nên mỗi lô qua 3 người. `lo1` … `lo6` trong bảng là 6 lô; số lô trong ô là lô bạn phụ trách ở vòng đó.

> Lưu ý MSSV: cột `MSSV` dùng 9 chữ số (`202603xxx`) để khớp định dạng `[0-9]+` của `labkit/git_gate.py`; mã đầy đủ kèm tiền tố lớp (`2A202603xxx`) được ghi trong phần báo cáo cá nhân.

## Thành viên

Mỗi người một dòng. Giữ nguyên cột MSSV vì `labkit` đối chiếu cột này với tên tệp báo cáo cá nhân.

| MSSV | Họ và tên | Mã vai | Phần việc |
| --- | --- | --- | --- |
| 202603185 | Lê Vân Phi | P1 | Phụ trách hướng dẫn: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc |
| 202603099 | Nguyễn Trọng Bình | P2 | Phụ trách script: `batch_checks.py`, `fix_lot.py` |
| 202603066 | Lê Đức Tường | P3 | Phụ trách nhật ký: `audit_log.csv`, `fix_log.csv`, ngân sách, báo cáo lỗi model, phiếu lỗi |
| 202603174 | Nguyễn Hoàng Diệu | P4 | Phụ trách QC: QC ≥ 60 box, `qc.csv`, `decision.md`, `diagnosis.json` |
| 202603089 | Nguyễn Minh Hiếu | P5 | Thành viên thứ 5: điều phối, nhắc giờ, đổi vòng, tên tệp, Git, slide |

## Chia vòng

**Nhóm 5 người**

| Vòng | P1 | P2 | P3 | P4 | P5 |
| --- | --- | --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3 | lo4 | lo5 | lo6 |
| 2 · Mở box và sửa | lo6 | lo1, lo2 | lo3 | lo4 | lo5 |
| 3 · Xác minh sau sửa | lo5 | lo6 | lo1, lo2 | lo3 | lo4 |

| Vai trò | Thành viên |
| --- | --- |
| Phụ trách hướng dẫn: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc | P1 · Lê Vân Phi (`2A202603185`) |
| Phụ trách script: `batch_checks.py`, `fix_lot.py` | P2 · Nguyễn Trọng Bình (`2A202603099`) |
| Phụ trách nhật ký: nhật ký mở box và sửa, ngân sách, báo cáo lỗi model, phiếu lỗi | P3 · Lê Đức Tường (`2A202603066`) |
| Phụ trách QC: QC ≥ 60 box, `qc.csv`, `decision.md` | P4 · Nguyễn Hoàng Diệu (`2A202603174`) |
| Thành viên thứ 5: nhắc giờ, đổi vòng, tên tệp, slide | P5 · Nguyễn Minh Hiếu (`2A202603089`) |

Làm lô nào thì ngồi máy giữ task của lô đó; máy chung giữ đủ 6 lô (xem [RULES](RULES.md)). Mỗi người ghi một quyết định mình đã đổi sau khi mở box, đưa vào slide 4.
