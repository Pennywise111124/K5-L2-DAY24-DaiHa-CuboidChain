# Session · Day 24 · Nhóm DaiHa

- Mã nhóm: DaiHa
- Lớp: L2
- SEED: `<SEED coach công bố>`
- SHA256 danh sách frame (`local/frames.txt`, 24 mã, theo thứ tự coach giao): `ee32cd3aff36180f76102c7e775303a38ea63cac6674843dbd9291ed12be1a50`
- Lệnh tạo lịch (chạy ở gốc repo, giữ đúng thứ tự bí danh DAI HUYEN DUNG HIEU ở cả hai vòng, đổi thứ tự thì `labkit` báo lịch vòng 2 sai):
  - `python scripts/session.py local/frames.txt DAI HUYEN DUNG HIEU --out ket-qua/schedule.csv`
  - `python scripts/session.py local/frames.txt DAI HUYEN DUNG HIEU --round 2 --out ket-qua/schedule_r2.csv`
- Fork: `K5-L2-DAY24-DaiHa-CuboidChain` (Public). Hồ sơ chỉ ghi bí danh.

## 1. Thành viên và vai phụ trách

Thành viên k là tác giả của phần việc Lk. Vai phụ trách cố định cả buổi.

| STT | Bí danh | Tác giả | Vai phụ trách | Sản phẩm chính |
| --- | --- | --- | --- | --- |
| 1 | DAI | L1 | Guideline owner | `guideline_v0.md`, `guideline_v1.md`, bảng mã lỗi, `cr_form.csv` |
| 2 | HUYEN | L2 | Script lead, điều phối | `checks.py`, `script_report.md`, đồng hồ, kiểm tên snapshot |
| 3 | DUNG | L3 | Audit lead | `audit_log_r1.csv`, `audit_log_r2.csv`, `member_report_v0.md`, `member_report_v1.md` |
| 4 | HIEU | L4 | QA lead | `qc5.csv`, `qc5-frames.csv`, `decision.md` |

## 2. Phần việc vòng 1

Task CVAT nằm cố định trên máy tác giả (T). K1 và K2 sang máy đó để kiểm.

| L | Frame | T | K1 | K2 | Task ID CVAT (máy T) |
| --- | --- | --- | --- | --- | --- |
| L1 | s01f08 s02f00 s02f52 s03f44 s04f43 s05f07 | DAI | HUYEN | DUNG | 27 |
| L2 | s01f12 s02f25 s02f55 s03f54 s04f50 s05f29 | HUYEN | DUNG | HIEU | 26 |
| L3 | s01f15 s02f35 s03f08 s04f16 s04f58 s05f37 | DUNG | HIEU | DAI | 28 |
| L4 | s01f51 s02f37 s03f27 s04f36 s05f01 s05f41 | HIEU | DAI | HUYEN | 29 |

## 3. Vòng 2 (`schedule_r2.csv`)

Giữ tác giả và frame, đổi chỗ K1/K2.

| L | T | K1 | K2 |
| --- | --- | --- | --- |
| L1 | DAI | DUNG | HUYEN |
| L2 | HUYEN | HIEU | DUNG |
| L3 | DUNG | DAI | HIEU |
| L4 | HIEU | HUYEN | DAI |

## 4. Ai ngồi máy nào ở từng lượt

| Lượt | Giờ | DAI | HUYEN | DUNG | HIEU |
| --- | --- | --- | --- | --- | --- |
| V1 · Lượt 1 (T) | 14:45–15:00 | L1, máy mình | L2, máy mình | L3, máy mình | L4, máy mình |
| V1 · Lượt 2 (K1) | 15:00–15:15 | L4, máy HIEU | L1, máy DAI | L2, máy HUYEN | L3, máy DUNG |
| V1 · Lượt 3 (K2) | 15:15–15:30 | L3, máy DUNG | L4, máy HIEU | L1, máy DAI | L2, máy HUYEN |
| V2 · Lượt 1 (T) | 16:30–16:43 | L1, máy mình | L2, máy mình | L3, máy mình | L4, máy mình |
| V2 · Lượt 2 (K1) | 16:43–16:56 | L3, máy DUNG | L4, máy HIEU | L1, máy DAI | L2, máy HUYEN |
| V2 · Lượt 3 (K2) | 16:56–17:10 | L4, máy HIEU | L1, máy DAI | L2, máy HUYEN | L3, máy DUNG |

