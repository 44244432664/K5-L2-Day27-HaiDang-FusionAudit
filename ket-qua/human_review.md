# Phiếu review ảnh Day 27 — đã hoàn tất bởi P5

P5 đã xác nhận hoàn tất review đúng 23 bộ trong danh sách. Kết quả cuối ở [review_history.md](review_history.md), [human_review_results.csv](human_review_results.csv) và [review_changes.csv](review_changes.csv). Phiếu HTML là công cụ ghi nháp; những quan sát chi tiết chưa được người mô tả không được tự điền thay.

P3 phụ trách đối chiếu 11 lượt có `reviewer=AI` trong nhật ký ban đầu với các lượt P5 trực tiếp xem trên CVAT. P3 tính quỹ theo bộ sequence/frame/camera duy nhất. P4 dùng kết luận của P5 để cập nhật QC6. Với các sửa yaw/ID do trợ lý thực hiện theo chỉ định, P2 phụ trách đối chiếu bản lưu kỹ thuật khi cần, P4 phụ trách kiểm số liệu trước và sau sửa trong [bảng thay đổi](review_changes.csv).

## Task trên máy hiện tại

CVAT local 2.84.0, tài khoản đang đăng nhập: Luma. Các task 55–59 là bản sao review mới, không phải task 97–100 của máy trong báo cáo cũ.

