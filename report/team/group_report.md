# Báo cáo nhóm · Day 27

## 1. Thông tin nhóm

- Tên nhóm: HaiDang
- Nhánh thực hiện: A · Cơ bản, dùng 6 luật có sẵn trong `scripts/fusion_checks_l2.py`.
- Repo: https://github.com/44244432664/K5-L2-Day27-HaiDang-FusionAudit
- Tag khóa ngưỡng: `lock-d27`, commit `e0df103`.
- Thành viên và vai trò: Cao Quang Linh — guideline/ngưỡng; Đặng Minh Quân — chạy kiểm tra; Đặng Quốc Thái — nhật ký; Nguyễn Tuấn Hưng — QC; Nguyễn Hải Đăng — điều phối và review cuối. Chi tiết trong [TEAM.md](../../TEAM.md).

## 2. Ngưỡng và kết quả thực hành

Ngưỡng được chọn từ **41 track** của sequence 01–04, giữ `calib_deg: 0.5` (khoảng `8,73 px` tại `fx=1000 px`). Các tham số chính gồm `calib_min_frames: 3`, `moving_px: 6.0`, `moving_speed_ms: 1.0`, `size_cv: 0.05`, `yaw_jump_deg: 120`, `v_max_car_ms: 50`, `no_support_frames: 3`, `min_points: 10`. Lý do và phân bố nằm trong [thresholds.yaml](../../ket-qua/thresholds.yaml); ngưỡng không thay đổi sau khi khóa.

Số cờ ở sequence 01–04 lần lượt là **2, 0, 4, 2**. Sau review có **4 cờ đúng được xác nhận/8 đã xem**, **0 cờ sai được xác nhận**, **4 cờ chưa có kết luận nhị phân riêng**. Các cờ đúng gồm kích thước track 5 của sequence 04, yaw track 2 và hai cờ ID track 4/6 của sequence 03. Precision trên phần đã có kết luận là **4/4**; chưa đủ kết luận precision của toàn bộ 8 cờ và chưa đo recall.

- Sequence 01: `cam03`, frame 8–19 có độ lệch xe đỗ/chạy `18,71/20,53 px`, gợi ý calibration; track 3 có chiều dài tăng `4,35→5,44 m`. Hai mục còn Hold vì chưa đủ bằng chứng kết luận riêng sau kiểm tra.
- Sequence 02: không có cờ; trung vị xe đỗ/chạy của ba camera nằm trong `1,60–3,06 px`. Đã kiểm mẫu cả ba camera; Release theo số đo và phạm vi đã kiểm, không suy ra recall 100%.
- Sequence 03: `cam05`, frame 0–9 có độ lệch xe đỗ/chạy `1,93/12,48 px`, chênh lệch theo luật `9,7 px`, gợi ý đồng bộ nhưng chưa đủ kết luận riêng. Yaw track 2 và ID track 4/6 đã được xác nhận và sửa.
- Sequence 04: track 5 dài `9,50 m` đã được thu về `4,722–4,896 m` trên đủ 20 frame nội suy, CV chiều dài `0,00862`; track 90 đã bị xóa, nguyên nhân của cảnh báo này chưa được chốt riêng.

Nguyễn Hải Đăng đã review năm sequence trên CVAT. Quỹ dùng **23/30 bộ sequence/frame/camera duy nhất**, phân bổ sequence 01–05 là **5, 3, 6, 4, 5**, còn **7 lượt**; mỗi sequence không quá 10 lượt, mỗi track chính không quá 3 lượt. Các ảnh xem lại không tính thêm. Chi tiết trong [audit_log.csv](../../ket-qua/audit_log.csv), [human_review_results.csv](../../ket-qua/human_review_results.csv) và [check_report.md](../../ket-qua/check_report.md).

## 3. Holdout và kết quả sau sửa

Sequence 05 chạy một lần sau khi khóa ngưỡng, phát hiện 3 cờ: `calib_step` tại `cam01`, frame 12–19, `0,75°`; `implied_speed` tại track 3 và 8, frame 14–15, lần lượt `95/91 m/s`. Sau review, **hai cờ ID được xác nhận đúng/3 cờ đã xem**; cờ calibration còn chưa đủ kết luận. Precision phần có kết luận là **2/2**. Giữ nguyên giá trị cờ gốc trong [flags_holdout.csv](../../ket-qua/flags_holdout.csv), không chạy lại detector hay chỉnh ngưỡng.

