# Báo cáo điểm yếu v1 · Nhóm DaiHa

Nguồn: `audit_log_r1.csv` (33 dòng: 29 ở lượt 2, 4 ở lượt 3; nguồn lỗi PL 32/33, T 1/33), `script_eval_r1.json`, `prelabel.py cost` trên `r0` → `r1_K2`.

**Khác kế hoạch (xem `session.md`).** Vòng 1 không chạy theo lịch chuyền 4 người. Cả 4 task CVAT nằm trên máy HUYEN. Lượt T là autofix đáy z cộng AI (Claude) kiểm camera, HUYEN chạy lệnh. K1 và K2 do AI kiểm, HUYEN áp vào CVAT. DAI, DUNG, HIEU không thao tác trên task nào ở vòng 1, nên báo cáo không có số đo cá nhân cho ba bạn. Cột `tac_gia`, `nguoi_kiem` trong audit ghi người hoặc công cụ thực sự làm (HUYEN, HUYEN+AI, AI), không ghi theo lịch.

## Bảng 1 · Mã lỗi × người làm lượt T (lỗi phát hiện sau lượt T)

| Phần | Người làm T | E1 | E4 | E5 | E6 | Tổng | Hộp `_T` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| L1 | HUYEN+AI | 0 | 0 | 0 | 2 | 2 | 57 |
| L2 | HUYEN (chỉ autofix) | 0 | 0 | 0 | 25 | 25 | 76 |
| L3 | HUYEN+AI | 2 | 2 | 0 | 0 | 4 | 62 |
| L4 | HUYEN+AI | 0 | 1 | 1 | 0 | 2 | 55 |

Trong 33 lỗi, 32 lỗi có nguồn là pre-label mà lượt T chưa sửa (PL). 1 lỗi do chính lượt T gây ra: s03f08 #5612 bị xoay ngược khi hộp đang đúng.

## Bảng 2 · Lỗi bị bỏ lọt × người kiểm (K1 bỏ, K2 mới bắt)

