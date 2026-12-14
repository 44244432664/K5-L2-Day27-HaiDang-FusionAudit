# Báo cáo cá nhân — NguyenTuanHung-2A202603199

## 1. Thông tin thành viên

- Họ tên: Nguyễn Tuấn Hưng
- MSSV: 2A202603199
- Email: chưa bổ sung trong TEAM.md (cập nhật trước khi nộp LMS nếu cần)
- Bí danh & vai trò trong nhóm: `P4` · Trưởng QC (`ket-qua/qc6.csv`, kiểm mọi nhận định có số đo dẫn chứng)

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: đối chiếu các giới hạn vật lý của lớp `Car` trong [thresholds.yaml](../../ket-qua/thresholds.yaml) (`car_size_range: l [3.0, 6.0], w [1.4, 2.3], h [1.2, 2.2]`) và `v_max_car_ms: 50` (tất cả `40/41` track hợp lệ có `l_mean` trong `4,21–4,90 m`, chỉ `sequence_04` track `5` đạt `9,50 m`; `765/767` bước tốc độ `≤ 14,07 m/s`).
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): toàn bộ `11` lượt mở ảnh trong [audit_log.csv](../../ket-qua/audit_log.csv) được ghi dưới `reviewer=AI`; ở vai trò QC, tôi rà soát cặp cờ của `sequence_04` (`track 5` `size_plausible = 9,50 m` vs phân vị điểm `4,77 m` ở `cam01` frame `0`, và `track 90` `no_support` `0` điểm suốt frame `4–11` ở `cam01` frame `4`, cả hai đều đúng) để phân tách đúng mã gốc `LBL` và `MDL`/`LBL`.
- Một lần đổi ý khi thấy số liệu mới: ở `sequence_05`, ban đầu có thể gộp cả sequence vào `Hold` cho nhanh, nhưng khi đối chiếu từng camera thấy `cam03` (`2,29/2,62 px`, `max_gap=1,64 px`) và `cam05` (`2,18/2,09 px`, `max_gap=1,87 px`) hoàn toàn sạch lỗi cảm biến, tôi tách quyết định xuống đúng đơn vị nhỏ nhất: chỉ giữ `Hold` cho `cam01` từ frame `12–19` (`calib_step 0,75°`) và track `3 & 8` ở frame `14–15` (nghi đổi ID `95/91 m/s`), còn `cam03` giữ `Release` (có ghi chú chưa mở CVAT).
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: kiểm tra song song độ lệch trung vị nhóm xe đỗ và xe chạy theo từng camera: đồng bộ tạo khoảng cách lớn giữa hai nhóm (`moving - static = 9,7 px` ở `sequence_03 · cam05`), còn calibration làm cả hai nhóm lệch cùng biên độ (`18,71` vs `20,53 px` ở `sequence_01 · cam03` và `12,43–16,19` vs `10,41–13,05 px` ở `sequence_05 · cam01`).

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/`: lập trọn vẹn `15` dòng (`5 sequence × 3 camera`) trong [qc6.csv](../../ket-qua/qc6.csv) và bảng quyết định [decision.md](../../ket-qua/decision.md) gắn số đo cụ thể và điều kiện mở lại cho mọi mục `Rework`/`Hold`.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi nhiều khả năng nằm ở **đồng bộ thời gian** camera–LiDAR (chỉ đối tượng đang chạy mới sinh sai lệch hình chiếu tỷ lệ với tốc độ, còn xe đứng yên vẫn khớp). Mã nguyên nhân: **`SNS`** (hoặc **`PRC`**).
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để tách bạch giai đoạn chọn ngưỡng (trên `sequence_01..04`) với giai đoạn kiểm chứng khách quan (trên `sequence_05`), tránh chỉnh tham số sau khi thấy kết quả holdout làm sai lệch đánh giá năng lực phát hiện lỗi của hệ thống.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai nguyên nhân có thể là **(1) đổi ID (`ID switch`)** giữa hai xe nằm gần nhau hoặc **(2) lỗi tọa độ/bước nhảy vị trí tức thời (hoặc lỗi timestamp)** trên cùng một xe. Mở 1 ảnh tại frame phát sinh bước nhảy cho thấy ngay hai ID có tráo vị trí giữa hai thân xe khác nhau hay chỉ một cuboid bị dời lệch khỏi xe của nó.
