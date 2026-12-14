# Báo cáo cá nhân — Cao Quang Linh (2A202603050)

## 1. Thông tin thành viên

- Họ tên: Cao Quang Linh
- MSSV: 2A202603050
- Email: chưa cập nhật trong TEAM.md
- Bí danh và vai trò: P1, phụ trách chọn ngưỡng phát hiện lỗi, ghi căn cứ cho từng ngưỡng và chốt cấu hình trước khi nhóm chạy sequence 05.

## 2. Phần việc phụ trách và đóng góp cụ thể

**Chọn ngưỡng cho xe đang chạy.** Tôi dùng dữ liệu của 41 track trong sequence 01–04. Có 25 track có tốc độ trung vị từ 0 đến 0,75 m/s và 16 track còn lại từ 6,77 đến 13,36 m/s. Tôi chọn `moving_speed_ms: 1.0` vì mốc này nằm giữa hai nhóm. Sau khi tách xe đỗ và xe chạy, tôi xét chênh lệch độ lệch hình chiếu giữa hai nhóm trên cùng camera và frame. Trong 240 cặp camera–frame, phân vị 95 của chênh lệch là 4,47 px. Tôi chốt `moving_px: 6.0`; có 10 cặp vượt mức này.

**Một lần tôi đổi ý.** Ban đầu tôi cân nhắc đặt `size_cv` ở 0,02. Khi rà bảng sequence 03, tôi thấy track 4 và 6 có hệ số biến thiên kích thước lần lượt là 0,0208 và 0,0210. Trên cả bốn sequence, 40/41 track có hệ số từ 0,0210 trở xuống, còn một track đạt 0,1111. Tôi chọn `size_cv: 0.05`. Với cấu hình này, luật kiểm tra từng frame sẽ gắn cờ khi một kích thước lệch hơn 10% so với trung vị ba frame đầu.

**Đối chiếu một cờ với kết quả review.** Tôi rà căn cứ của cờ `size_drift` ở sequence 01, track 3, cam01. Từ frame 9 sang 10, chiều dài hộp tăng từ 4,35 m lên 5,44 m (+25%), trong khi số điểm LiDAR trong hộp giảm từ 358 xuống 352. Hai số đo chiều dài giải thích được vì sao luật bật cờ từ frame 10. P5 trực tiếp review trên CVAT. Phiếu cuối giữ **Hold** cho track 3 ở frame 10–19 vì chưa có kết luận riêng về việc hộp có sai nhãn hay không. [Quyết định bàn giao](../../ket-qua/decision.md)

**Phân biệt lỗi calibration và lỗi đồng bộ.** Tôi so xe đỗ và xe chạy trên cùng camera, trong cùng đoạn frame. Ở sequence 01, cam03, frame 8–19, cả xe đỗ và xe chạy đều lệch lớn (18,71 và 20,53 px), nên tôi ưu tiên kiểm tra calibration. Ở sequence 03, cam05, frame 0–9, xe đỗ chỉ lệch 1,93 px trong khi xe chạy lệch 12,48 px. Với mẫu thứ hai, tôi ưu tiên kiểm tra độ trễ giữa camera và LiDAR. [Báo cáo kiểm tra](../../ket-qua/check_report.md)

Sau khi P5 xác nhận lỗi, tôi trực tiếp sửa yaw track 2 ở sequence 03 trong frame 6–9. P2 nối lại ID track 4/6 ở sequence 03, frame 12–19. P3 nối lại ID track 3/8 ở sequence 05, frame 15–19. [Nhật ký sửa trên CVAT](../../ket-qua/correction_log.csv)

## 3. Bằng chứng

- Tôi ghi các giá trị ngưỡng và lý do lựa chọn trong cấu hình CP2. Nhóm ghi nhận mốc khóa `lock-d27` tại commit `e0df103`. [Cấu hình ngưỡng](../../ket-qua/thresholds.yaml) · [Báo cáo nhóm](group_report.md)
- Có thể kiểm lại hai track khiến tôi cân nhắc lại ngưỡng kích thước trong [bảng track của sequence 03](../../ket-qua/track_health_03.csv). Với track 3 của sequence 01, khoảng bị gắn cờ và quan sát ở frame 9–10 nằm trong [bảng cờ](../../ket-qua/flags_01.csv) và [nhật ký kiểm tra](../../ket-qua/audit_log.csv).

## 4. Exit ticket

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?** Tôi nghi camera và LiDAR lệch thời điểm ghi nhận. Trong khoảng trễ đó, xe chạy đã đổi vị trí còn xe đỗ vẫn ở chỗ cũ. Mã dự kiến là `SNS` nếu lệch từ khâu thu nhận, hoặc `PRC` nếu ghép sai timestamp khi xử lý.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?** Sequence 05 dùng để đánh giá bộ ngưỡng đã chọn từ sequence 01–04. Nếu tôi chỉnh ngưỡng sau khi thấy cờ ở sequence 05 thì kết quả đã chịu ảnh hưởng của chính dữ liệu dùng để đánh giá.
3. **Xe con bị gắn cờ `implied_speed` ở 80 m/s. Một lượt mở ảnh giúp phân biệt hai nguyên nhân thế nào?** Tôi dùng vị trí và ID ở frame trước làm mốc, rồi mở frame xảy ra bước nhảy trên camera thấy rõ cả hai xe và bật ID. Nếu hai hộp vẫn bám thân xe nhưng hai ID đổi chỗ, tôi kiểm tra lỗi đổi ID. Nếu ID của xe bên cạnh vẫn đúng còn hộp đang xét nhảy khỏi thân xe, tôi kiểm tra tọa độ tâm cuboid.
