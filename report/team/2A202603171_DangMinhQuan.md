# Báo cáo cá nhân — DangMinhQuan-2A202603171

## 1. Thông tin thành viên

- Họ tên: Đặng Minh Quân
- MSSV: 2A202603171
- Email: chưa bổ sung trong TEAM.md (cập nhật trước khi nộp LMS nếu cần)
- Bí danh & vai trò trong nhóm: `P2` · Người chạy lệnh (`labkit`, `fusion_checks_l2.py`, giữ đúng cấu trúc tên tệp)

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: phối hợp kiểm thử tập ngưỡng trong [thresholds.yaml](../../ket-qua/thresholds.yaml) qua `labkit --health` (`41` track ở `sequence_01..04`) và kiểm tra tính ổn định của tham số `v_max_car_ms: 50` (tách `765` bước bình thường `≤ 14,07 m/s` khỏi cụm nhảy ID `> 84 m/s`) và `calib_min_frames: 3` trước khi chốt bản khóa.
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): trong CP3, `11` lượt xem ảnh trên CVAT được ghi dưới `reviewer=AI` trong [audit_log.csv](../../ket-qua/audit_log.csv); với vai trò chạy kiểm tra, tôi đối chiếu đầu ra của cờ `calib_step` (`sequence_01`, `cam03`, frame `8–19`, `1,10°`, đúng) và cờ holdout `calib_step` (`sequence_05`, `cam01`, frame `12–19`, `0,75°`) từ `flags_01.csv` và `flags_holdout.csv`.
- Một lần đổi ý khi thấy số liệu mới: khi `sequence_05` cho ra `3` cờ (`calib_step` `cam01` f12–19 và `implied_speed` track `3`, `8` f14–15) với độ lệch `0,75°` và `91–95 m/s`, tôi giữ nguyên kết quả chạy một lần của `flags_holdout.csv` theo đúng quy trình thay vì chạy lại hay tinh chỉnh ngưỡng sau tag `lock-d27`, đồng thời để trống `checked`/`correct` vì chưa mở CVAT cho `sequence_05`.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: đối chiếu cùng một frame trên camera đang xét xem xe đỗ có lệch cùng biên độ với xe chạy hay không; calibration lệch đều cả hai (`sequence_05 · cam01` f12: xe đỗ `13,46 px`, xe chạy `11,35 px`), còn đồng bộ giữ xe đỗ gần `~2 px` trong khi xe chạy lệch trên `10 px` (`sequence_03 · cam05`).

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/`: xuất và giữ chuẩn tên 4 bảng `track_health_01..04.csv`, 4 tệp `flags_01..04.csv` (`2, 0, 4, 2` cờ), chạy đúng 1 lần `flags_holdout.csv` (`3` cờ) sau tag `lock-d27`, kiểm tra qua các mốc `python -m labkit --checkpoint team/thresholds/flags/holdout/submit`.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi nhiều khả năng là **lệch đồng bộ thời gian** giữa timestamp camera và LiDAR: xe đỗ không đổi tọa độ theo thời gian nên vẫn khớp, còn xe chạy đã di chuyển nên cuboid bị trượt khỏi thân xe trên ảnh. Mã nguyên nhân: **`SNS`** hoặc **`PRC`**.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để đảm bảo `sequence_05` đóng vai trò tập kiểm tra mù (`holdout`) đúng nghĩa, đo được khả năng khái quát của bộ ngưỡng đã chọn từ `sequence_01..04` mà không bị sửa ngưỡng chạy theo dữ liệu kiểm tra.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai nguyên nhân có thể là **(1) đổi ID giữa hai xe gần nhau** qua hai frame liên tiếp hoặc **(2) lỗi gán sai vị trí cuboid / nhảy tâm tọa độ** của chính một xe (hoặc lỗi timestamp). Chỉ cần `1` lượt mở ảnh tại frame vừa xuất hiện bước nhảy (quan sát vị trí hai ID cạnh nhau) là thấy ngay ID có tráo sang xe bên cạnh hay hộp tự nhảy vị trí trên một xe.