| Sequence | Task / job | Frame | Track / cuboid |
|---|---|---|---|
| 01 | [Task 55](http://localhost:8080/tasks/55) / job 55 | 0–19 | 10 / 200 |
| 02 | [Task 56](http://localhost:8080/tasks/56) / job 56 | 0–19 | 10 / 200 |
| 03 | [Task 57](http://localhost:8080/tasks/57) / job 57 | 0–19 | 10 / 200 |
| 04 | [Task 58](http://localhost:8080/tasks/58) / job 58 | 0–19 | 11 / 208 |
| 05 | [Task 59](http://localhost:8080/tasks/59) / job 59 | 0–19 | 10 / 200 |

Đã kiểm qua API: tất cả frame có 3 camera; track ID, frame, outside và tọa độ cuboid khớp nguồn (sai số 0). Đã đối chiếu thêm metadata calibration của đủ 300 cặp frame–camera trên job 55–59: không thiếu ma trận, sai số lớn nhất 0. Bước kiểm API này chỉ đối chiếu cấu trúc dữ liệu và tọa độ. P5 phụ trách xác nhận trực quan trên CVAT. Chi tiết kiểm: `local/human-review/cvat_receipt.json`.

## Thứ tự review

| Mục | Sequence | Camera | Frame cần mở | Track gợi ý | Việc cần kiểm |
|---|---|---|---|---|---|
| R01 | 01 | cam03 | [7](http://localhost:8080/tasks/55/jobs/55?frame=7), [8](http://localhost:8080/tasks/55/jobs/55?frame=8) | 2;7 | Calibration: trước / sau frame 8 |
| R02 | 01 | cam01 | [9](http://localhost:8080/tasks/55/jobs/55?frame=9), [10](http://localhost:8080/tasks/55/jobs/55?frame=10) | 3 | Kích thước: trước / sau frame 10 |
| R03 | 03 | cam05 | [0](http://localhost:8080/tasks/57/jobs/57?frame=0) | 7;1 | Đồng bộ: xe chạy so với xe đỗ |
| R04 | 03 | cam01 | [5](http://localhost:8080/tasks/57/jobs/57?frame=5), [6](http://localhost:8080/tasks/57/jobs/57?frame=6) | 2 | Hướng xe: trước / sau bước nhảy yaw |
| R05 | 03 | cam01 | [11](http://localhost:8080/tasks/57/jobs/57?frame=11), [12](http://localhost:8080/tasks/57/jobs/57?frame=12) | 4;6 | ID: theo dõi riêng hai xe |
| R06 | 04 | cam01 | [0](http://localhost:8080/tasks/58/jobs/58?frame=0) | 5 | Chiều dài hộp so với vật thể |
| R07 | 04 | cam01 | [4](http://localhost:8080/tasks/58/jobs/58?frame=4) | 90 | Box thiếu điểm: vật thể hay vùng trống? |
| R08 | 05 | cam01 | [11](http://localhost:8080/tasks/59/jobs/59?frame=11), [12](http://localhost:8080/tasks/59/jobs/59?frame=12) | 1;7 | Holdout: bước nhảy camera |
| R09 | 05 | cam05 | [14](http://localhost:8080/tasks/59/jobs/59?frame=14), [15](http://localhost:8080/tasks/59/jobs/59?frame=15) | 3;8 | Holdout: nghi đổi ID |
| R10a | 02 | cam01 | [0](http://localhost:8080/tasks/56/jobs/56?frame=0) | 1;7 | Kiểm mẫu seq 02 / cam01 |
| R10b | 02 | cam03 | [0](http://localhost:8080/tasks/56/jobs/56?frame=0) | 2;7 | Kiểm mẫu seq 02 / cam03 |
| R10c | 02 | cam05 | [0](http://localhost:8080/tasks/56/jobs/56?frame=0) | 3;7 | Kiểm mẫu seq 02 / cam05 |
| R11 | 05 | cam03 | [12](http://localhost:8080/tasks/59/jobs/59?frame=12) | 1;7 | Kiểm mẫu camera chưa có cờ ở holdout |
| R12 | 01 | cam05 | [0](http://localhost:8080/tasks/55/jobs/55?frame=0) | 1;7 | Kiểm mẫu seq 01 / cam05 |
| R13 | 03 | cam03 | [0](http://localhost:8080/tasks/57/jobs/57?frame=0) | 1;7 | Kiểm mẫu seq 03 / cam03 |
| R14 | 04 | cam03 | [0](http://localhost:8080/tasks/58/jobs/58?frame=0) | 1;7 | Kiểm mẫu seq 04 / cam03 |
| R15 | 04 | cam05 | [0](http://localhost:8080/tasks/58/jobs/58?frame=0) | 2;7 | Kiểm mẫu seq 04 / cam05 |

## Cách thao tác

1. Mở đúng frame bằng link, chọn camera ghi trong phiếu; nếu CVAT đang hiện nhiều ảnh thì chỉ để camera mục tiêu khi có thể. `track_id` là thuộc tính nhãn gốc, không phải số ID nội bộ CVAT.
2. So ảnh camera với đường chiếu cuboid, rồi dùng khung 3D để đối chiếu điểm LiDAR. Không sửa cuboid trong lượt kiểm này. Đánh giá riêng từng cờ ID của cặp xe.
3. Chỉ tick Đã xem sau khi chính bạn quan sát. Điền tên/bí danh người kiểm, mô tả ngắn điều nhìn thấy và kết luận đúng / sai / chưa đủ bằng chứng. Các track ở mục kiểm mẫu là gợi ý; ghi ID thực tế bạn đã dùng.
4. Nếu che khuất, ngoài vùng nhìn hoặc không phân biệt được đầu xe, ghi chưa đủ bằng chứng; không xác nhận chỉ từ số liệu script. Ảnh camera chỉ xem local, không chụp/gửi cho AI.
5. Xuất JSON để giữ đủ kết luận từng cờ; CSV dùng tổng hợp các lượt xem. Không tự ghi đè các file nộp hoặc đổi reviewer=AI thành tên người. Kết quả người kiểm là lớp xác nhận bổ sung có nguồn gốc riêng.

## Quỹ lượt mở ảnh

- Nhật ký cũ: 11 lượt (seq 01=4, seq 02=0, seq 03=5, seq 04=2, seq 05=0). Xem lại đúng bộ sequence/frame/camera đã ghi không thêm lượt.
- R01–R07: 11 lượt xem lại; R08–R09: 4 lượt mới cho holdout; các mục kiểm mẫu: 8 lượt mới. Nếu hoàn tất đúng danh sách: 23/30 lượt, còn 7; theo sequence: 5, 3, 6, 4, 5 (đều ≤10).
- Mỗi camera mới thực sự xem đều tính lượt, kể cả ảnh mặc định hoặc mở ngoài danh sách. Ghi thêm vào phiếu; không xem quá 3 lượt/track, 10/sequence, 30/nhóm. Không tự coi toàn bộ ảnh CVAT tải trước là đã được người review.
- Mở lại ảnh cũ trên task sao chép này vẫn là cùng bộ dữ liệu/frame/camera; giữ nguyên 11 dòng lịch sử, không đếm thêm hoặc xóa đi.

## Sau review

Đối chiếu kết quả người với flags_01..04 và holdout; cập nhật finding/checked/correct, precision, QC6, decision và slide theo bằng chứng thực. Chỗ chưa kiểm/không đủ bằng chứng giữ Hold và điều kiện rõ ràng. Kiểm mẫu một frame không chứng minh cả camera/sequence sạch. Không chạy lại holdout, không đổi thresholds, không di chuyển tag lock-d27. Chạy lại `python -B -m labkit --checkpoint submit` sau khi cập nhật hồ sơ.

## Sửa bổ sung theo kết luận người

P5 xác nhận yaw/IDseq03 và IDseq05; assistant đã sửa theo chỉ định, có đọc lạiCVAT. Reviewer vẫnP5; người thực thi sửa bổ sung làassistant.30 cuboid thay đổi đúng phạm vi, không thêm lượt mở ảnh. Hiện4 đúng/8 cờ thực hành đã xem,2 đúng/3 cờ holdout đã xem; QC6=11 Release,4 Hold. Chi tiết trong ket-qua/review_history.md và correction_log.csv.
