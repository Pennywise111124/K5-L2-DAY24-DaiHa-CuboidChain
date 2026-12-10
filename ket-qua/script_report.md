# Script report · Nhóm DaiHa

`ket-qua/checks.py` có 8 luật: R_DAY (E2), R_SIZE (E3), R_PTS (E6) từ starter; R_OVERLAP (E6), R_AXIS (E1), R_FLIP (E1), R_GROUND_GHOST (E6) theo phân công ở plan; R_VEGETATION (E6) thêm sau vòng 1. Code của 5 luật mới do AI (Claude) viết, HUYEN chạy và duyệt (coach cho phép dùng AI). DAI, DUNG, HIEU không viết luật.
Đo bằng `scripts/script_eval.py` trên snapshot `_T` (dòng lượt 2) và `_K1` (dòng lượt 3), không đo trên `_K2`.
`null` = mẫu số bằng 0: recall null khi không có dòng audit đối chiếu được, precision null khi luật không có cờ.
Precision là cận dưới vì người kiểm cũng bỏ sót.

## Vòng 1

Snapshot đã chạy: `r1_L1_K1.csv`, `r1_L1_T.csv`, `r1_L2_K1.csv`, `r1_L2_T.csv`, `r1_L3_K1.csv`, `r1_L3_T.csv`, `r1_L4_K1.csv`, `r1_L4_T.csv`. Dòng audit đối chiếu được: 32; ngoài mẫu (E5 hoặc ID không có trong snapshot): E5: 1.

Tổng: recall 0.62 (20/32), precision tối thiểu 0.11 (20/177).

### Theo mã lỗi

| Mã | Audit | Cờ | Khớp | Recall | Precision tối thiểu |
| --- | --- | --- | --- | --- | --- |
| E1 | 2 | 51 | 2 | 1.00 (2/2) | 0.04 (2/51) |
| E2 | 0 | 52 | 0 | null (0/0) | 0.00 (0/52) |
| E3 | 0 | 4 | 0 | null (0/0) | 0.00 (0/4) |
| E4 | 3 | 0 | 0 | 0.00 (0/3) | null (0/0) |
| E6 | 27 | 70 | 18 | 0.67 (18/27) | 0.26 (18/70) |

### Theo luật

| Luật | Số cờ | Khớp audit | Precision tối thiểu |
| --- | --- | --- | --- |
| R_AXIS | 45 | 0 | 0.00 (0/45) |
| R_DAY | 52 | 0 | 0.00 (0/52) |
| R_FLIP | 6 | 2 | 0.33 (2/6) |
| R_GROUND_GHOST | 17 | 2 | 0.12 (2/17) |
| R_SIZE | 4 | 0 | 0.00 (0/4) |
| R_VEGETATION | 57 | 17 | 0.30 (17/57) |

### Ví dụ (xác nhận bằng `bev_viz.py` trước khi giữ)

Cờ đúng (khop_audit=1): r1_L1_K1.csv s02f52 #5551 E6 R_GROUND_GHOST; r1_L1_K1.csv s02f52 #5551 E6 R_VEGETATION; r1_L2_K1.csv s01f12 #5454 E6 R_VEGETATION.

Cờ chưa khớp audit, cần mở BEV để phân loại cờ nhầm / lỗi người bỏ sót: r1_L1_K1.csv s01f08 #5526 E2 R_DAY; r1_L1_K1.csv s01f08 #5530 E1 R_AXIS; r1_L1_K1.csv s01f08 #5530 E6 R_VEGETATION; r1_L1_K1.csv s01f08 #5534 E6 R_VEGETATION; r1_L1_K1.csv s02f00 #5540 E1 R_AXIS.

## Vòng 2

Snapshot đã chạy: `r2_L1_K1.csv`, `r2_L1_T.csv`, `r2_L2_K1.csv`, `r2_L2_T.csv`, `r2_L3_K1.csv`, `r2_L3_T.csv`, `r2_L4_K1.csv`, `r2_L4_T.csv`. Dòng audit đối chiếu được: 3; ngoài mẫu (E5 hoặc ID không có trong snapshot): E5: 1.

Tổng: recall 0.00 (0/3), precision tối thiểu 0.00 (0/104).

### Theo mã lỗi