## 5. Xuất snapshot

Người vừa làm xong lượt xuất ngay trên máy đó, trước khi đứng dậy. Mỗi file xuất một lần, lệnh không cho ghi đè. Tài khoản CVAT là tài khoản của máy tác giả; tác giả đặt sẵn `CVAT_PASSWORD` trên máy mình.

| Lượt | Tên file | Ví dụ với L1 |
| --- | --- | --- |
| Sau T2 (tác giả) | `r0_L<n>.csv` | DAI xuất `r0_L1.csv` |
| V1 · Lượt 1 | `r1_L<n>_T.csv` | DAI xuất `r1_L1_T.csv` |
| V1 · Lượt 2 | `r1_L<n>_K1.csv` | HUYEN xuất `r1_L1_K1.csv` trên máy DAI |
| V1 · Lượt 3 | `r1_L<n>_K2.csv` | DUNG xuất `r1_L1_K2.csv` trên máy DAI |
| V2 · Lượt 1–3 | `r2_L<n>_T/K1/K2.csv` | DAI, DUNG, HUYEN lần lượt xuất |

```sh
python scripts/export_snapshot.py --host http://localhost:8080 --user <TÀI_KHOẢN_CVAT_CỦA_MÁY> --task <TASK_ID> --out ket-qua/snapshots/r1_L1_K1.csv
```

## 6. Diễn biến theo chặng

Ghi trạng thái (`xong` / `chưa`) và số liệu thật vào cột cuối khi chặng kết thúc.

### 14:00–14:10 · Nhận phần việc

| Việc | Người làm | Đầu ra | Kết quả |
| --- | --- | --- | --- |
| Lưu 24 mã frame của coach vào `local/frames.txt`, đúng thứ tự giao | HUYEN | `local/frames.txt` | `<>` |
| Chạy hai lệnh `session.py`, chép SHA256 | HUYEN | `schedule.csv`, `schedule_r2.csv`, SHA256 ở đầu file | `<>` |
| Tạo `session.md` (file này) | DAI | `ket-qua/session.md` | `<>` |
| Chép và điền `TEAM.md` (chỉ bí danh) | DAI | `ket-qua/TEAM.md` | `<>` |
| Đọc dòng của mình trong `schedule.csv`, nhớ 6 mã frame làm tác giả | Cả nhóm | — | `<>` |

### T1 · 14:10–14:30 · Guideline v0

| Việc | Người làm | Đầu ra | Kết quả |
| --- | --- | --- | --- |
| Viết `guideline_v0.md` ≤ 1 trang, ≥ 5 Rule ID `R-DAIHA-01`… cho 5 chủ đề: che khuất, thưa điểm, hướng đầu xe, đáy chạm đường, ranh giới Car/Truck. Mỗi quy tắc có tiêu chí đo được | DAI | `guideline_v0.md` | `<số Rule ID>` |
| Đề xuất ngưỡng số khớp luật script (0,3 m cho E2, ±15% cho E3) | HUYEN | ngưỡng trong guideline | `<>` |
| Chốt bảng mã lỗi E1–E8 và mức mặc định; thêm E9/E10 nếu cần | DUNG | bảng mã lỗi | `<có/không E9, E10>` |
| Gán thử 2 frame bằng pre-label tạm, báo chỗ mơ hồ | HIEU | danh sách chỗ mơ hồ | `<>` |

### T2 · 14:30–14:45 · Pre-label (mỗi người trên phần việc của mình)

- `best_config.json` dùng chung: của `<bí danh>` (Day 14), chép vào `ket-qua/tools/best_config.json`. HUYEN chọn cấu hình có chi phí sửa thấp nhất trong 4 người; không ai có thì dùng mặc định.

Các bước mỗi tác giả (ví dụ L1 của DAI; người khác thay L1 bằng L2/L3/L4 và `--student` tương ứng):

1. Trong repo Day 14, ghi 6 mã frame vào `frames_L1.txt`.
2. Tạo task CVAT 3D:

