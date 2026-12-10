# Gold report · Nhóm DaiHa

Nguồn: bảng so gold Coach chiếu ở T8, chấm trên bộ `r2_L1..L4_K2.csv` (mốc commit QC 5: `<mã commit>`). Nhóm không dùng gold ngoài buổi.

## F1 theo lớp (cặp đúng lớp, BEV-IoU ≥ 0,50)

| Lớp | Hộp gold | TP | FP | FN | F1 |
| --- | --- | --- | --- | --- | --- |
| Car | | | | | |
| Truck | | | | | |
| Bus | | | | | |
| Pedestrian | | | | | |
| Cyclist | | | | | |
| Trung bình theo số hộp gold | | | | | |

## Hình học

| Chỉ số | Giá trị | Ngưỡng rubric |
| --- | --- | --- |
| Ca ngược đầu (> 90°) | | 0 ca = 4 điểm |
| Sai đáy trung bình (m) | | ≤ 0,20 |
| Sai kích thước trung bình (%) | | ≤ 15% |
| Cặp E7 (BEV-IoU 0,50–0,70) | | |

## Chuyển tiếp theo lượt (DUNG)

| Cặp | Bắt thật | Gây thêm | Bỏ lọt |
| --- | --- | --- | --- |
| T → K1 | | | |
| K1 → K2 | | | |

## Đối chiếu với luật script (HUYEN)

| Lỗi gold | Số ca | Luật lẽ ra bắt | Có cờ ở `_T`/`_K1` không |
| --- | --- | --- | --- |

## Ba nhận xét có số (HIEU)

1. Lỗi còn sót sau guideline v1:
2. Một thao tác kiểm gây thêm lỗi và cách phòng:
3. Một chỗ pre-label sai mà cả nhóm không sửa:
