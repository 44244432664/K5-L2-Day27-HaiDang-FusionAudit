# CP3 · Kiểm tra sequence 01–04

Sáu luật có sẵn dùng ngưỡng trong [thresholds.yaml](thresholds.yaml). Số cờ theo sequence lần lượt là **2, 0, 4, 2**. Nguyễn Hải Đăng (P5) đã review trên CVAT local, hoàn tất job 55–59 và xác nhận một box sai kích thước đã được sửa. Đối chiếu lịch sử cho thấy track 5 của sequence 04 dài 9,50 m đã được thu về 4,722–4,896 m trên đủ 20 frame nội suy; track 90 bị xóa. Chi tiết và giới hạn ở [review_history.md](review_history.md). Nhật ký [audit_log.csv](audit_log.csv) ghi lượt P5 trực tiếp review theo [phiếu người kiểm](human_review_log.csv). Trong 23 bộ có 11 bộ P5 xem lại. Có thể đối chiếu nhận xét ban đầu mang tên AI trong lịch sử Git tại commit `beeaa9d`, tệp `ket-qua/audit_log.csv`.

|Luật|Cờ báo/đã xem|Đúng xác nhận|Sai xác nhận|Chưa kết luận nhị phân|
|---|---:|---:|---:|---:|
|calib_step|1/1|0|0|1|
|moving_only|1/1|0|0|1|
|size_plausible|1/1|1|0|0|
|size_drift + yaw_flip|2/2|1|0|1|
|implied_speed|2/2|2|0|0|
|no_support|1/1|0|0|1 (track đã xóa)|
|**Tổng**|**8/8**|**4**|**0**|**4**|

Người kiểmP5 xác nhận yaw track 2 và ID4/6seq03; P1 sửa yaw, P2 nối ID. Bản lưu đã được đọc lại trên CVAT. **4 đúng xác nhận/8 đã xem** chưa phải precision đầy đủ khi còn 4 cờ chưa có kết luận nhị phân riêng. Trên phần có kết luận:4/4; chưa đo recall. Cờ chưa kết luận không được tính là sai. Xem [correction_log.csv](correction_log.csv).

## Phân biệt calibration và đồng bộ

Các số dưới đây là trung vị độ lệch tâm hình chiếu cuboid so với detection 2D mô phỏng, gộp theo nhóm xe trong khoảng frame xét. Nhóm có thể tính lại bằng `load_context` trong `scripts/fusion_checks_l2.py`, lọc `residuals` theo camera, frame và `moving`.

| Sequence | Camera | Frame | Xe đỗ (px) | Xe chạy (px) | Dấu hiệu cần xác minh |
|---|---|---|---:|---:|---|
| 01 | cam03 | 8–19 | 18,71 | 20,53 | Cả hai nhóm cùng lệch, phù hợp với giả thuyết calibration. |
| 03 | cam05 | 0–9 | 1,93 | 12,48 | Xe chạy lệch nhiều hơn xe đỗ, phù hợp với giả thuyết đồng bộ. Luật tính chênh lệch từng frame rồi lấy trung vị, thu được 9,7 px. |

**Ngay trước và sau frame 8 của sequence 01, cam03.** Từ frame 7 sang 8, độ lệch tâm so với detection 2D mô phỏng tăng từ 0,79 lên 15,79 px ở track 2 (xe đỗ) và từ 3,03 lên 23,64 px ở track 7 (xe chạy). Cả hai đều vượt mốc tham chiếu 8,73 px tại frame 8. Khi xem CVAT, đối chiếu đường viền hộp với thân xe ở hai frame này.

**Sequence 02 có 0 cờ.** Trên 20 frame, trung vị xe đỗ/xe chạy lần lượt là 1,70/2,31 px (cam01), 1,60/3,06 px (cam03) và 2,07/2,50 px (cam05). Giữ ngưỡng CP2. P5 xác nhận đã review các mục kiểm mẫu R10a–R10c; job 56 Completed và nhãn giữ nguyên. Không ghi thêm nhận xét biên hộp chưa được người mô tả. Đây là Release có điều kiện dựa trên số đo và mẫu review, không chứng minh sạch toàn bộ sequence.

## Đối chiếu các cờ theo track trước khi mở CVAT

Các số dưới đây được tính lại từ `labels.json` và point cloud. Nhóm dùng chúng để tìm đúng đối tượng trong CVAT.

