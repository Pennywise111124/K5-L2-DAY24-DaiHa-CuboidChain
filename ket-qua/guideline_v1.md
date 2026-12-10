# Guideline v1 · Nhóm DaiHa · cuboid VF

Phạm vi: vật trong 50 m quanh LiDAR. Lớp: Car, Truck, Bus, Pedestrian, Cyclist. Dùng cuboid Shape. Kiểm mỗi hộp bằng 4 view (Top, Side, Front, 3D) và ảnh camera.

| Rule ID | Chủ đề | Quy tắc | Tiêu chí đo được | Mã lỗi khi vi phạm |
| --- | --- | --- | --- | --- |
| R-DAIHA-01 | Che khuất | Bật `occluded` khi phần vật bị che chiếm ≥ 20% hình chiếu (Top hoặc camera). Vẫn vẽ đủ kích thước thật, không co hộp theo phần nhìn thấy. | Tỷ lệ che ≥ 20% → `occluded=1`; kích thước vẫn trong dải Bảng 4.3 ±15% | E8, E3 |
| R-DAIHA-02 | Thưa điểm | Chỉ vẽ hộp khi có ≥ 5 điểm trong hộp, hoặc ít điểm hơn nhưng thấy rõ trên camera. Vật ≤ 30 m có ≥ 5 điểm mà không có hộp là lỗi thiếu vật. | ≥ 5 điểm hoặc thấy rõ trên camera; < 5 điểm và không thấy trên camera → xóa. **[ĐX-01]** Hộp trên/sát hàng cây, bồn hoa, cột: không thấy vật trên camera → xóa dù ≥ 5 điểm. **[ĐX-04]** Xe đạp/xe máy đỗ không người: không gán | E5, E6 |
| R-DAIHA-03 | Hướng đầu xe | Yaw chỉ về đầu xe. Xác định đầu bằng đèn trước/đèn hậu, kính lái trên camera; xe đang chạy theo chiều làn. Xe đỗ: theo đầu xe nhìn trên camera, không theo xe bên cạnh. | Lệch > 90° = ngược đầu (nặng); 30°–90° = lệch hướng (chính). **[ĐX-03]** Chỉ xoay khi thấy rõ đèn hậu đỏ/biển số sau trên ảnh cắt cỡ thật; ghi camera vào `ghi_chu` | E1 |
| R-DAIHA-04 | Đáy chạm đường | Đáy hộp đặt trên mặt đường tại vị trí bánh xe/chân người, chỉnh ở view Side. | Khoảng hở hoặc chìm đáy ≤ 0,3 m so với mặt đường ở view Side | E2 |
| R-DAIHA-05 | Ranh giới Car/Truck | Bán tải (thùng hở phía sau) và van chở hàng không cửa sổ hông dài > 5,3 m → Truck. Van chở người, SUV, MPV có dài ≤ 5,3 m → Car. | Dài > 5,3 m hoặc có thùng hàng tách rời cabin → Truck; còn lại → Car. **[ĐX-02]** Thấy cabin xe tải trên camera → Truck dù LiDAR chỉ thấy mặt trước; dài ước theo Bảng 4.3, ghi 'ước' | E4 |
| R-DAIHA-06 | Kích thước và tâm | Hộp ôm sát cụm điểm (view Top/Front), tâm trùng tâm cụm điểm. Kích thước theo Bảng 4.3. | Mỗi chiều lệch ≤ 15% so với vật; tâm lệch ≤ 0,3 m | E3, E7 |

## Bảng mã lỗi (chốt T1)

| Mã | Lỗi | Mức mặc định |
| --- | --- | --- |
| E1 | Sai hướng: > 90° ngược đầu / 30°–90° lệch hướng | nặng / chính |
| E2 | Sai đáy z > 0,3 m | chính |
| E3 | Sai kích thước > 15% hoặc ngoài Bảng 4.3 | chính |
| E4 | Sai lớp (Pedestrian ↔ Cyclist là nặng) | nặng hoặc chính |
| E5 | Thiếu vật trong 50 m | nặng nếu ≤ 30 m, còn lại chính |
| E6 | Hộp ma (ít điểm, trùng mặt đất, tường, cây, hộp trùng) | chính |
| E7 | Lệch tâm > 0,3 m | chính |
| E8 | Sai cờ che khuất | nhẹ |

Ca mơ hồ: ghi bằng chứng quan sát được vào `ghi_chu`, chuyển phân xử, không tự đổi quy tắc. Mọi thay đổi đi qua `cr_form.csv` và chỉ áp dụng khi `da_duyet`.

## Changelog v0 → v1

Chỉ áp dụng đề xuất có `trang_thai = da_duyet` trong `cr_form.csv`. Đề xuất bị từ chối thì bỏ phần **[ĐX-xx]** tương ứng ở trên và giữ câu chữ v0.

| Mã đề xuất | Rule ID | Thay đổi | Trạng thái |
| --- | --- | --- | --- |
| ĐX-01 | R-DAIHA-02 | Xóa hộp trên thực vật/cột khi camera không thấy vật, kể cả ≥ 5 điểm | cho_duyet |
| ĐX-02 | R-DAIHA-05 | Xe tải thấy cabin trên camera → Truck, dài ước theo Bảng 4.3 | cho_duyet |
| ĐX-03 | R-DAIHA-03 | Chỉ xoay khi thấy rõ đèn hậu/biển số trên ảnh cắt cỡ thật | cho_duyet |
| ĐX-04 | R-DAIHA-02 | Xe đạp/xe máy đỗ không người: không gán | cho_duyet |
| Đơn đổi yêu cầu 16:25 | | `<A hoặc B: ghi sau khi coach công bố>` | |
