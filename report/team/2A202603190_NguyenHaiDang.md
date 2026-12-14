# Báo cáo cá nhân — Nguyễn Hải Đăng (2A202603190)

## 1. Thông tin thành viên

- Họ tên: Nguyễn Hải Đăng
- MSSV: 2A202603190
- Email: chưa bổ sung trong TEAM.md (cập nhật trước khi nộp LMS nếu cần)
- Bí danh & vai trò trong nhóm: `P5` · Điều phối, review cuối trên CVAT, tổng hợp báo cáo và bộ trình bày 5 slide chính cùng 1 slide demo.

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: điều phối rà soát tính nhất quán giữa bảng ngưỡng [thresholds.yaml](../../ket-qua/thresholds.yaml) (`calib_deg: 0.5`, `moving_px: 6.0`, `v_max_car_ms: 50`) với dữ liệu phân biệt `calib_step` và `moving_only` trong [check_report.md](../../ket-qua/check_report.md) (`18,71/20,53 px` ở `seq 01 cam03` vs `1,93/12,48 px` ở `seq 03 cam05`).
- Một cờ tôi đã xem và xử lý trên CVAT: `sequence_04`, track `5`, hộp dài `9,50 m`; tôi đã sửa kích thước. Bản lưu có 4 keyframe `(0, 1, 3, 19)`, nội suy đủ 20 frame với chiều dài `4,722–4,896 m`. Tôi đã review cả 5 sequence và xác nhận **23 lượt** theo phiếu. Tại `sequence_03`, tôi xác nhận yaw track `2` cần khớp track `10` và ID track `4/6` bị switch ở frame `11→12`; tại `sequence_05`, track `3/8` cũng bị ID switch. Các lỗi này đã được chỉnh và lưu lại trên CVAT.
- Một lần đổi ý khi thấy số liệu mới: tôi không kết luận tất cả cảnh báo đều là lỗi chỉ vì số đo vượt ngưỡng. Sau khi đối chiếu, các lỗi kích thước, yaw và ID đã xác nhận được xử lý; những mục không thấy vấn đề rõ hoặc chưa đủ bằng chứng kết luận được giữ riêng, không gộp thành lỗi của cả sequence.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: quan sát sự đồng pha hay phân tách giữa **xe đỗ** và **xe chạy**: calibration làm cả xe đỗ và xe chạy cùng lệch (`seq 01 cam03` và `seq 05 cam01`), trong khi đồng bộ giữ xe đỗ gần khớp (`~1,9 px`) và chỉ kéo lệch xe chạy (`~12,5 px` ở `seq 03 cam05`).

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/`: phần review trong [human_review_log.csv](../../ket-qua/human_review_log.csv), tổng hợp [check_report.md](../../ket-qua/check_report.md), [group_report.md](group_report.md) và bộ trình bày [present.pdf](../../ket-qua/present.pdf). Sau sửa, track `4/6` của sequence 03 có tốc độ lớn nhất `0,990/1,135 m/s`; track `3/8` của sequence 05 là `0,964/7,748 m/s`. Kết quả cuối: **4 đúng xác nhận/8 cờ thực hành đã xem**, **2 đúng xác nhận/3 cờ holdout đã xem**; QC6 có **11 Release, 4 Hold**, quỹ còn **7/30 lượt**.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi nhiều khả năng là **lệch đồng bộ thời gian** giữa camera và LiDAR vì chỉ đối tượng đang chuyển động mới bị trượt vị trí theo độ trễ thời gian còn xe đỗ vẫn đứng yên đúng chỗ. Mã nguyên nhân gốc: **`SNS`** hoặc **`PRC`**.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để bảo đảm tính khách quan của đánh giá `holdout`: không được nhìn kết quả `sequence_05` rồi quay lại nới hoặc siết ngưỡng cho vừa số liệu kiểm tra. Tag `lock-d27` giúp coach kiểm chứng đúng bộ ngưỡng đã dùng.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai nguyên nhân có thể là **(1) đổi ID giữa hai track gần nhau** qua frame liên tiếp hoặc **(2) cuboid nhảy sai tọa độ/timestamp đột ngột** trên cùng một xe. Mở 1 lượt ảnh tại frame xảy ra bước nhảy (bật hiển thị ID): nếu hai ID tráo sang hai xe khác nhau thì là đổi ID, còn nếu chỉ một hộp dịch bất thường khỏi thân xe đúng thì là lỗi tọa độ/nhãn.
