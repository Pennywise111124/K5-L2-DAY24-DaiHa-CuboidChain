# TEAM · Day 24

- Mã nhóm: DaiHa
- Lớp: L2
- Fork: Public.

Thành viên k là tác giả của phần việc Lk. T là tác giả, K1 và K2 là hai người kiểm khác nhau. Task CVAT nằm cố định trên máy tác giả; K1 và K2 sang máy đó để kiểm. Vòng 2 giữ nguyên tác giả và frame, chỉ đổi chỗ K1 và K2.

## 1. Thành viên và vai phụ trách

| STT | Bí danh | Tác giả | Vai phụ trách | Sản phẩm chính |
| --- | --- | --- | --- | --- |
| 1 | DAI | L1 | Guideline owner | `guideline_v0.md`, `guideline_v1.md`, bảng mã lỗi, `cr_form.csv` |
| 2 | HUYEN | L2 | Script lead, kiêm điều phối | `checks.py`, `script_report.md`, đồng hồ, kiểm tên snapshot |
| 3 | DUNG | L3 | Audit lead | `audit_log_r1.csv`, `audit_log_r2.csv`, `member_report_v0.md`, `member_report_v1.md` |
| 4 | HIEU | L4 | QA lead | `qc5.csv`, `qc5-frames.csv`, `decision.md` |

## 2. Lịch chuyền tay (dự kiến)

| Phần việc | T | K1 vòng 1 | K2 vòng 1 | K1 vòng 2 | K2 vòng 2 |
| --- | --- | --- | --- | --- | --- |
| L1 | DAI | HUYEN | DUNG | DUNG | HUYEN |
| L2 | HUYEN | DUNG | HIEU | HIEU | DUNG |
| L3 | DUNG | HIEU | DAI | DAI | HIEU |
| L4 | HIEU | DAI | HUYEN | HUYEN | DAI |

### Ai ngồi máy nào ở từng lượt

| Lượt | Giờ | DAI | HUYEN | DUNG | HIEU |
| --- | --- | --- | --- | --- | --- |
| V1 · Lượt 1 (T) | 14:45–15:00 | L1, máy mình | L2, máy mình | L3, máy mình | L4, máy mình |
| V1 · Lượt 2 (K1) | 15:00–15:15 | L4, máy HIEU | L1, máy DAI | L2, máy HUYEN | L3, máy DUNG |
| V1 · Lượt 3 (K2) | 15:15–15:30 | L3, máy DUNG | L4, máy HIEU | L1, máy DAI | L2, máy HUYEN |
| V2 · Lượt 1 (T) | 16:30–16:43 | L1, máy mình | L2, máy mình | L3, máy mình | L4, máy mình |
| V2 · Lượt 2 (K1) | 16:43–16:56 | L3, máy DUNG | L4, máy HIEU | L1, máy DAI | L2, máy HUYEN |
| V2 · Lượt 3 (K2) | 16:56–17:10 | L4, máy HIEU | L1, máy DAI | L2, máy HUYEN | L3, máy DUNG |

## 3. Trách nhiệm theo vai

| Trách nhiệm | Thành viên |
| --- | --- |
| Guideline và `cr_form.csv` | DAI |
| Bảng mã lỗi E1–E8 (và E9, E10 nếu cần) | DUNG |
| Gom audit (`audit_log_r1.csv`, `audit_log_r2.csv`) và báo cáo thành viên | DUNG |
| Sprint script, `checks.py`, `script_report.md` | HUYEN (kiêm điều phối, canh đồng hồ, kiểm tên snapshot) |
| Nghiệm thu QC 5 | HIEU |

Luật viết ở T4: DAI `rule_overlap` (E6), DUNG `rule_axis` (E1), HIEU `rule_flip` (E1), HUYEN `rule_ground_ghost` và gộp luật (E6).