| Người kiểm K1 thực tế | E6 bỏ lọt | Gây thêm |
| --- | --- | --- |
| AI (L1) | 2 (s02f52 #5551, #5552: Pedestrian ma trong công viên) | 0 |
| AI (L2) | 2 (s01f12 #5454 hộp ma; #5483 xe đạp đỗ, chờ phân xử) | 0 |
| AI (L3, L4) | 0 | 0 |

`audit_report_r1.json` ghi bỏ lọt cho DUNG và HUYEN vì công cụ lấy tên K1 từ `schedule.csv`. Thực tế cả hai lượt đó đều do AI kiểm.

## Chi phí sửa pre-label (r0 → r1_K2)

| Phần | Pre-label | Cuối | Giữ | Sửa | Xóa | Thêm | Chi phí sửa | Tiết kiệm so với vẽ lại |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L1 | 72 | 55 | 44 | 10 | 18 | 1 | 11,4 | 79,3% |
| L2 | 76 | 52 | 45 | 7 | 24 | 0 | 10,7 | 79,4% |
| L3 | 78 | 62 | 54 | 7 | 17 | 1 | 9,6 | 84,5% |
| L4 | 76 | 55 | 44 | 10 | 22 | 1 | 12,6 | 77,1% |

Xóa chiếm 81/302 hộp pre-label (26,8%). Hầu hết là hộp ma trên hàng cây, bồn hoa, cột biển và xe đạp đỗ.

## Mỗi người một điểm yếu, một hành động

| Thành viên | Điểm yếu (có số) | Hành động đo được ở vòng 2 | Chỉ số kiểm tra |
| --- | --- | --- | --- |
| HUYEN (L2, lượt T) | Xuất `r1_L2_T` khi mới chạy autofix: 25/76 hộp còn lỗi E6 ở L2 (32,9%) | Chạy `checks.py` (có R_VEGETATION) và kiểm camera mọi cờ E6 trước khi xuất `_T` | E6 nguồn PL còn trong `r2_L2_T` / số hộp: 25/76 → mục tiêu ≤ 5/76 |
| AI (lượt T, L3) | 1/62 hộp bị xoay sai khi đọc đèn trên ảnh ghép nhỏ (s03f08 #5612) | Xoay hộp chỉ khi thấy rõ đèn hậu đỏ/biển số trên ảnh cắt cỡ thật, ghi camera vào `ghi_chu` | Ca E1 do lượt T gây ra: 1 → 0 |
| DAI | Không có số đo vòng 1 (không thao tác task) | Làm ít nhất một lượt kiểm ở vòng 2 | Chưa có cơ sở so sánh |
| DUNG | Không có số đo vòng 1 | Như trên | Chưa có cơ sở so sánh |
| HIEU | Không có số đo vòng 1 | Như trên | Chưa có cơ sở so sánh |

## Lỗi lặp lại cả nhóm → đề xuất đổi quy tắc đã gửi

| Mã lỗi | Số lần | Quy tắc gây ra | Mã đề xuất |
| --- | --- | --- | --- |
| E6 hộp ma trên thực vật/cột | 27 dòng audit + 51 hộp xóa ở lượt T | R-DAIHA-02 (≥ 5 điểm là vẽ) | ĐX-01 |
| E4 xe tải/bán tải gán Car | 3 (s05f07 #5592, s05f01 #5735, s03f08 #5621) | R-DAIHA-05 | ĐX-02 |
| E1 ngược đầu | 5 (1 do lượt T, 4 từ pre-label) | R-DAIHA-03 | ĐX-03 |
| E6 xe đạp đỗ không người | 4 (#5466, #5609, #5696, #5483) | chưa có quy tắc | ĐX-04 |

## Lưu ý

Báo cáo này là phản hồi nghề nghiệp, không dùng để xếp hạng. Các chỉ số được chốt trước vòng 2, và vòng 2 sẽ đo lại theo cùng định nghĩa, cùng mẫu số.

## Kết quả vòng 2

Nguồn: `audit_log_r2.csv` (4 dòng, đều là lỗi còn tồn mà AI không sửa được: 3 E4, 1 E5), cổng QC vòng 2 (`session.md`), `qc5.csv`. Định nghĩa và mẫu số giữ như v0. Mức đạt = (vòng 2 − vòng 1) / (mục tiêu − vòng 1), giới hạn 0–1.

| Thành viên | Chỉ số vòng 1 | Mục tiêu | Kết quả vòng 2 | Mức đạt |
| --- | --- | --- | --- | --- |
| HUYEN | E6 nguồn PL còn sau lượt T ở L2: 25/76 hộp | ≤ 5/76 | 0/47 hộp theo audit r2 (cổng QC đã xóa 5 hộp trước khi xuất `r2_L2_T`); QC5 tìm thêm 1 hộp sót (#5453) | 100% theo audit (1/47 nếu tính ca QC5 vẫn đạt) |
| AI (lượt T) | E1 do lượt T gây ra: 1 | 0 | 0 (vòng 2 không xoay hộp nào) | không tính vào điểm nhóm |
| DAI | không có số | — | không có số | 0% |
| DUNG | không có số | — | không có số | 0% |
| HIEU | không có số | — | không có số | 0% |

Theo RUBRIC, trung bình mức đạt của 4 thành viên là (100% + 0 + 0 + 0) / 4 = 25%. Cách tính này áp đúng quy tắc "thiếu số liệu so sánh thì tính 0".

Giới hạn của số đo: K1 và K2 vòng 2 (AI) không mở lại từng hộp mà dựa trên cổng QC trước lượt T, nên số 0/47 của L2 là cận dưới. QC5 vẫn tìm thấy 1 hộp ma ở L2.

## Kết luận có số

1. Pre-label có 78/302 hộp ma (25,8%), phần lớn trên hàng cây, bồn hoa và cột. Đến cuối vòng 2 đã xóa 87 hộp. QC5 còn tìm thấy 1/60 hộp ma (1,7%).
2. Bỏ sót mới là vấn đề lớn nhất: quét 4 frame thì cả 4 frame đều thiếu vật trong khoảng 30 m (2 xe máy, 2 xe buýt), dẫn đến quyết định Rework. Cả hai vòng đều không có lượt nào quét E5 có hệ thống trước QC5.
3. Script: luật mới R_VEGETATION nâng recall E6 vòng 1 từ 2/27 lên 18/27. Ở vòng 2, recall là 0/3, vì cả 3 dòng audit đều là E4 và không có luật nào cho E4.
