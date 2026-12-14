# Báo cáo cá nhân — CaoQuangLinh-2A202603050

## 1. Thông tin thành viên

- Họ tên: Cao Quang Linh
- MSSV: 2A202603050
- Email: chưa bổ sung trong TEAM.md (cập nhật trước khi nộp LMS nếu cần)
- Bí danh & vai trò trong nhóm: `P1` · Trưởng guideline (chốt ngưỡng `ket-qua/thresholds.yaml`, ghi lý do từ phân bố)

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: chốt bộ 6 ngưỡng trong [thresholds.yaml](../../ket-qua/thresholds.yaml) trên mẫu `41` track từ `track_health_01..04.csv` — giữ `calib_deg: 0.5` (`8,73 px` tại `fx = 1000 px`), `calib_min_frames: 3` (lọc nhiễu 1–2 frame mà vẫn bắt chuỗi `12` frame), `moving_px: 6.0` (trên `240` cặp camera–frame, phân vị 95 chênh lệch xe chạy−đỗ là `4,47 px`, tách `10/240` cặp `> 6 px`), `moving_speed_ms: 1.0` (tách `25` track `0–0,75 m/s` với `16` track `6,77–13,36 m/s`), `size_cv: 0.05` (`40/41` track `≤ 0,0210`, tách track `0,1111`), `yaw_jump_deg: 120` (`40/41` track `0°`, tách track `180°`), `v_max_car_ms: 50` (`765/767` bước `≤ 14,07 m/s`, tách `2` bước `> 84 m/s`), `no_support_frames: 3` & `min_points: 10` (tách chuỗi `8` frame `0` điểm ở `sequence_04` track `90`).
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): ở CP3, `11` lượt mở ảnh xác minh `8` cờ thực hiện dưới tên `reviewer=AI` trong [audit_log.csv](../../ket-qua/audit_log.csv); dưới góc độ guideline, tôi rà soát cờ `size_drift` của `sequence_01` (`track 3`, `cam01`, frame `9–10`, đúng) vì chiều dài tăng `+25%` (`4,35 → 5,44 m`) vượt biên xe trong khi điểm LiDAR chỉ `358 → 352`.
- Một lần đổi ý khi thấy số liệu mới: ban đầu cân nhắc đặt `size_cv` quanh `0,02` nhưng khi đối chiếu toàn bảng `track_health_03.csv` thấy track `4` (`0,0208`) và track `6` (`0,0210`) dao động rất nhỏ do đổi ID, nên giữ `size_cv: 0.05` (ngưỡng kích hoạt lệch `> 10%` so với 3 frame đầu) để tách rõ lỗi trôi kích thước thực sự (`0,1111`), đồng thời giữ nguyên ngưỡng dù `sequence_02` cho `0` cờ.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: so sánh độ lệch tâm hình chiếu của **xe đỗ** và **xe chạy** trên cùng camera: calibration làm cả hai nhóm lệch như nhau (`sequence_01 · cam03` f8–19: `18,71 px` vs `20,53 px`; `sequence_05 · cam01` f12–19: `12,43–16,19 px` vs `10,41–13,05 px`), còn đồng bộ chỉ làm xe chạy lệch theo vận tốc (`sequence_03 · cam05` f0–9: `1,93 px` vs `12,48 px`).

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/`: toàn bộ tệp [thresholds.yaml](../../ket-qua/thresholds.yaml) (`6` ngưỡng kèm `# lý do:` từ `track_health_01..04.csv`), kiểm soát mốc khóa tag `lock-d27` tại commit `e0df103` (đã gộp về nhánh nộp `main`).

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi nhiều khả năng nằm ở **đồng bộ thời gian giữa camera và LiDAR** (timestamp lệch nên xe đứng yên không đổi vị trí vẫn khớp, còn xe chạy di chuyển thêm một quãng trong khoảng lệch thời gian khiến hộp lệch khỏi thân xe theo tỷ lệ vận tốc). Mã nguyên nhân gốc: **`SNS`** (hoặc **`PRC`**).
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để kiểm định bộ ngưỡng trên dữ liệu độc lập (`holdout`) một cách khách quan, tránh rò rỉ thông tin hay chỉnh ngưỡng theo kết quả quan sát thấy trên `sequence_05` (`overfitting`). Tag `lock-d27` tại phút 80 cố định `thresholds.yaml` làm căn cứ chấm công bằng.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai nguyên nhân có thể là **(1) đổi ID (ID switch)** giữa hai xe ở hai frame liên tiếp (như `sequence_03` track `4 & 6` hoặc `sequence_05` track `3 & 8`), hoặc **(2) lỗi gán vị trí/tâm cuboid nhảy tức thời** (hoặc sai bước thời gian `dt`) dù vẫn trên cùng một xe. Dùng 1 lượt mở ảnh tại frame xảy ra bước nhảy (bật nhãn `track_id` trên camera thấy rõ cả vùng liên quan) để kiểm tra hộp mang ID đó có nhảy sang một xe khác hay chỉ bị đặt lệch khỏi thân xe ban đầu.
