# CP3 · Kiểm tra sequence 01–04

Sáu luật có sẵn dùng ngưỡng trong [thresholds.yaml](thresholds.yaml). Số cờ theo sequence lần lượt là **2, 0, 4, 2**. AI đã xem 11 lượt ảnh thực hành lưu trong CVAT local. Khi đối chiếu, AI chiếu cuboid từ nhãn và calibration lên ảnh bằng day27_geometry.py, kết hợp số đo LiDAR. Nhật ký ghi reviewer AI. Tổng precision trên các cờ đã kiểm là **8/8**; kết quả này chưa đo recall.

| Luật | Sequence có cờ | Cờ báo | Đã xem | Đúng | Sai | Precision (đúng/đã xem) |
|---|---|---:|---:|---:|---:|---|
| calib_step | 01 | 1 | 1 | 1 | 0 | 1/1 |
| moving_only | 03 | 1 | 1 | 1 | 0 | 1/1 |
| size_plausible | 04 | 1 | 1 | 1 | 0 | 1/1 |
| size_drift (gồm yaw_flip) | 01, 03 | 2 | 2 | 2 | 0 | 2/2 |
| implied_speed | 03 | 2 | 2 | 2 | 0 | 2/2 |
| no_support | 04 | 1 | 1 | 1 | 0 | 1/1 |

## Phân biệt calibration và đồng bộ

Các số dưới đây là trung vị độ lệch tâm hình chiếu cuboid so với detection 2D mô phỏng, gộp theo nhóm xe trong khoảng frame xét. Nhóm có thể tính lại bằng `load_context` trong `scripts/fusion_checks_l2.py`, lọc `residuals` theo camera, frame và `moving`.

| Sequence | Camera | Frame | Xe đỗ (px) | Xe chạy (px) | Dấu hiệu cần xác minh |
|---|---|---|---:|---:|---|
| 01 | cam03 | 8–19 | 18,71 | 20,53 | Cả hai nhóm cùng lệch, phù hợp với giả thuyết calibration. |
| 03 | cam05 | 0–9 | 1,93 | 12,48 | Xe chạy lệch nhiều hơn xe đỗ, phù hợp với giả thuyết đồng bộ. Luật tính chênh lệch từng frame rồi lấy trung vị, thu được 9,7 px. |

**Ngay trước và sau frame 8 của sequence 01, cam03.** Từ frame 7 sang 8, độ lệch tâm so với detection 2D mô phỏng tăng từ 0,79 lên 15,79 px ở track 2 (xe đỗ) và từ 3,03 lên 23,64 px ở track 7 (xe chạy). Cả hai đều vượt mốc tham chiếu 8,73 px tại frame 8. Khi xem CVAT, đối chiếu đường viền hộp với thân xe ở hai frame này.

**Sequence 02 có 0 cờ.** Trên 20 frame, trung vị xe đỗ/xe chạy lần lượt là 1,70/2,31 px (cam01), 1,60/3,06 px (cam03) và 2,07/2,50 px (cam05). Giữ ngưỡng CP2 ở lần chạy này. Các trung vị nhỏ và kết quả 0 cờ chưa đủ để kết luận toàn bộ sequence sạch.

## Đối chiếu các cờ theo track trước khi mở CVAT

Các số dưới đây được tính lại từ `labels.json` và point cloud. Nhóm dùng chúng để tìm đúng đối tượng trong CVAT.

| Sequence và track | Số đo cần đối chiếu |
|---|---|
| 01 · track 3 | Từ frame 9 sang 10, chiều dài hộp tăng từ 4,35 lên 5,44 m. Số điểm trong hộp sau lọc mặt đường lần lượt là 358 và 352. |
| 03 · track 2 | Từ frame 5 sang 6, yaw đổi từ −180° thành 0°. Tâm hộp dịch khoảng 0,11 m trên mặt phẳng XY. |
| 03 · track 4 và 6 | Từ frame 11 sang 12, tọa độ X của track 4 đổi từ 23,03 thành 31,48 m; track 6 đổi từ 31,54 thành 23,09 m. Hai bước nhảy ngược chiều trong cùng 0,1 s là lý do kiểm tra đổi ID. |
| 04 · track 5 | Tại frame 0, hộp dài 9,50 m, vượt giới hạn 6 m của lớp Car. Hộp chứa 378 điểm sau lọc mặt đường. Cần xem hình dạng xe để xác định cờ đúng hay sai. |
| 04 · track 90 | Từ frame 4 đến 11, cả 8 frame đều có 0 điểm trong hộp sau lọc mặt đường. Khi xem, kiểm tra vật thể, che khuất và vùng nhìn. |

## Các lượt đã xem để xác minh tám cờ

Chi tiết quan sát theo từng lượt có trong [audit_log.csv](audit_log.csv).

| Sequence | Cờ | Frame nên mở | Camera | Track | Câu hỏi cần trả lời |
|---|---|---|---|---|---|
| 01 | calib_step | [7](http://localhost:8080/tasks/97/jobs/100?frame=7) và [8](http://localhost:8080/tasks/97/jobs/100?frame=8) | cam03 | 2, so với 7 | Qua frame 8, đường viền xe đỗ và xe chạy có cùng bắt đầu lệch khỏi thân xe? |
| 01 | size_drift | [9](http://localhost:8080/tasks/97/jobs/100?frame=9) và [10](http://localhost:8080/tasks/97/jobs/100?frame=10) | cam01 | 3 | Hộp dài thêm 25% có còn ôm cụm điểm của cùng một xe? |
| 03 | moving_only | [0](http://localhost:8080/tasks/99/jobs/102?frame=0) | cam05 | 7, so với 1 | Hộp xe chạy lệch trong khi hộp xe đỗ vẫn khớp? |
| 03 | yaw_flip | [5](http://localhost:8080/tasks/99/jobs/102?frame=5) và [6](http://localhost:8080/tasks/99/jobs/102?frame=6) | cam01 | 2 | Đối chiếu hướng trục hộp với đầu xe. Hướng nào đổi qua hai frame? |
| 03 | implied_speed, hai cờ | [11](http://localhost:8080/tasks/99/jobs/102?frame=11) và [12](http://localhost:8080/tasks/99/jobs/102?frame=12) | cam01 | 4 và 6 | Theo dõi từng ID qua hai frame. Hai ID có đổi chỗ giữa hai xe? Ghi kết quả riêng cho mỗi cờ. |
| 04 | size_plausible | [0](http://localhost:8080/tasks/100/jobs/103?frame=0) | cam01 | 5 | Hộp dài 9,50 m có phù hợp với xe và cụm điểm thực tế? |
| 04 | no_support | [4](http://localhost:8080/tasks/100/jobs/103?frame=4) | cam01 + khung 3D | 90 | Kiểm tra điểm trong hộp và vùng nhìn của camera. Nếu ảnh không bao phủ hộp, ghi rõ giới hạn quan sát. |

Đã dùng 11/30 lượt (sequence 01, 02, 03, 04 lần lượt là 4, 0, 5, 2). Hai cờ đổi ID dùng chung hai lượt. Mỗi track chính dùng tối đa 2 lượt. Còn 19 lượt cho cả nhóm.
