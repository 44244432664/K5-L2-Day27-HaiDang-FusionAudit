# Báo cáo cá nhân — Nguyễn Tuấn Hưng (2A202603199)

## 1. Thông tin thành viên

- Họ tên: Nguyễn Tuấn Hưng
- MSSV: 2A202603199
- Email: chưa bổ sung trong TEAM.md (cập nhật trước khi nộp LMS nếu cần)
- Bí danh & vai trò trong nhóm: `P4` · Trưởng QC (`ket-qua/qc6.csv`, kiểm mọi nhận định có số đo dẫn chứng)

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: đối chiếu các giới hạn vật lý của lớp `Car` trong [thresholds.yaml](../../ket-qua/thresholds.yaml) (`car_size_range: l [3.0, 6.0], w [1.4, 2.3], h [1.2, 2.2]`) và `v_max_car_ms: 50` (tất cả `40/41` track hợp lệ có `l_mean` trong `4,21–4,90 m`, chỉ `sequence_04` track `5` đạt `9,50 m`; `765/767` bước tốc độ `≤ 14,07 m/s`).
- Một cờ được rà soát trong QC: `sequence_04`, track `5`, `size_plausible`, chiều dài hộp ban đầu `9,50 m`. Sau sửa, chiều dài còn `4,722–4,896 m` trên 20 frame nội suy, nằm trong giới hạn `[3; 6] m`; track `90` đã được xóa khỏi bản lưu. Phần nhãn đã xử lý được **Release**.
- Một lần đổi ý khi thấy số liệu mới: sau khi yaw track `2` và ID track `4/6` của `sequence_03`, ID track `3/8` của `sequence_05` được xác nhận và sửa, hai mục QC6 tương ứng được chuyển từ **Hold** sang **Release**. Các cảnh báo chưa đủ bằng chứng vẫn Hold theo phạm vi camera/track, không giữ cả sequence.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: kiểm tra song song độ lệch trung vị nhóm xe đỗ và xe chạy theo từng camera: đồng bộ tạo khoảng cách lớn giữa hai nhóm (`moving - static = 9,7 px` ở `sequence_03 · cam05`), còn calibration làm cả hai nhóm lệch cùng biên độ (`18,71` vs `20,53 px` ở `sequence_01 · cam03` và `12,43–16,19` vs `10,41–13,05 px` ở `sequence_05 · cam01`).

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/`: 15 dòng camera × sequence trong [qc6.csv](../../ket-qua/qc6.csv) và các điều kiện trong [decision.md](../../ket-qua/decision.md). Kết quả cuối là **11 Release có điều kiện, 4 Hold**: `seq01/cam01` (track 3), `seq01/cam03`, `seq03/cam05`, `seq05/cam01`. Mọi Hold có điều kiện kiểm thêm; phần đã sửa được đối chiếu với dữ liệu lưu trên CVAT.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi nhiều khả năng nằm ở **đồng bộ thời gian** camera–LiDAR (chỉ đối tượng đang chạy mới sinh sai lệch hình chiếu tỷ lệ với tốc độ, còn xe đứng yên vẫn khớp). Mã nguyên nhân: **`SNS`** (hoặc **`PRC`**).
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để tách bạch giai đoạn chọn ngưỡng (trên `sequence_01..04`) với giai đoạn kiểm chứng khách quan (trên `sequence_05`), tránh chỉnh tham số sau khi thấy kết quả holdout làm sai lệch đánh giá năng lực phát hiện lỗi của hệ thống.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai nguyên nhân có thể là **(1) đổi ID (`ID switch`)** giữa hai xe nằm gần nhau hoặc **(2) lỗi tọa độ/bước nhảy vị trí tức thời (hoặc lỗi timestamp)** trên cùng một xe. Mở 1 ảnh tại frame phát sinh bước nhảy cho thấy ngay hai ID có tráo vị trí giữa hai thân xe khác nhau hay chỉ một cuboid bị dời lệch khỏi xe của nó.
