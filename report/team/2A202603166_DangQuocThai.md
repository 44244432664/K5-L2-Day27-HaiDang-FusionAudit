# Báo cáo cá nhân — Đặng Quốc Thái (2A202603166)

## 1. Thông tin thành viên

- Họ tên: Đặng Quốc Thái
- MSSV: 2A202603166
- Email: quocthai290103@gmail.com
- Bí danh & vai trò trong nhóm: `P3` · Trưởng nhật ký; quản lý quỹ 30 lượt xem CVAT, đối chiếu người xem, người xác nhận và người thực hiện sửa, đồng thời nối lại ID track `3/8` ở sequence 05 theo chỉ định của P5.

## 2. Phần việc phụ trách và đóng góp cụ thể

- Ngưỡng đã đề xuất và con số làm căn cứ: vai trò chính của tôi là quản lý nhật ký, không chốt cấu hình ngưỡng. Khi đối chiếu các ngưỡng đã khóa trong [thresholds.yaml](../../ket-qua/thresholds.yaml), tôi ghi nhận `calib_deg: 0.5` tương đương khoảng `8,73 px` ở `fx=1000 px`, `moving_px: 6.0`, `v_max_car_ms: 50` và `size_cv: 0.05` là các căn cứ đã được P1/P2 cung cấp; các ngưỡng không thay đổi sau khi khóa tag `lock-d27`.
- Một cờ đã xem trên CVAT (seq / frame / track / camera, đúng hay sai, vì sao): tôi không trực tiếp thay P5 làm reviewer. Trong nhật ký và báo cáo sửa, P5 xác nhận track `3/8` của `sequence_05`, frame `14–15`, `cam05` bị đổi ID; P5 trực tiếp review và tôi thực hiện nối lại ID từ frame `15–19`. Sau lưu, tốc độ lớn nhất đọc lại giảm từ `94,592/90,895 m/s` xuống `0,964/7,748 m/s`, đồng thời giữ nguyên giá trị cờ holdout gốc.
- Một lần đổi ý khi thấy số liệu mới: ban đầu nhật ký lượng tử có 11 dòng AI chưa phản ánh đủ nhận xét của người. Khi P5 review 23 bộ và xác nhận các lỗi yaw/ID cụ thể, tôi cập nhật nhật ký theo kết luận người thay vì ghi mọi cờ cao là đúng hoặc sai. Tôi cũng không tính track 90 là sai hoặc cờ calibration/đồng bộ còn Hold là sai; chúng được giữ đúng mức bằng chứng.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: đối chiếu xe đỗ với xe chạy trên cùng camera và cùng đoạn frame. Calibration có xu hướng làm cả hai nhóm đều lệch: `sequence_01 cam03` frame `8–19` có lệch xe đỗ/xe chạy `18,71/20,53 px`. Đồng bộ có đặc trưng xe đỗ gần khớp còn xe chạy trượt: `sequence_03 cam05` frame `0–9` có xe đỗ `1,93 px`, xe chạy `12,48 px`, chênh trung vị `9,7 px`.

## 3. Bằng chứng

- Các dòng đã ghi / phụ trách trong `ket-qua/` (`thresholds.yaml`, `audit_log.csv`, `flags_0N.csv`, `qc6.csv`, `decision.md`, `present.pdf`): tôi là người trưởng nhật ký và quản lý quỹ trong [audit_log.csv](../../ket-qua/audit_log.csv), đối chiếu bản ghi người xem, người xác nhận và người sửa. Quỹ cuối là **23/30 bộ sequence/frame/camera duy nhất**; phân bố sequence 01–05 là `5, 3, 6, 4, 5`, còn `7` lượt.
- Tôi đối chiếu hàng sửa với [correction_log.csv](../../ket-qua/correction_log.csv) và [review_changes.csv](../../ket-qua/review_changes.csv). Đối với sửa P3 phụ trách, sequence 05 track `3/8` được nối lại từ frame `15–19`, đọc lại `10` cuboid đã gắn lại đúng và không chạy lại detector holdout.
- Tôi cập nhật bản ghi quỹ theo quy tắc P5 xem lại bộ đã có thì không cộng lượt trùng; các thao tác sửa tọa độ hoặc đọc lại bản lưu không tự cộng lượt mở ảnh.
- Kết quả hồ sơ bàn giao gồm **4 cờ đúng/8 đã xem ở thực hành**, **2 cờ ID đúng/3 đã xem ở holdout** và [qc6.csv](../../ket-qua/qc6.csv) ghi **11 Release, 4 Hold**. Kết luận và điều kiện chi tiết được giữ trong [decision.md](../../ket-qua/decision.md), không suy ra recall 100% hoặc quy tất cả mục Hold thành cờ sai.

## 4. Exit ticket (3 câu)

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Nhiều khả năng là **đồng bộ thời gian** giữa camera và LiDAR: xe đỗ không bị ảnh hưởng rõ bởi độ trễ còn xe chạy đã dịch vị trí trong khoảng trễ đó. Mã nguyên nhân có thể là `SNS` nếu lỗi ở khâu thu nhận cảm biến, hoặc `PRC` nếu ghép timestamp/xử lý dữ liệu sai; cần mở xe đỗ và xe chạy trên cùng frame để chốt.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Sequence 05 là holdout dùng để kiểm tra khách quan ngưỡng đã chọn từ sequence 01–04. Sau khi khóa `lock-d27`, commit `e0df103`, nếu quay lại nới hoặc siết ngưỡng để phù hợp cờ holdout thì kết quả đánh giá không còn độc lập; vì vậy phải giữ nguyên cấu hình và giữ nguyên cờ gốc.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai khả năng là **đổi ID** giữa hai xe gần nhau hoặc **cuboid/tọa độ nhảy bất thường** trên cùng một track. Mở một frame trước và một frame sau bước nhảy, bật hiển thị track ID: nếu hai ID trao đổi xe thì là đổi ID; nếu một hộp tách khỏi thân xe còn ID không đổi thì là lỗi tọa độ/cuboid.
