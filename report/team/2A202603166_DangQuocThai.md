# Báo cáo cá nhân — DangQuocThai-2A202603166

## 1. Thông tin thành viên

- Họ tên: Đặng Quốc Thái
- MSSV: 2A202603166
- Email: chưa bổ sung trong TEAM.md (cập nhật trước khi nộp LMS nếu cần)
- Bí danh & vai trò trong nhóm: `P3` · Trưởng nhật ký (`ket-qua/audit_log.csv`, giữ quỹ 30 lượt mở ảnh)

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: dựa trên phân bố `audit` ở CP2–CP3, thống nhất giữ ngưỡng `no_support_frames: 3` và `min_points: 10` (chỉ có 1 chuỗi `8` frame ở `sequence_04` track `90` có `0` điểm LiDAR sau lọc mặt đường) để tránh tốn quỹ mở ảnh cho các trường hợp che khuất thoáng qua 1–2 frame.
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): toàn bộ `11` lượt mở ảnh trong [audit_log.csv](../../ket-qua/audit_log.csv) được `AI` thực hiện và ghi đúng nguồn gốc `reviewer=AI`; khi soát nhật ký, tôi kiểm tra cặp lượt ở `sequence_03`, `cam01`, frame `11` và `12` (`track 4` và `track 6`, `implied_speed = 84 m/s`, đúng) vì dùng chung 2 lượt để xác minh cả hai cờ đổi ID (`X` đảo từ `23,03 / 31,54 m` thành `31,48 / 23,09 m`).
- Một lần đổi ý khi thấy số liệu mới: khi `sequence_05` phát sinh thêm `3` cờ (`calib_step` ở `cam01` và 2 cờ `implied_speed` track `3`, `8`), thay vì mở ảnh vội ở mọi camera (`cam01`, `cam03`, `cam05`), tôi giữ nguyên nhật ký ở mức `11/30` lượt đã dùng (`4, 0, 5, 2, 0`), để dành đúng `4/19` lượt còn lại cho đúng cặp frame chuyển tiếp (`cam01` f11–12 và `cam05` f14–15) nếu nhóm mở CVAT kiểm chứng trực tiếp.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: tách trung vị độ lệch theo trạng thái chuyển động (`moving_speed_ms > 1,0 m/s`): nếu xe đỗ giữ lệch nhỏ (`~2 px`) còn xe chạy lệch cao (`12,48 px` ở `sequence_03 · cam05`) là lỗi đồng bộ; nếu cả xe đỗ lẫn xe chạy cùng vượt ngưỡng `8,73 px` (`0,5°`) từ một frame rồi kéo dài (`sequence_01 · cam03`, `sequence_05 · cam01`) là lỗi calibration.

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/`: kiểm soát toàn bộ `11` dòng trong [audit_log.csv](../../ket-qua/audit_log.csv) (đủ `track_id`, `reason`, `finding`; phân bổ `4, 0, 5, 2` lượt cho `seq 01–04`, tối đa `2` lượt/track, còn dư `19/30` lượt) và đối chiếu khớp với cột `checked`/`correct` trên `flags_01..04.csv` (`8/8` precision).

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Nhiều khả năng là **lệch đồng bộ thời gian** giữa ảnh camera và quét LiDAR, vì chỉ vật thể chuyển động mới tích lũy sai lệch vị trí theo độ trễ thời gian. Mã nguyên nhân: **`SNS`** hoặc **`PRC`**.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để phép đánh giá trên `sequence_05` trung thực và không thiên lệch; nếu sửa ngưỡng sau khi nhìn thấy cờ ở `sequence_05` thì không còn đánh giá được hiệu năng thật của bộ kiểm định trên dữ liệu mới.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai nguyên nhân có thể là **(1) tráo ID (`ID switch`)** giữa hai xe gần nhau hoặc **(2) cuboid của một xe bị nhảy sai tọa độ/timestamp đột ngột** ở frame kế tiếp. Mở 1 frame đúng tại thời điểm bước nhảy trên CVAT (hiển thị `track_id` và hình chiếu hộp): nếu hai ID đổi chỗ trên hai thân xe khác nhau là tráo ID, còn nếu chỉ một hộp nhảy khỏi thân xe đúng là lỗi tọa độ/timestamp.
