# Báo cáo cá nhân — Đặng Minh Quân (2A202603171)

## 1. Thông tin thành viên

- Họ tên: Đặng Minh Quân
- MSSV: 2A202603171
- Email: chưa bổ sung trong TEAM.md (cập nhật trước khi nộp LMS nếu cần)
- Bí danh & vai trò trong nhóm: `P2` · Người chạy lệnh (`labkit`, `fusion_checks_l2.py`, giữ đúng cấu trúc tên tệp)

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: phối hợp kiểm thử tập ngưỡng trong [thresholds.yaml](../../ket-qua/thresholds.yaml) qua `labkit --health` (`41` track ở `sequence_01..04`) và kiểm tra tính ổn định của tham số `v_max_car_ms: 50` (tách `765` bước bình thường `≤ 14,07 m/s` khỏi cụm nhảy ID `> 84 m/s`) và `calib_min_frames: 3` trước khi chốt bản khóa.
- Một cờ được đối chiếu trong đầu ra lệnh: `calib_step`, `sequence_01`, `cam03`, frame `8–19`, `1,10°`; ở holdout là `sequence_05`, `cam01`, frame `12–19`, `0,75°`. Hai cờ camera vẫn **Hold** vì chưa đủ bằng chứng kết luận, dù số đo vượt ngưỡng.
- Một lần đổi ý khi thấy số liệu mới: khi `sequence_05` có 3 cờ, tôi giữ nguyên bộ ngưỡng và kết quả chạy một lần sau `lock-d27`. Sau kiểm tra, hai cờ ID của track `3/8` được xác nhận đúng và cập nhật `correct=yes`; cờ calibration `cam01` vẫn để trống `correct`. Không chạy lại detector holdout.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: đối chiếu cùng một frame trên camera đang xét xem xe đỗ có lệch cùng biên độ với xe chạy hay không; calibration lệch đều cả hai (`sequence_05 · cam01` f12: xe đỗ `13,46 px`, xe chạy `11,35 px`), còn đồng bộ giữ xe đỗ gần `~2 px` trong khi xe chạy lệch trên `10 px` (`sequence_03 · cam05`).

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/`: 4 bảng `track_health_01..04.csv`, 4 tệp `flags_01..04.csv` với `2, 0, 4, 2` cờ và [flags_holdout.csv](../../ket-qua/flags_holdout.csv) với 3 cờ gốc. Kết quả sau review: **4 đúng xác nhận/8 đã xem** ở thực hành, **2 đúng xác nhận/3 đã xem** ở holdout; các cờ chưa kết luận không tính là sai. Checkpoint `submit` đạt; ngưỡng và giá trị cờ gốc giữ nguyên.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi nhiều khả năng là **lệch đồng bộ thời gian** giữa timestamp camera và LiDAR: xe đỗ không đổi tọa độ theo thời gian nên vẫn khớp, còn xe chạy đã di chuyển nên cuboid bị trượt khỏi thân xe trên ảnh. Mã nguyên nhân: **`SNS`** hoặc **`PRC`**.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để đảm bảo `sequence_05` đóng vai trò tập kiểm tra mù (`holdout`) đúng nghĩa, đo được khả năng khái quát của bộ ngưỡng đã chọn từ `sequence_01..04` mà không bị sửa ngưỡng chạy theo dữ liệu kiểm tra.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai nguyên nhân có thể là **(1) đổi ID giữa hai xe gần nhau** qua hai frame liên tiếp hoặc **(2) lỗi gán sai vị trí cuboid / nhảy tâm tọa độ** của chính một xe (hoặc lỗi timestamp). Chỉ cần `1` lượt mở ảnh tại frame vừa xuất hiện bước nhảy (quan sát vị trí hai ID cạnh nhau) là thấy ngay ID có tráo sang xe bên cạnh hay hộp tự nhảy vị trí trên một xe.
