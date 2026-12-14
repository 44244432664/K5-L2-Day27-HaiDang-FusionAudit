# Kiểm tra hồ sơ sau sửa theo chỉ định người · Day27

- Người kiểm/nguồn kết luận: Nguyễn Hải Đăng(P5); P1 sửa yaw track 2 ở sequence 03. P2 nối lại ID track 4/6 ở sequence 03. P3 nối lại ID track 3/8 ở sequence 05.
-30 cuboid đổi đúng phạm vi: yaw2seq03 f6–9 (4), ID4/6seq03 f12–19 (16), ID3/8seq05 f15–19 (10). Đọc lại CVAT khớp, các track/thuộc tính khác giữ nguyên;5job Completed.
- Maxspeed sau sửa:seq 03 track 4/6=0,990/1,135 m/s;seq 05 track 3/8=0,964/7,748 m/s. Đây là tính trực tiếp từ nhãn đã lưu, không chạy lại detector holdout.
- Ngưỡng và mã detector giữ nguyên commit khóae0df103; camera/track/frame/luật/giá trị cờ gốc giữ nguyên. Chỉ updated checked/correct theo xác nhận người.
- Quỹ23/30 bộ, phân bổ5,3,6,4,5; sửa tọa độ không thêm lượt mở ảnh.
- Cờ thực hành:4 đúng xác nhận/8 đã xem,4 chưa kết luận nhị phân; holdout:2 đúng xác nhận/3 đã xem,1 chưa kết luận. Không tự gán cờ còn lại là sai.
- QC6:11 Release có điều kiện,4 Hold; các Hold có phạm vi/điều kiện cụ thể, không ghi người chưa review.
- Đã đồng bộ nhật ký, báo cáo, slide. Snapshot/receipt thô chỉ lưu local; không đưa ảnh hoặc annotation vào Git.
- Bản hoàn thiện vẫn chưa commit/push; trình bày và từng người tự nộpLMS cần xác nhận theo thực tế.

Kiểm lại bằng `python -B -m labkit --checkpoint submit` và `git diff --check`. Slide tạo bằng `python scripts/build_presentation.py`. Bằng chứng: [correction_log.csv](correction_log.csv), [review_history.md](review_history.md).
