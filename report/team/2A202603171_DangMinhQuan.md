# Báo cáo cá nhân — Đặng Minh Quân (2A202603171)

## 1. Thông tin thành viên

- Họ tên: Đặng Minh Quân
- MSSV: 2A202603171
- Email: minhquandl13@gmail.com
- Bí danh & vai trò trong nhóm: `P2` · Người chạy lệnh. Chạy bảng sức khỏe track và bộ sáu luật cho sequence 01–04, chạy sequence 05 đúng một lần sau khi khóa ngưỡng, giữ nguyên tên tệp nộp; đối chiếu bản lưu kỹ thuật của các sửa theo chỉ định; chạy công cụ demo điểm cộng trên sequence 01–04 và đối chiếu kết quả với bảng cờ.

## 2. Phần việc phụ trách và đóng góp cụ thể

- Số liệu nền tôi chạy ra: bốn bảng `track_health_01..04.csv` gồm 10, 10, 10 và 11 track (tổng 41 track) bằng `python -m labkit --health`. Ngưỡng do P1 chốt trong `thresholds.yaml`; tôi giữ `calib_deg: 0.5` (≈ 8,73 px ở tiêu cự 1000 px) và không nới hay siết ngưỡng sau khi khóa tag `lock-d27` tại commit `e0df103`.
- Bộ sáu luật trên sequence 01–04 cho số cờ lần lượt **2, 0, 4, 2** trong `flags_01..04.csv`. Sequence 02 không có cờ: trung vị lệch xe đỗ/chạy của ba camera là 1,70/2,31 px (cam01), 1,60/3,06 px (cam03), 2,07/2,50 px (cam05).
- Một cờ tôi theo dõi ở phần kỹ thuật: holdout sequence 05, track 3 và 8, cờ `implied_speed` 95/91 m/s ở frame 14–15. Sau khi P5 xác nhận đổi ID và assistant nối lại ID từ frame 15–19, tốc độ lớn nhất đọc lại từ nhãn đã lưu là **0,964/7,748 m/s**; phạm vi sửa gồm 10 cuboid. Việc xem ảnh trực tiếp trên CVAT do P5 đảm nhận; tôi đối chiếu số trước/sau trong `review_changes.csv` và bản đọc lại trong `correction_log.csv`. Tôi không chạy lại detector holdout và không chỉnh giá trị cờ gốc.
- Một lần tôi đổi ý khi thấy số liệu mới: bản lịch sử đầu tiên (11 dòng `reviewer=AI`) có vẻ cho precision cao; sau khi đối chiếu kết quả review người và nhãn đã lưu, nhóm chốt **4 đúng xác nhận/8 đã xem**, 0 sai được xác nhận, 4 cờ chưa có kết luận nhị phân riêng. Tôi không xếp bốn cờ còn lại thành sai, và cũng không dùng tỷ lệ 8/8 của bản AI làm precision cuối của người kiểm.
- Dấu hiệu tin nhất để phân biệt calibration và đồng bộ: so xe đỗ với xe chạy trên cùng camera, cùng đoạn frame. Sequence 01 cam03 frame 8–19 cả hai nhóm cùng lệch 18,71/20,53 px, phù hợp hướng calibration. Sequence 03 cam05 frame 0–9 xe đỗ chỉ 1,93 px còn xe chạy 12,48 px, chênh 9,7 px, phù hợp hướng đồng bộ.

## 3. Bằng chứng

- Lệnh và đầu ra tôi giữ trong `ket-qua/`: `track_health_01..04.csv`, `flags_01..04.csv`, `flags_holdout.csv`, `thresholds.yaml`; số liệu trước/sau sửa ở `correction_log.csv` và `review_changes.csv`.
- Phần demo điểm cộng: tôi chạy `ket-qua/tinh-nang/cvat_audit_copilot.py` trên sequence 01–04. Công cụ khoanh **22/240** ô camera–frame (seq01 12/60, seq03 10/60), hàng đợi đề xuất **11** cặp so với 11 lượt của cách cũ — chưa chứng minh được giảm lượt mở ảnh. Các ước lượng `−0,90°`, `+210 ms`, IoU 0,038 chỉ là giá trị tham khảo, chưa được nghiệm thu thành hiệu chỉnh cảm biến. Công cụ này không chạy trên sequence 05.
- Tổng hợp nhóm: thực hành 4 đúng/8 đã xem; holdout 2 đúng/3 đã xem; QC6 11 Release, 4 Hold; quỹ 23/30 lượt, còn 7.

## 4. Exit ticket

1. **Xe đỗ khớp ảnh nhưng xe chạy lệch 10 px. Lỗi nhiều khả năng ở đâu, mã nguyên nhân gì?**
   - Trả lời: Nhiều khả năng là lệch đồng bộ thời gian giữa camera và LiDAR: xe đỗ đứng yên nên không lộ độ trễ, còn xe chạy đã dịch chuyển trong khoảng trễ đó. Mã gốc dự kiến `SNS` (lệch khâu thu nhận) hoặc `PRC` (ghép timestamp sai khi xử lý). Cần mở thêm frame liền kề để xác nhận trước khi chốt nguyên nhân.
2. **Vì sao phải khóa ngưỡng trước khi chạy sequence 05?**
   - Trả lời: Sequence 05 là holdout dùng để kiểm tra bộ ngưỡng đã chọn từ sequence 01–04. Nếu xem cờ ở sequence 05 rồi quay lại chỉnh ngưỡng cho vừa, kết quả đánh giá không còn khách quan. Tag `lock-d27` ghi lại đúng bộ ngưỡng được dùng; sau tag không được nới hay siết ngưỡng và không chạy lại detector holdout.
3. **Cờ `implied_speed` báo 80 m/s ở một xe con. Hai nguyên nhân có thể, và một lượt mở ảnh để phân biệt.**
   - Trả lời: Hai khả năng là (1) đổi ID giữa hai track gần nhau qua frame liên tiếp, hoặc (2) cuboid nhảy sai tọa độ/timestamp trên cùng một xe. Mở một lượt ảnh tại frame xảy ra bước nhảy, bật hiển thị ID và theo dõi cả hai xe: nếu hai ID trao đổi vị trí giữa hai xe là đổi ID; nếu một hộp dịch khỏi thân xe trong khi ID giữ nguyên là lỗi tọa độ/nhãn.
