# Báo cáo cá nhân — Đặng Quốc Thái (2A202603166)

## 1. Thông tin thành viên

- Họ tên: Đặng Quốc Thái
- MSSV: 2A202603166
- Email: chưa bổ sung trong TEAM.md (cập nhật trước khi nộp LMS nếu cần)
- Bí danh & vai trò trong nhóm: `P3` · Trưởng nhật ký (`ket-qua/audit_log.csv`, giữ quỹ 30 lượt mở ảnh)

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: dựa trên phân bố `audit` ở CP2–CP3, thống nhất giữ ngưỡng `no_support_frames: 3` và `min_points: 10` (chỉ có 1 chuỗi `8` frame ở `sequence_04` track `90` có `0` điểm LiDAR sau lọc mặt đường) để tránh tốn quỹ mở ảnh cho các trường hợp che khuất thoáng qua 1–2 frame.
- Một cờ được đối chiếu khi rà nhật ký: `sequence_03`, `cam01`, track `4/6`, frame `11–12`, `implied_speed ≈ 84 m/s`. Nguyễn Hải Đăng đã kiểm tra và xác nhận ID switch. Sau khi nối lại ID từ frame `12–19`, tốc độ lớn nhất còn `0,990/1,135 m/s`. Hai cờ dùng chung cặp frame đối chiếu, không tính trùng lượt mở ảnh.
- Một lần đổi ý khi thấy số liệu mới: khi có thêm holdout và các lượt kiểm mẫu, tôi cập nhật nhật ký theo từng bộ sequence/frame/camera thay vì cộng lại các ảnh đã xem. Tổng cuối là **23/30 lượt**, phân bổ theo sequence `01–05` là **5, 3, 6, 4, 5**, còn **7 lượt**.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: tách trung vị độ lệch theo trạng thái chuyển động (`moving_speed_ms > 1,0 m/s`): nếu xe đỗ giữ lệch nhỏ (`~2 px`) còn xe chạy lệch cao (`12,48 px` ở `sequence_03 · cam05`) là lỗi đồng bộ; nếu cả xe đỗ lẫn xe chạy cùng vượt ngưỡng `8,73 px` (`0,5°`) từ một frame rồi kéo dài (`sequence_01 · cam03`, `sequence_05 · cam01`) là lỗi calibration.

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/`: [audit_log.csv](../../ket-qua/audit_log.csv) có **23 bộ ảnh duy nhất**, giữ 11 lượt ban đầu và bổ sung 12 lượt mới; các lượt xem lại không cộng thêm. Không sequence nào vượt 10 lượt, mỗi track chính tối đa 3 lượt. Đối chiếu nhật ký với [human_review_results.csv](../../ket-qua/human_review_results.csv) và kết quả cờ cuối cùng.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Nhiều khả năng là **lệch đồng bộ thời gian** giữa ảnh camera và quét LiDAR, vì chỉ vật thể chuyển động mới tích lũy sai lệch vị trí theo độ trễ thời gian. Mã nguyên nhân: **`SNS`** hoặc **`PRC`**.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để phép đánh giá trên `sequence_05` trung thực và không thiên lệch; nếu sửa ngưỡng sau khi nhìn thấy cờ ở `sequence_05` thì không còn đánh giá được hiệu năng thật của bộ kiểm định trên dữ liệu mới.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai nguyên nhân có thể là **(1) tráo ID (`ID switch`)** giữa hai xe gần nhau hoặc **(2) cuboid của một xe bị nhảy sai tọa độ/timestamp đột ngột** ở frame kế tiếp. Mở 1 frame đúng tại thời điểm bước nhảy trên CVAT (hiển thị `track_id` và hình chiếu hộp): nếu hai ID đổi chỗ trên hai thân xe khác nhau là tráo ID, còn nếu chỉ một hộp nhảy khỏi thân xe đúng là lỗi tọa độ/timestamp.
