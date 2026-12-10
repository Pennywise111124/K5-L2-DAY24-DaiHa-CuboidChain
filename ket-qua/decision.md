# Phiếu QC 5 · Nhóm DaiHa · Quyết định lô

- Lô: L1–L4, 24 frame, khóa bộ `r2_L1..L4_K2.csv` (215 hộp: 53 + 47 + 61 + 54). SHA256 16 ký tự đầu của 4 tệp ghép theo thứ tự: `471aece0f2d55fd6`. Mã commit: `<điền sau khi commit>`.
- Guideline: `guideline_v1.md` (ĐX-01…04 đang `cho_duyet`, nên phần kiểm áp theo câu chữ v0 và bảng mã lỗi).
- Người kiểm: AI (Claude) kiểm camera trên máy HUYEN; coach cho phép dùng AI. Không ai kiểm mẫu phần việc mình làm, vì không thành viên nào thao tác lượt T.

## Mẫu cuboid (`qc5.csv`)

- Bốc ngẫu nhiên 15 hộp trong 50 m mỗi phần, seed `2412` (`local/sample_qc5.py`). Tổng 60 hộp.
- Hạn ngạch: Truck/Bus 1 hộp (#5735 L4); dải 30–50 m 19 hộp; frame bẫy do coach chỉ định: **chưa nhận danh sách**, nên chưa kiểm được hạn ngạch ≥ 6 hộp.
- Kết quả: lỗi nặng 0/60; lỗi chính 2/60 (3,3%): s01f12 #5453 E6, s03f08 #5626 E4; lỗi nhẹ 0/60; chờ phân xử 2 (s05f07 #5591, s01f51 #5682).

## Quét frame (`qc5-frames.csv`)

Mỗi phần quét 1 frame thưa hộp trên đủ 7 camera, mọi hộp vẽ chồng lên ảnh. Có 4/4 frame tìm thấy vật thiếu (E5):

| Phần | Frame | Vật thiếu | Khoảng cách ước | Mức |
| --- | --- | --- | --- | --- |
| L1 | s04f43 | người đi xe máy | ~12 m | nặng |
| L2 | s04f50 | người đi xe máy | ~18 m | nặng |
| L3 | s01f15 | xe buýt | ~28 m | nặng |
| L4 | s03f27 | xe buýt | ~30 m | nặng hoặc chính (cần đo LiDAR) |

Ngoài ra, audit vòng 2 đã ghi 1 E5 nặng: người đi bộ thứ hai ở s02f37, cách khoảng 16 m.

## Quyết định: **Rework**

Áp luật theo thứ tự. Luật 1 kích hoạt: có E5 nặng (≤ 30 m) đã xác minh, ít nhất 3 ca (L1, L2, L3) cộng 1 ca trong audit. Các luật sau không xét tiếp. Để tham khảo: lỗi chính trong mẫu là 2/60 (3,3%), dưới ngưỡng 5%; còn hạn ngạch frame bẫy chưa đủ thông tin.

## Việc cần làm khi rework

1. Thêm hộp cho 4 vật thiếu ở trên và người đi bộ ở s02f37; sửa #5626 (Cyclist), #5698 (Pedestrian), #5669 (Truck).
2. Quét E5 toàn bộ 24 frame theo cùng cách. PointPillars bỏ sót có hệ thống xe máy và xe buýt, trong khi hộp ma trên hàng cây đã được xử lý.
3. Nhận danh sách frame bẫy từ coach rồi bốc thêm mẫu cho đủ hạn ngạch.

Ký: HUYEN (thay QA lead HIEU, vì HIEU không tham gia QC5) · 10/12/2026