| Mã | Audit | Cờ | Khớp | Recall | Precision tối thiểu |
| --- | --- | --- | --- | --- | --- |
| E1 | 0 | 36 | 0 | null (0/0) | 0.00 (0/36) |
| E2 | 0 | 32 | 0 | null (0/0) | 0.00 (0/32) |
| E3 | 0 | 4 | 0 | null (0/0) | 0.00 (0/4) |
| E4 | 3 | 0 | 0 | 0.00 (0/3) | null (0/0) |
| E6 | 0 | 32 | 0 | null (0/0) | 0.00 (0/32) |

### Theo luật

| Luật | Số cờ | Khớp audit | Precision tối thiểu |
| --- | --- | --- | --- |
| R_AXIS | 34 | 0 | 0.00 (0/34) |
| R_DAY | 32 | 0 | 0.00 (0/32) |
| R_FLIP | 2 | 0 | 0.00 (0/2) |
| R_GROUND_GHOST | 6 | 0 | 0.00 (0/6) |
| R_SIZE | 4 | 0 | 0.00 (0/4) |
| R_VEGETATION | 26 | 0 | 0.00 (0/26) |

### Ví dụ (xác nhận bằng `bev_viz.py` trước khi giữ)

Cờ đúng (khop_audit=1): không có.

Cờ chưa khớp audit, cần mở BEV để phân loại cờ nhầm / lỗi người bỏ sót: r2_L1_K1.csv s01f08 #5526 E2 R_DAY; r2_L1_K1.csv s01f08 #5530 E1 R_AXIS; r2_L1_K1.csv s01f08 #5530 E6 R_VEGETATION; r2_L1_K1.csv s02f00 #5540 E1 R_AXIS; r2_L1_K1.csv s02f52 #5554 E1 R_AXIS.

## Nhận xét

- Vòng 1, trước khi có R_VEGETATION: 7 luật chỉ khớp 4/32 dòng audit (recall 0,125). E6 trên hàng cây chỉ bắt được 2/27, vì hàng cây có nhiều điểm (R_PTS cần < 5 điểm) và không nằm sát đất.
- R_VEGETATION: ngưỡng chọn trên 78 hộp ma / 224 hộp thật đã kiểm camera ở vòng 1, nên là **số đo trong mẫu**. Trên tập đó: 51/78 hộp ma bị cờ (recall 0,65), 51/72 cờ đúng (precision 0,71). Trong `script_eval` vòng 1: 17/57 cờ khớp audit (0,298 cận dưới).
- Vòng 2: recall 0/3 (`null` không xảy ra vì mẫu số là 3). Cả 3 dòng đối chiếu được đều là E4 (sai lớp), không luật nào nhắm tới E4. Dòng E5 nằm ngoài mẫu vì không có hộp. Precision tối thiểu 0/104: các cờ vòng 2 rơi vào hộp đã kiểm camera và giữ lại (xe sau hàng cây, xe bị che). Cổng QC đã dùng chính các cờ này để xóa 9 hộp trước khi xuất `r2_*_T`.
- Precision tối thiểu thấp ở R_DAY và R_AXIS ở cả hai vòng. Lý do: hộp ma bị xóa ngay ở lượt T nên không có dòng audit, còn cờ còn lại rơi vào xe thật nằm sau hàng cây. Đây là cận dưới.
- Không luật nào phát hiện được vật thiếu (E5). QC5 tìm thấy 4 ca, xem `decision.md`.

## Ca tự tạo (ngoài số đo)

`python ket-qua/rule_demo.py` dựng 5 ca điểm tổng hợp: hộp đúng (đối chứng, 0 cờ), hộp trùng lệch 0,4 m (R_OVERLAP cờ hộp ít điểm), hộp xoay 45° so với cụm điểm (R_AXIS), xe giữa ngược 180° so với 2 xe cạnh (R_FLIP), hộp đặt trên mặt đường trống (R_GROUND_GHOST). Kết quả: 5/5 ca đạt. R_VEGETATION không có ca tự tạo: nó được minh họa bằng ca thật, ví dụ s05f29 #5513 (bụi cây cách 9 m, 0 điểm ngoài đầu hộp nhưng trung vị cường độ cao).

## Điều chỉnh khi thiết kế luật

- R_AXIS lấy cụm điểm trong vòng tròn 0,45·l quanh tâm thay vì trong hộp: nếu lấy trong hộp, hộp xoay sai cắt cụm theo chính hướng của nó và PCA không thấy lệch (ca 45° trượt). Bỏ điểm thấp hơn 0,3 m trên mặt đường để mặt đường không kéo trục.
- R_OVERLAP chỉ cờ hộp ít điểm hơn trong cặp trùng, để hộp thật không bị cờ.