```sh
python scripts/vf_cvat.py prelabel --student DAY24-DAIHA-L1 --task A --data "<Data-VF>" --frames frames_L1.txt --host http://localhost:8080 --user <TÀI_KHOẢN>
```

3. Lấy task ID từ URL, kiểm đủ 6 frame và có ảnh camera, báo DUNG ghi vào bảng mục 2.
4. Chạy PointPillars (repo Day 14):

```sh
python scripts/pp_prelabel.py --data "<Data-VF>" --frames frames_L1.txt --config best_config.json --out local/pp_L1.json
```

5. Chép `pp_L1.json` sang `local/` của repo Day 24, nạp vào task và xuất bản gốc:

```sh
python scripts/prelabel.py to-csv local/pp_L1.json --out local/pre_L1.csv
python scripts/prelabel.py push local/pre_L1.csv --host http://localhost:8080 --user <TÀI_KHOẢN> --task <TASK_ID>
python scripts/export_snapshot.py --host http://localhost:8080 --user <TÀI_KHOẢN> --task <TASK_ID> --out ket-qua/snapshots/r0_L1.csv
```

6. Nếu `push` báo có hộp bị bỏ qua, kiểm lại tên frame và nhãn. Không sửa `r0_L<n>.csv` sau khi xuất.

| Phần | Tác giả | Task ID | Số hộp pre-label | `r0` đã xuất | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| L1 | DAI | 27 | `<>` | `<>` | `<>` |
| L2 | HUYEN | 26 | `<>` | `<>` | `<>` |
| L3 | DUNG | 28 | `<>` | `<>` | `<>` |
| L4 | HIEU | 29 | `<>` | `<>` | `<>` |

### T3 · 14:45–15:30 · Vòng 1 (3 lượt × 15 phút)

Ngồi đúng máy theo bảng mục 4. Đổi máy mất 1 phút.

- **Lượt 1, T:** sửa pre-label theo guideline v0: xóa hộp ma, thêm hộp thiếu trong 50 m, chỉnh hướng (đối chiếu camera), đáy (view Side), kích thước và tâm (view Top/Front), lớp, cờ occluded. Xuất `r1_L<n>_T.csv`.
- **Lượt 2, K1:** kiểm từng hộp bằng 4 view và ảnh camera, quét cả frame tìm vật thiếu. Mỗi lỗi ghi ngay một dòng vào bảng audit chung với `luot = 2`. Xuất `r1_L<n>_K1.csv`.
- **Lượt 3, K2:** kiểm bản đã qua T và K1, bắt cả lỗi do K1 làm hỏng, soi kỹ ít nhất 3 hộp. Ghi audit `luot = 3`, `nguon_loi` là T, K1 hoặc PL. Xuất `r1_L<n>_K2.csv`.
- **Quy tắc `box_id`:** dùng đúng ID trong snapshot đang kiểm (lượt 2 → ID trong `_T`, lượt 3 → ID trong `_K1`). Lỗi E5 (thiếu vật) để trống `box_id`.
- **Cuối T3:** DUNG xuất bảng audit thành `ket-qua/audit_log_r1.csv` (UTF-8, đúng cột mẫu) rồi chạy `python -m labkit --checkpoint round-1`.

Mẫu dòng audit: `1,L1,s01f12,7,Car,DAI,HUYEN,2,E2,chinh,co,T,đáy cao hơn mặt đường 0,45 m ở view Side`

| Phần | T | K1 | K2 | Số dòng audit lượt 2 | Số dòng audit lượt 3 | 3 snapshot đã xuất |
| --- | --- | --- | --- | --- | --- | --- |
| L1 | DAI | HUYEN | DUNG | `<>` | `<>` | `<>` |
| L2 | HUYEN | DUNG | HIEU | `<>` | `<>` | `<>` |
| L3 | DUNG | HIEU | DAI | `<>` | `<>` | `<>` |
| L4 | HIEU | DAI | HUYEN | `<>` | `<>` | `<>` |

`labkit --checkpoint round-1`: `<kết quả>`

### T4 · 15:30–16:05 · Sprint script

HUYEN chép `scripts/checks_starter.py` thành `ket-qua/checks.py`. Mỗi người viết một luật trong 15 phút đầu, gửi hàm cho HUYEN gộp.