| Sequence | Đối tượng | Sửa đã lưu | Kiểm tra sau sửa |
|---|---|---|---|
| 03 | Track 2 | Yaw frame 6–9 khớp track 10, từ `0` về `−π` | Yaw khớp tham chiếu trên cả 20 frame |
| 03 | Track 4/6 | Nối lại ID từ frame 12–19 | Tốc độ lớn nhất giảm từ `84,458/84,444` xuống `0,990/1,135 m/s` |
| 05 | Track 3/8 | Nối lại ID từ frame 15–19 | Tốc độ lớn nhất giảm từ `94,592/90,895` xuống `0,964/7,748 m/s` |

P1 sửa yaw track 2 ở sequence 03. P2 nối lại ID track 4/6 ở sequence 03. P3 nối lại ID track 3/8 ở sequence 05. Các sửa yaw/ID tác động đúng **30 cuboid**; đọc lại dữ liệu đã lưu khớp, các track ngoài phạm vi giữ nguyên và cả 5 job đã Completed. Số vận tốc sau sửa được tính trực tiếp từ nhãn, không phải chạy lại detector holdout. Bản sửa kích thước sequence 04 và chỉnh nhỏ track 2 của sequence 05 được giữ nguyên.

## 4. Quyết định bàn giao

[qc6.csv](../../ket-qua/qc6.csv) có **15 dòng camera × sequence: 11 Release có điều kiện, 4 Hold**. Phần kích thước, yaw và ID đã xử lý được Release theo phạm vi sửa; các cảnh báo chưa đủ bằng chứng được giữ riêng:

| Sequence | Phạm vi Hold | Điều kiện chốt quyết định |
|---|---|---|
| 01 | cam01, track 3 từ frame 10 | Kết luận riêng về độ bám cuboid và thay đổi chiều dài |
| 01 | cam03, frame 8–19 | Kết luận riêng về độ lệch camera bằng xe đỗ và xe chạy |
| 03 | cam05, frame 0–9 | Kết luận riêng về đồng bộ camera–LiDAR |
| 05 | cam01, frame 12–19 | Kết luận riêng về bước nhảy calibration |

Các mục trên đã được kiểm tra nhưng chưa phân biệt rõ không có lỗi hay chưa đủ bằng chứng, nên không tự tính là cờ sai. Quyết định giới hạn theo camera/track và đoạn frame; không Hold cả sequence. Chi tiết trong [decision.md](../../ket-qua/decision.md).

## 5. Đóng góp và hồ sơ nộp

Cao Quang Linh phụ trách giải thích ngưỡng và số đo. Đặng Minh Quân phụ trách kết quả chạy luật, holdout và phần kỹ thuật của demo. Đặng Quốc Thái đối chiếu nhật ký xem, nhật ký sửa và quỹ lượt. Nguyễn Tuấn Hưng theo dõi bốn mục Hold và cập nhật QC6 theo kết luận của Nguyễn Hải Đăng. Đăng đã trực tiếp review và xác nhận các lỗi yaw/ID nêu trên, đồng thời phụ trách chốt hồ sơ và trình bày. Mỗi thành viên hoàn thiện báo cáo cá nhân của mình. [Phân công và hồ sơ đối chiếu](../../TEAM.md#phân-công-rà-soát-và-bàn-giao)

Bộ trình bày gồm **5 slide chính và 1 slide demo** trong [present.pdf](../../ket-qua/present.pdf). Phần điểm cộng có [3 thẻ tính năng](../../ket-qua/cvat_features.md), công cụ chạy trên sequence 01–04 và giao diện [audit_workbench.html](../../ket-qua/tinh-nang/audit_workbench.html). Công cụ khoanh `22/240` ô camera–frame nghi ngờ; hàng đợi vẫn là `11` lượt so với `11` lượt của cách cũ, chưa chứng minh giảm lượt xem. Góc `−0,90°` và độ trễ `+210 ms` là kết quả ước lượng, chưa phải hiệu chỉnh cảm biến được nghiệm thu.

Checkpoint `submit` đạt. Dữ liệu, ảnh và annotation thô giữ local; báo cáo chỉ dùng số tổng hợp. Việc trình bày/demo và từng thành viên nộp LMS thực hiện theo hạn của lớp.
