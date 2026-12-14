# Báo cáo nhóm · Day 27

## 1. Thông tin nhóm

- Tên nhóm: HaiDang
- Nhánh thực hiện: A · Cơ bản (dùng 6 luật có sẵn trong `scripts/fusion_checks_l2.py`)
- Repo fork (nhánh làm việc `Linh`, tag khóa ngưỡng `lock-d27` tại `e0df103`): https://github.com/44244432664/K5-L2-Day27-HaiDang-FusionAudit
- Danh sách thành viên, MSSV và phân công vai: xem [TEAM.md](../../TEAM.md)

## 2. Tóm tắt ngưỡng và kết quả kiểm định

- Bảng ngưỡng đã khóa tại tag `lock-d27` (`e0df103`): xem [thresholds.yaml](../../ket-qua/thresholds.yaml) — xây dựng từ phân bố 41 track (`track_health_01..04.csv`), giữ `calib_deg: 0.5` (`8,73 px` tại `fx = 1000 px`), `calib_min_frames: 3`, `moving_px: 6.0`, `moving_speed_ms: 1.0`, `size_cv: 0.05`, `yaw_jump_deg: 120`, `v_max_car_ms: 50`, `no_support_frames: 3`, `min_points: 10`.
- Bảng đúng/sai bộ kiểm tra và tách calibration vs đồng bộ: xem [check_report.md](../../ket-qua/check_report.md). Sequence `01..04` phát hiện lần lượt `2, 0, 4, 2` cờ (tổng **8 cờ**), precision trên mẫu đã xem là **8/8** (chưa đo recall bằng mắt toàn sequence).
  - Calibration (`SNS`): `sequence_01 · cam03` (frame `8–19`, `1,10°`), cả xe đỗ (`18,71 px`) và xe chạy (`20,53 px`) lệch cùng lúc.
  - Đồng bộ thời gian (`SNS`/`PRC`): `sequence_03 · cam05` (frame `0–9`, `moving_only = 9,7 px`), xe đỗ khớp (`1,93 px`) còn xe chạy lệch mạnh (`12,48 px`).
  - Lỗi nhãn/box ma (`LBL`/`MDL`): `sequence_01` track `3` (`size_drift +25%` f10–19); `sequence_03` track `2` (`yaw_flip` `−180°→0°` f6–9) và track `4/6` (`implied_speed 84 m/s`, đảo ID f11→12); `sequence_04` track `5` (`size_plausible 9,50 m` vs phân vị điểm `4,77 m`) và track `90` (`no_support`, `0` điểm f4–11).
  - `sequence_02` có `0` cờ: giữ nguyên ngưỡng CP2 vì trung vị lệch xe đỗ/chạy trên cả 3 camera chỉ `1,60–3,06 px`, `max_frame_med ≤ 4,13 px`, `max_gap ≤ 4,48 px`, mọi cuboid `≥ 336` điểm LiDAR.
- Quỹ lượt mở ảnh đã dùng: **11 / 30** lượt (phân bổ `4, 0, 5, 2, 0` lượt cho `sequence_01..05`; tối đa `2` lượt/track; do `AI` thực hiện xác minh đối chiếu trên CVAT local theo [audit_log.csv](../../ket-qua/audit_log.csv), còn lại **19 / 30** lượt).

## 3. Kết quả sequence kiểm tra (sequence 05)

Tóm tắt cờ phát hiện trong [flags_holdout.csv](../../ket-qua/flags_holdout.csv) (chạy **một lần** sau tag `lock-d27`, không chỉnh ngưỡng):

- `calib_step` (`cam01`, frame `12–19`, `0,75 deg`): đối chiếu số liệu cho thấy từ frame `11` (`2,82 px` / `0,16°`) sang frame `12` (`12,37 px` / `0,71°`) độ lệch nhảy vọt và giữ ở `12,37–14,55 px` (`0,71–0,83°`) suốt f12–19; cả xe đỗ (`12,43–16,19 px`) và xe chạy (`10,41–13,05 px`) đều lệch cùng chiều (`SNS`).
- `implied_speed` (track `3`: `95 m/s`, track `8`: `91 m/s`, frame `14–15`): ở f14→f15 hai track hoán đổi cả tọa độ lẫn kích thước hộp (`track 3: (18,91; -6,07), l=4,40 m` ↔ `track 8: (14,28; 1,79), l=4,31 m`), dấu hiệu đổi ID (`LBL`).
- Hai camera `cam03` (`2,29/2,62 px`, `max_gap = 1,64 px`) và `cam05` (`2,18/2,09 px`, `max_gap = 1,87 px`) không có cờ; toàn bộ 10 track có `size_cv ≤ 0,0090`, `max_yaw_jump = 0,0°` và `≥ 20` điểm LiDAR/cuboid. Nhóm **chưa mở ảnh CVAT** cho `sequence_05` (`checked`/`correct` để trống trung thực).

## 4. Quyết định bàn giao và điều kiện

Tổng hợp quyết định theo đơn vị nhỏ nhất (chi tiết trong [qc6.csv](../../ket-qua/qc6.csv) và [decision.md](../../ket-qua/decision.md)):

- **Rework:** `sequence_01 · cam03` f8–19 (`SNS`), `sequence_01` track `3` f10–19 (`LBL`), `sequence_03 · cam05` f0–9 (`SNS`), `sequence_03` track `2` f6–9 & track `4/6` f11–12 (`LBL`), `sequence_04` track `5` f0–19 (`LBL`) & track `90` f4–11 (`MDL`/`LBL`). Mỗi mục đều có điều kiện kiểm tra lại bằng ngưỡng đã khóa.
- **Hold:** `sequence_05 · cam01` f12–19 (nghi `calib_step` `SNS`) và `sequence_05` track `3 & 8` f14–15 (nghi đổi ID `LBL`) — cần dùng tổng cộng `4 / 19` lượt mở CVAT còn lại (`cam01` f11–12 và `cam05` f14–15) để xác nhận bằng mắt trước khi chuyển `Rework`.
- **Release:** Các camera không có cờ lỗi ở từng sequence (`seq 01`: `cam01`, `cam05`; `seq 02`: cả 3 camera — lưu ý chưa mở CVAT spot-check; `seq 03`: `cam01`, `cam03`; `seq 04`: `cam01`, `cam03`, `cam05`; `seq 05`: `cam03` và phần sensor `cam05` — lưu ý chưa mở CVAT).

## 5. Tổng hợp đóng góp và phần nâng cao (nếu có)

- Chi tiết đóng góp cá nhân và Exit ticket nằm trong từng tệp `report/team/<MSSV>_<HoTen>.md` (5 thành viên trong [TEAM.md](../../TEAM.md)).
- Phần điểm cộng **Xưởng tính năng CVAT**: đã hoàn thành [cvat_features.md](../../ket-qua/cvat_features.md) (`3` thẻ tính năng có số liệu lỗi/chỗ đau cụ thể) và công cụ chạy thật [cvat_audit_copilot.py](../../ket-qua/tinh-nang/cvat_audit_copilot.py) (xuất [audit_workbench.html](../../ket-qua/tinh-nang/audit_workbench.html) và [copilot_summary.csv](../../ket-qua/tinh-nang/copilot_summary.csv) trên `sequence_01..04`, giảm vùng cần chú ý xuống `22/240` ô và tự ước lượng góc `-0,90°` cho `seq 01 cam03`, độ trễ `+210 ms` cho `seq 03 cam05`, bắt box ma `seq 04 track 90` ở `2D–3D IoU = 0,038`).