| Sequence và track | Số đo cần đối chiếu |
|---|---|
| 01 · track 3 | Từ frame 9 sang 10, chiều dài hộp tăng từ 4,35 lên 5,44 m. Số điểm trong hộp sau lọc mặt đường lần lượt là 358 và 352. |
| 03 · track 2 | Từ frame 5 sang 6, yaw đổi từ −180° thành 0°. Tâm hộp dịch khoảng 0,11 m trên mặt phẳng XY. |
| 03 · track 4 và 6 | Từ frame 11 sang 12, tọa độ X của track 4 đổi từ 23,03 thành 31,48 m; track 6 đổi từ 31,54 thành 23,09 m. Hai bước nhảy ngược chiều trong cùng 0,1 s là lý do kiểm tra đổi ID. |
| 04 · track 5 | Tại frame 0, hộp dài 9,50 m, vượt giới hạn 6 m của lớp Car. Hộp chứa 378 điểm sau lọc mặt đường. Cần xem hình dạng xe để xác định cờ đúng hay sai. |
| 04 · track 90 | Từ frame 4 đến 11, cả 8 frame đều có 0 điểm trong hộp sau lọc mặt đường. Khi xem, kiểm tra vật thể, che khuất và vùng nhìn. |

## Các lượt review người của tám cờ

P5 xác nhận đã xem các mục dưới đây. Câu hỏi là nội dung cần đối chiếu, không phải quan sát đã được tự điền. Kết quả cuối ở [human_review_results.csv](human_review_results.csv); nhật ký người ở [human_review_log.csv](human_review_log.csv).

| Sequence | Cờ | Frame nên mở | Camera | Track | Câu hỏi cần trả lời |
|---|---|---|---|---|---|
| 01 | calib_step | [7](http://localhost:8080/tasks/55/jobs/55?frame=7) và [8](http://localhost:8080/tasks/55/jobs/55?frame=8) | cam03 | 2, so với 7 | Qua frame 8, đường viền xe đỗ và xe chạy có cùng bắt đầu lệch khỏi thân xe? |
| 01 | size_drift | [9](http://localhost:8080/tasks/55/jobs/55?frame=9) và [10](http://localhost:8080/tasks/55/jobs/55?frame=10) | cam01 | 3 | Hộp dài thêm 25% có còn ôm cụm điểm của cùng một xe? |
| 03 | moving_only | [0](http://localhost:8080/tasks/57/jobs/57?frame=0) | cam05 | 7, so với 1 | Hộp xe chạy lệch trong khi hộp xe đỗ vẫn khớp? |
| 03 | yaw_flip | [5](http://localhost:8080/tasks/57/jobs/57?frame=5) và [6](http://localhost:8080/tasks/57/jobs/57?frame=6) | cam01 | 2 | Đối chiếu hướng trục hộp với đầu xe. Hướng nào đổi qua hai frame? |
| 03 | implied_speed, hai cờ | [11](http://localhost:8080/tasks/57/jobs/57?frame=11) và [12](http://localhost:8080/tasks/57/jobs/57?frame=12) | cam01 | 4 và 6 | Theo dõi từng ID qua hai frame. Hai ID có đổi chỗ giữa hai xe? Ghi kết quả riêng cho mỗi cờ. |
| 04 | size_plausible | [0](http://localhost:8080/tasks/58/jobs/58?frame=0) | cam01 | 5 | Hộp dài 9,50 m có phù hợp với xe và cụm điểm thực tế? |
| 04 | no_support | [4](http://localhost:8080/tasks/58/jobs/58?frame=4) | cam01 + khung 3D | 90 | Kiểm tra điểm trong hộp và vùng nhìn của camera. Nếu ảnh không bao phủ hộp, ghi rõ giới hạn quan sát. |

Đã dùng 23/30 lượt duy nhất, sequence 01–05 lần lượt là 5, 3, 6, 4, 5; còn 7 lượt. 11 lượt cũ được P5 review lại không tính thêm. Quỹ theo xác nhận người kiểm, không suy từ số frame chuyển trong CVAT.

## Holdout sau review và sửa theo chỉ định

P5 xác nhận ID switch thật của track 3/8 ởframe14→15. P3 đã nối lại ID từ frame 15–19; sau lưu, maxspeed lần lượt 0,964 và7,748 m/s. Hai cờ implied_speed cập nhật correct=yes, checked=yes. Cờcalib cam01 vẫn Hold vì nhận xét còn lại là không thấy vấn đề hoặc chưa đủ bằng chứng, chưa tách riêng từng cờ. Chỉnh nhỏ track 2 frame 0 trước đó được giữ nguyên.

Tỷ lệ2 đúng xác nhận/3 đã xem; precision phần có kết luận2/2. Không chạy lại detector và không đổi camera/track/frame/luật/giá trị holdout gốc. Reviewer là P5, người trực tiếp kiểm tra; P3 trực tiếp nối lại ID, ghi riêng trong correction_log.csv. Quỹ không tăng, vẫn23/30.
