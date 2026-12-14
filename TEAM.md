# Team · Day 27

## Thông tin nhóm

- Tên nhóm (mã nhóm): HaiDang
- Lớp / Level: K5-L2
- Nhánh thực hiện: chốt tại lớp (A Cơ bản / B Vững / C Giỏi)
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

Chia sequence 01–04 cho các máy: một sequence chỉ nằm trên một máy CVAT; ai mở ảnh của sequence nào thì sang máy đó. Phân công dự kiến: seq01 → P1, seq02 → P2, seq03 → P3, seq04 → P4 (điều chỉnh khi chia máy thực tế). Trưởng nhật ký là người duy nhất ghi `audit_log.csv` để quỹ 30 lượt không bị đếm trùng.

## Ghi nhận T1 · Ba nhân chứng (frame 0, sequence 01)

Lượt mở ảnh làm quen trong task `D27-HaiDang-seq01`, frame 0, không tính vào quỹ 30 lượt. Mục này cập nhật sau khi mở CVAT:

- Xe đỗ track: chờ xem ở CVAT frame 0; ghi `track_id` và mức cuboid khớp với điểm LiDAR trên ảnh.
- Xe chạy track: chờ xem ở cùng frame 0; ghi `track_id` và mức cuboid khớp với thân xe trên ảnh.
- Nhân chứng đang bất đồng (nếu có): chưa xác định; nếu điểm LiDAR, ảnh camera và cuboid lệch nhau ở frame 0, ghi camera liên quan và khoảng lệch quan sát được ở đây.

## Cá nhân

Mỗi thành viên tạo một báo cáo riêng trong `report/team/` theo dạng:

```text
report/team/MSSV_HoTen.md
```

Ví dụ: `report/team/2A20260001_NguyenVanAn.md`.
