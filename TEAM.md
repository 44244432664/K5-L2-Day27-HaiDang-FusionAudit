# Team · Day 27

## Thông tin nhóm

- Tên nhóm (mã nhóm): HaiDang
- Lớp / Level: K5-L2
- Nhánh thực hiện: A · Cơ bản
- Repo nhóm: `K5-L2-DAY27-HaiDang-FusionAudit`
- URL fork public: https://github.com/44244432664/K5-L2-Day27-HaiDang-FusionAudit

## Thành viên

Điền đầy đủ thành viên (4–5 người). Dùng cột `Bí danh` (`P1` … `P5`) khi ghi cột `reviewer` trong `ket-qua/audit_log.csv`.

| STT | Họ tên | MSSV | Email | Bí danh | Vai trò |
| --: | ------ | ---- | ----- | ------- | ------- |
|   1 | Cao Quang Linh | 2A202603050 |  | P1 | Trưởng guideline (chốt ngưỡng `thresholds.yaml`, ghi lý do từ phân bố) |
|   2 | Đặng Minh Quân | 2A202603171 |  | P2 | Người chạy lệnh (`labkit`, `fusion_checks_l2.py`, giữ tên tệp) |
|   3 | Đặng Quốc Thái | 2A202603166 |  | P3 | Trưởng nhật ký (`audit_log.csv`, giữ quỹ 30 lượt) |
|   4 | Nguyễn Tuấn Hưng | 2A202603199 |  | P4 | Trưởng QC (`qc6.csv`, kiểm mỗi nhận định có một con số) |
|   5 | Nguyễn Hải Đăng | 2A202603190 |  | P5 | Điều phối (giữ giờ, 5 slide; kiêm reviewer chốt hồ sơ trước khi nộp) |

Chia sequence 01–04 cho các máy: một sequence chỉ nằm trên một máy CVAT; ai mở ảnh của sequence nào thì sang máy đó. Phân công dự kiến: seq 01 → P1, seq 02 → P2, seq 03 → P3, seq 04 → P4 (điều chỉnh khi chia máy thực tế). Trưởng nhật ký là người duy nhất ghi `audit_log.csv` để quỹ 30 lượt không bị đếm trùng.

## Ghi nhận T1 · Ba nhân chứng (frame 0, sequence 01)

Lượt mở ảnh làm quen trong task `D27-HaiDang-seq01`, frame 0, không tính vào quỹ 30 lượt. Hai track gợi ý từ labels.json là track 1 (tâm cuboid dịch 0,03 m trên mặt phẳng XY từ frame 0 đến 19) và track 7 (24,82 m trong cùng 1,9 s). Nguyễn Hải Đăng đã đối chiếu ảnh cam01 của job này với cuboid chiếu lại từ calibration.

- Xe đỗ, track 1. Tại frame 0 có 276 điểm LiDAR trong cuboid (biên 0 m). Trên cam01, tâm hình chiếu cách tâm detection 2D mô phỏng gần nhất 0,96 px.
- Xe chạy, track 7. Cùng frame và cam01, cuboid chứa 282 điểm LiDAR (biên 0 m) và độ lệch tâm là 0,78 px.
- Cách nhóm kiểm lại số liệu đã được gợi ý: dùng `points_in_box(..., margin=0)` và `residuals` trong bộ script Day 27. Trên CVAT, mở frame 0, chọn cam01, đối chiếu điểm LiDAR và đường viền cuboid với thân của từng xe, rồi ghi nhận xét trực quan.
- Trên cam01, tìm track 1 ở bên phải ảnh (khung chiếu x=1378–1860, y=523–735 px) và track 7 ngay bên phải tâm ảnh (x=990–1079, y=519–585 px). [Mở frame 0 của job 100](http://localhost:8080/tasks/97/jobs/100?frame=0)
- Đối chiếu bằng số cho thấy cả hai cuboid chứa điểm LiDAR và có tâm hình chiếu cách tâm detection mô phỏng dưới 1 px. Biên hộp track 1 bám vùng xe đỏ. Hộp track 7 nằm ở vùng có xe che chồng, nên chỉ đánh giá được một phần đường viền.

## Cá nhân

Mỗi thành viên tạo một báo cáo riêng trong `report/team/` theo dạng:

```text
report/team/MSSV_HoTen.md
```

Ví dụ: `report/team/2A20260001_NguyenVanAn.md`.

## Review người cuối cùng · 14/12/2026

Nguyễn Hải Đăng(P5), tài khoảnCVAT local Luma, đã review job 55–59 và xác nhận23 lượt theo phiếu. Máy review chạyCVAT2.84.0; các link task97–100 ởT1 là lịch sử máy chuẩn bị trước. Máy review hiện tại: seq 01→[job 55](http://localhost:8080/tasks/55/jobs/55), 02→[job 56](http://localhost:8080/tasks/56/jobs/56), 03→[job 57](http://localhost:8080/tasks/57/jobs/57), 04→[job 58](http://localhost:8080/tasks/58/jobs/58), 05→[job 59](http://localhost:8080/tasks/59/jobs/59). Cả5job Completed.

Người kiểm cho biết một box sai đã được sửa. Lịch sử xác nhận track 5seq04 được thu từ 9,50 m còn 4,722–4,896 m trên 20 frame nội suy; track 90 bị xóa và track 2seq05 chỉnh nhỏ. Xem [review_history.md](ket-qua/review_history.md); không tự xác nhận toàn bộ11 cờ từ Completed.

## Sửa bổ sung theo kết luận người

P5 xác nhận yaw/IDseq03 và IDseq05; assistant đã sửa theo chỉ định, có đọc lạiCVAT. Reviewer vẫnP5; người thực thi sửa bổ sung làassistant.30 cuboid thay đổi đúng phạm vi, không thêm lượt mở ảnh. Hiện4 đúng/8 cờ thực hành đã xem,2 đúng/3 cờ holdout đã xem; QC6=11 Release,4 Hold. Chi tiết trong ket-qua/review_history.md và correction_log.csv.
