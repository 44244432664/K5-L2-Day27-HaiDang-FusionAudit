# Báo cáo cá nhân — NguyenHaiDang-2A202603190

## 1. Thông tin thành viên

- Họ tên: Nguyễn Hải Đăng
- MSSV: 2A202603190
- Email: chưa bổ sung trong TEAM.md (cập nhật trước khi nộp LMS nếu cần)
- Bí danh & vai trò trong nhóm: `P5` · Điều phối (giữ giờ, 5 slide `ket-qua/present.pdf`; kiêm reviewer chốt hồ sơ trước khi nộp)

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: điều phối rà soát tính nhất quán giữa bảng ngưỡng [thresholds.yaml](../../ket-qua/thresholds.yaml) (`calib_deg: 0.5`, `moving_px: 6.0`, `v_max_car_ms: 50`) với dữ liệu phân biệt `calib_step` và `moving_only` trong [check_report.md](../../ket-qua/check_report.md) (`18,71/20,53 px` ở `seq 01 cam03` vs `1,93/12,48 px` ở `seq 03 cam05`).
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): ở T1, tôi trực tiếp mở **frame 0, `sequence_01`, `cam01`** trong CVAT (`task 97 / job 100`, miễn quỹ lượt) để đối chiếu xe đỗ `track 1` (`276` điểm LiDAR, lệch tâm `0,96 px`, biên hộp bám thân xe đỏ) và xe chạy `track 7` (`282` điểm LiDAR, lệch tâm `0,78 px`, xe che chồng một phần); còn `11` lượt xác minh `8` cờ ở CP3 được ghi nhận trung thực với `reviewer=AI` trong [audit_log.csv](../../ket-qua/audit_log.csv) (precision `8/8`).
- Một lần đổi ý khi thấy số liệu mới: khi nhận bàn giao có commit cũ khóa sớm trên `main`, nhóm quyết định dời thời điểm khóa sang nhánh `Linh` và kiểm tra lại toàn bộ số liệu từng camera trước khi gắn `lock-d27`; sau đó khi chạy `sequence_05`, dù số liệu gốc chỉ rất rõ `cam01` f12–19 và `track 3/8` f14–15, tôi vẫn thống nhất để `Hold` trong `qc6.csv`/`decision.md` thay vì ghi `Rework` khi chưa mở ảnh CVAT xác nhận.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: quan sát sự đồng pha hay phân tách giữa **xe đỗ** và **xe chạy**: calibration làm cả xe đỗ và xe chạy cùng lệch (`seq 01 cam03` và `seq 05 cam01`), trong khi đồng bộ giữ xe đỗ gần khớp (`~1,9 px`) và chỉ kéo lệch xe chạy (`~12,5 px` ở `seq 03 cam05`).

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/`: ghi nhận T1 trong [TEAM.md](../../TEAM.md), rà soát toàn bộ [check_report.md](../../ket-qua/check_report.md), biên soạn [group_report.md](group_report.md) và xuất bộ 5 slide [present.pdf](../../ket-qua/present.pdf) không chứa ảnh dữ liệu.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi nhiều khả năng là **lệch đồng bộ thời gian** giữa camera và LiDAR vì chỉ đối tượng đang chuyển động mới bị trượt vị trí theo độ trễ thời gian còn xe đỗ vẫn đứng yên đúng chỗ. Mã nguyên nhân gốc: **`SNS`** hoặc **`PRC`**.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để bảo đảm tính khách quan của đánh giá `holdout`: không được nhìn kết quả `sequence_05` rồi quay lại nới hoặc siết ngưỡng cho vừa số liệu kiểm tra. Tag `lock-d27` giúp coach kiểm chứng đúng bộ ngưỡng đã dùng.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai nguyên nhân có thể là **(1) đổi ID giữa hai track gần nhau** qua frame liên tiếp hoặc **(2) cuboid nhảy sai tọa độ/timestamp đột ngột** trên cùng một xe. Mở 1 lượt ảnh tại frame xảy ra bước nhảy (bật hiển thị ID): nếu hai ID tráo sang hai xe khác nhau thì là đổi ID, còn nếu chỉ một hộp dịch bất thường khỏi thân xe đúng thì là lỗi tọa độ/nhãn.