| Người | Luật | Mã lỗi | Ý tưởng | Xong |
| --- | --- | --- | --- | --- |
| DAI | `rule_overlap` | E6 | Hai hộp cùng frame có BEV-IoU > 0,3 là hộp trùng (dùng lại `bev_iou` trong `prelabel.py`) | `<>` |
| DUNG | `rule_axis` | E1 | Trục chính (PCA) của cụm điểm lệch > 30° so với yaw; chỉ áp dụng khi hộp có ≥ 30 điểm và l/w > 1,5 | `<>` |
| HIEU | `rule_flip` | E1 | Hộp Car ngược hướng (> 150°) so với trung vị hướng của ≥ 2 hộp Car lân cận trong 10 m có trục song song | `<>` |
| HUYEN | `rule_ground_ghost` + gộp | E6 | Đa số điểm trong hộp nằm sát mặt đất (< 0,3 m trên `ground_z`); chỉnh ngưỡng Bus nếu `R_SIZE` cờ nhầm | `<>` |

HUYEN chạy đo, sau đó mở các cờ `khop_audit=0` bằng `bev_viz.py` trước khi kết luận cờ nhầm:

```sh
python scripts/script_eval.py ket-qua/checks.py ket-qua/audit_log_r1.csv --snapshots ket-qua/snapshots --schedule ket-qua/schedule.csv --data-vf data --round 1 --flags-out ket-qua/flags_eval_r1.csv --out ket-qua/script_eval_r1.json
python scripts/bev_viz.py ket-qua/flags_eval_r1.csv --snapshot ket-qua/snapshots/r1_L1_T.csv --data-vf data --checks ket-qua/checks.py --out ket-qua/bev/r1_L1_T
```

`script_report.md` (HUYEN): recall và precision theo mã lỗi kèm tử số/mẫu số, số cờ và precision theo luật, tối đa 3 ví dụ cờ đúng và 2 ví dụ cờ nhầm. Giữ `null` khi mẫu số bằng 0 và giải thích. Không đo script trên snapshot `_K2`.

### T5 · 16:05–16:25 · Báo cáo điểm yếu và đề xuất

| Việc | Người làm | Đầu ra | Kết quả |
| --- | --- | --- | --- |
| Chạy `python scripts/audit_report.py ket-qua/audit_log_r1.csv --schedule ket-qua/schedule.csv --out ket-qua/audit_report_r1.json` | DUNG | `audit_report_r1.json` | `<>` |
| Viết `member_report_v0.md`: bảng mã lỗi × tác giả, bảng lỗi bỏ lọt × người kiểm | DUNG | `member_report_v0.md` | `<>` |
| Mỗi người chọn một điểm yếu có số, một hành động đo được, chốt chỉ số vòng 1 và mục tiêu vòng 2, viết theo khuôn phản hồi nghề nghiệp, không xếp hạng | Từng người | xem bảng dưới | `<>` |
| Viết ≥ 3 đề xuất `ĐX-01…` vào `cr_form.csv` (Rule ID, frame/hộp bằng chứng, số liệu audit), gửi coach duyệt | DAI | `cr_form.csv` | `<số đề xuất, số da_duyet>` |
| Tạo `guideline_v1.md`, chỉ áp dụng đề xuất `da_duyet`, changelog ghi mã ĐX | DAI | `guideline_v1.md` | `<>` |

| Người | Điểm yếu (có số) | Hành động đo được | Chỉ số vòng 1 | Mục tiêu vòng 2 |
| --- | --- | --- | --- | --- |
| DAI | `<>` | `<>` | `<>` | `<>` |
| HUYEN | `<>` | `<>` | `<>` | `<>` |
| DUNG | `<>` | `<>` | `<>` | `<>` |
| HIEU | `<>` | `<>` | `<>` | `<>` |

### 16:25–16:30 · Đơn đổi yêu cầu

1. Coach công bố đơn: `<A hoặc B>`. DAI cập nhật guideline v1 và changelog theo `<ĐX-xx>`.
2. HUYEN sửa luật tương ứng: `<...>`. Nếu đơn A: đổi phạm vi 30 m và dung sai ±5% (Car, Truck, Bus), ±10% (Pedestrian, Cyclist) trong `size_range`.
3. Kiểm lại `schedule_r2.csv` đã tạo lúc 14:00: `<không đổi / ghi thay đổi>`.

