# Báo cáo cá nhân — Nguyễn Tuấn Hưng (2A202603199)

## 1. Thông tin thành viên

- Họ tên: Nguyễn Tuấn Hưng
- MSSV: 2A202603199
- Email: chưa bổ sung trong TEAM.md (cập nhật trước khi nộp LMS nếu cần)
- Bí danh & vai trò trong nhóm: `P4` · Trưởng QC, kiểm tra tính nhất quán của phiếu bàn giao và quyết định theo đơn vị nhỏ nhất có bằng chứng.

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: tôi đối chiếu các ngưỡng được khóa trong [thresholds.yaml](../../ket-qua/thresholds.yaml) với số lượng cờ và biên bản kiểm tra. Đặc biệt, `moving_px: 6.0` phù hợp với dữ liệu phân vị 95 của chênh lệch xe chạy trừ xe đỗ là `4,47 px`; `calib_deg: 0,5` tương đương `8,73 px` ở tiêu cự `1000 px`.
- Một cờ đã xem trên CVAT: với vai trò QC, tôi kiểm tra các nhận định trong [qc6.csv](../../ket-qua/qc6.csv) để mọi dòng đều gắn camera, sequence và con số. Tôi xác nhận kết quả sequence 03: track `2` yaw sai và đã khớp track `10`, còn track `4/6` đổi ID từ frame `11→12`; sau sửa, tốc độ lớn nhất giảm xuống `0,990/1,135 m/s`. Với sequence 05, track `3/8` đổi ID từ frame `14→15`; sau sửa, tốc độ lớn nhất giảm xuống `0,964/7,748 m/s`.
- Một lần đổi ý khi thấy số liệu mới: ban đầu tôi xem cờ cao như một dấu hiệu lỗi chắc chắn; sau đối chiếu kết quả review và nhật ký, tôi giữ các cảnh báo chưa có nhận xét riêng ở trạng thái `Hold` thay vì tự đổi thành `Sai`. Kết quả sequence 01 có độ lệch calibration ở cam03 nhưng số đo không đủ để tự chốt nguyên nhân; sequence 05 cam01 cũng vậy.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: calibration làm xe đỗ và xe chạy cùng bắt đầu lệch trong cùng đoạn frame. Ở sequence 01 cam03 frame `8–19`, xe đỗ/xe chạy lệch `18,71/20,53 px`. Đồng bộ thể hiện xe đỗ vẫn gần khớp trong khi xe chạy trượt nhiều hơn: sequence 03 cam05 frame `0–9`, xe đỗ `1,93 px`, xe chạy `12,48 px`, chênh trung vị `9,7 px`.

## 3. Bằng chứng

- Tôi tổng hợp và kiểm tra `qc6.csv`, [decision.md](../../ket-qua/decision.md) và [check_report.md](../../ket-qua/check_report.md), bảo đảm quyết định Release, Rework hay Hold đi kèm điều kiện rõ ràng.
- Phiếu QC6 gồm 15 dòng camera × sequence: **11 Release, 4 Hold**. Tất cả 4 dòng Hold nằm ở phạm vi cụ thể: sequence 01 cam03 frame `8–19`, track `3`; sequence 03 cam05 frame `0–9`; sequence 05 cam01 frame `12–19`.
- Kết quả thực hành có 8 cờ đã xem, trong đó 4 cờ được xác nhận đúng và 4 cờ chưa có kết luận nhị phân riêng. Trên phần có kết luận, precision là `4/4`; chưa đo recall. Holdout có 3 cờ đã xem, 2 cờ ID được xác nhận đúng và 1 cờ calibration vẫn chưa chốt.
- Tôi kiểm tra không có quyết định áp dụng cả sequence khi bằng chứng chỉ thuộc một camera hoặc track. Các sửa track được Release theo phạm vi đã sửa; phần camera chưa đủ bằng chứng vẫn giữ Hold.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Lỗi nhiều khả năng thuộc **đồng bộ thời gian** giữa camera và LiDAR: xe đỗ không phản ánh độ trễ chuyển động còn xe chạy bị trượt theo quỹ đạo. Mã gốc có thể là `SNS` hoặc `PRC`; phải mở frame xe đỗ/xe chạy liền kề để xác nhận.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Để sequence 05 là dữ liệu holdout khách quan. Sau khi khóa `lock-d27`, không được nới hoặc siết ngưỡng để vừa kết quả holdout; như vậy coach mới kiểm chứng ngưỡng đã chọn trước dữ liệu kiểm tra.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai khả năng là **đổi ID** giữa hai xe gần nhau hoặc **tọa độ/cuboid nhảy bất thường** trên cùng một track. Mở ảnh ở frame trước và sau bước nhảy, bật ID và theo dõi hai xe: nếu hai ID trao đổi vị trí là đổi ID; nếu một hộp dịch khỏi thân xe mà ID không đổi là lỗi cuboid/tọa độ.