### T6 · 16:30–17:10 · Vòng 2 với cổng QC

Làm như T3 theo guideline v1 và `schedule_r2.csv`, khoảng 13 phút mỗi lượt. Trước khi chuyền, mỗi lượt qua cổng QC:

1. Lưu trên CVAT, xuất bản nháp vào `local/`, ví dụ `local/gate_L1_T.csv`.
2. Chạy `python ket-qua/checks.py local/gate_L1_T.csv --data-vf data`.
3. Sửa hết cờ, hoặc ghi lý do giữ lại (ví dụ "vật thưa điểm, bị che 70%").
4. Xuất snapshot chính thức `ket-qua/snapshots/r2_L1_T.csv` (bản giao đi).

Audit vòng 2 ghi vào bảng chung với `round = 2` và cột `co_bi_script_co` (co/khong). Cuối T6, DUNG xuất `audit_log_r2.csv`, HUYEN đo lại:

```sh
python scripts/script_eval.py ket-qua/checks.py ket-qua/audit_log_r2.csv --snapshots ket-qua/snapshots --schedule ket-qua/schedule_r2.csv --data-vf data --round 2 --flags-out ket-qua/flags_eval_r2.csv --out ket-qua/script_eval_r2.json
```

Mỗi người đo lại chỉ số cá nhân trên cùng định nghĩa và đơn vị đã chốt ở T5.

Bảng cổng QC (điền sau mỗi lượt T của vòng 2):

| Phần | Số cờ ban đầu | Số cờ đã xử lý | Số cờ giữ lại | Lý do giữ |
| --- | --- | --- | --- | --- |
| L1 | `<>` | `<>` | `<>` | `<>` |
| L2 | `<>` | `<>` | `<>` | `<>` |
| L3 | `<>` | `<>` | `<>` | `<>` |
| L4 | `<>` | `<>` | `<>` | `<>` |

### T7 · 17:10–17:20 · Phiếu QC 5

1. HIEU khóa bộ `r2_L1..L4_K2.csv`, commit hồ sơ, ghi mã commit: `<mã commit>`.
2. HIEU bốc mẫu 60 hộp trong 50 m, 15 hộp mỗi phần việc, ghi seed `<SEED mẫu>`. Hạn ngạch: ≥ 6 hộp ở frame bẫy coach chỉ định, ≥ 1 Truck hoặc Bus nếu có, có hộp ở dải 30–50 m nếu có. Thiếu thì bốc thêm.
3. Kiểm song song, không ai kiểm mẫu phần mình làm tác giả, ghi `qc5.csv` (mỗi hộp một lần, theo mức lỗi cao nhất):

| Người kiểm | Phần kiểm | Số hộp | Số lỗi chính |
| --- | --- | --- | --- |
| DAI | L4 | 15 | `<>` |
| HUYEN | L1 | 15 | `<>` |
| DUNG | L2 | 15 | `<>` |
| HIEU | L3 | 15 | `<>` |

4. Quét E5: mỗi người quét 1 frame của cùng phần vừa kiểm, ưu tiên frame thưa hộp, ghi `qc5-frames.csv`.
5. HIEU mở `docs/qc5.html`, nhập tổng, tính quyết định, lưu `decision.md` hoặc `qc5.pdf` và ký. Chạy `python -m labkit --checkpoint qc`.

Luật quyết định, áp theo thứ tự:

1. Có lỗi nặng trong mẫu, hoặc E5 nặng (≤ 30 m) đã xác minh → **Rework**.
2. Số liệu mâu thuẫn, dòng ngoài phạm vi hoặc thiếu thông tin → **Hold**.
3. Thiếu hạn ngạch mẫu → **Hold**.
4. Lỗi chính > 5% số hộp đã kiểm (4/60 trở lên) → **Rework**.
5. Quét chưa đủ hoặc còn ca chờ phân xử → **Hold**.
6. Còn lại → **Release**.

Quyết định QC 5: `<Release / Hold / Rework>` (lỗi chính `<x>/60`). Kết quả `labkit --checkpoint qc`: `<>`.

### T8 · 17:20–17:35 · Mở gold

| Việc | Người làm | Đầu ra | Kết quả |
| --- | --- | --- | --- |
| Chép số gold: F1 theo lớp, số ca ngược đầu, sai đáy, sai kích thước | DAI | `gold_report.md` | `<>` |
| Đếm số lần bắt thật / gây thêm / bỏ lọt của các cặp T→K1, K1→K2 | DUNG | số liệu trong `member_report_v1.md` | `<>` |
| Đối chiếu lỗi gold với luật script: luật nào lẽ ra phải bắt được | HUYEN | mục trong `gold_report.md` | `<>` |
| Viết 3 nhận xét có số: lỗi sót sau v1, một thao tác kiểm gây thêm lỗi và cách phòng, một chỗ pre-label sai cả nhóm không sửa | HIEU | `gold_report.md` | `<>` |
| Hoàn tất `member_report_v1.md`: thêm cột "Kết quả vòng 2", mức đạt mục tiêu từng người, 3 kết luận có số | DUNG | `member_report_v1.md` | `<>` |

### T9 · 17:35–18:00 · Trình bày và exit ticket

| Slide | Nội dung | Người làm |
| --- | --- | --- |
| 1 | Gói frame và pre-label: giữ / sửa / xóa / thêm trên một phần việc (`prelabel.py cost`) | DAI |
| 2 | Dây chuyền và phân vai, sơ đồ lượt chuyền | DUNG |
| 3 | Điểm yếu → hành động → số trước/sau vòng 2 | DUNG |
| 4 | Script: luật nào bắt tốt nhất, recall/precision | HUYEN |
| 5 | Quyết định lô và một bài học từ gold | HIEU |

`present.pdf` chỉ dùng bảng, biểu đồ, sơ đồ; không chèn ảnh camera, ảnh CVAT hay ảnh BEV. Cuối buổi mỗi người làm exit ticket 3 câu.

## 7. Thay đổi trong buổi

- Pre-label dùng chung `best_config.json`: của `<bí danh>` (Day 14), chép vào `ket-qua/tools/best_config.json`.
- Đơn đổi yêu cầu lúc 16:25: `<A hoặc B>`; thay đổi guideline v1 theo `<ĐX-xx>`; luật script đã sửa: `<...>`.
- Thay đổi khác lịch T/K1/K2 (nếu có): `<ghi rõ ai, lượt nào, lý do>`.

## 8. Hồ sơ cần có trong `ket-qua/` và trước khi commit

| Mốc | Tệp | Người chịu trách nhiệm |
| --- | --- | --- |
| Vòng 1 | `session.md`, `schedule.csv`, `guideline_v0.md`, `audit_log_r1.csv` | DAI, HUYEN, DUNG |
| Vòng 1 | `snapshots/r0_L<n>.csv`, `r1_L<n>_T/K1/K2.csv` (16 tệp) | Người làm từng lượt |
| QC 5 | `schedule_r2.csv`, `guideline_v1.md`, `audit_log_r2.csv` | HUYEN, DAI, DUNG |
| QC 5 | `snapshots/r2_L<n>_T/K1/K2.csv` (12 tệp) | Người làm từng lượt |
| QC 5 | `qc5.csv`, `qc5-frames.csv`, `decision.md` hoặc `qc5.pdf` | HIEU |
| Cuối buổi | `TEAM.md`, `checks.py`, `script_report.md`, `cr_form.csv` | DAI, HUYEN |
| Cuối buổi | `member_report_v0.md`, `member_report_v1.md`, `gold_report.md`, `present.pdf` | DUNG, DAI, HUYEN |

```sh
python -m labkit --checkpoint submit
git add -- ket-qua/
git diff --cached --name-only
```

- [ ] `labkit` báo đủ cấu trúc hồ sơ.
- [ ] Danh sách tệp chờ commit không có BIN/PCD, ảnh camera, ảnh BEV (`ket-qua/bev/`), Data-VF hay file gold.
- [ ] Hồ sơ chỉ ghi bí danh, không có họ tên đầy đủ, MSSV hay mật khẩu CVAT.
- [ ] Mở fork bằng cửa sổ ẩn danh, đọc được hồ sơ.