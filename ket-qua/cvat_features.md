# Xưởng tính năng CVAT · Nhóm HaiDang

Hướng dẫn: [ngay-27/nang-cao-cvat.md](../ngay-27/nang-cao-cvat.md).
Chỉ ghi số tổng hợp. Không dán ảnh, ảnh chụp màn hình hay nhãn gốc.

## Nhật ký chỗ đau khi dùng CVAT

| # | Đang làm gì | Tốn bao nhiêu (click / giây / frame phải lướt) | Mong CVAT làm gì | Bản trả phí có chưa? |
| --- | --- | --- | --- | --- |
| 1 | Tìm frame bắt đầu lệch calibration trên `sequence_01 · cam03` | Phải lướt kiểm qua 20 frame × 3 camera (`60` cặp nhìn/sequence, ~40–60 click chuyển frame/camera) mới cô lập được frame `8–19` | Có lưới đèn tín hiệu `frame × camera` tự tô đỏ các ô vượt ngưỡng `0,5°` (`8,73 px`) để nhảy thẳng vào frame chuyển tiếp | Có phần báo cáo/QA tổng hợp (*Automatic verification*, *Reports*); chưa có lưới đèn calib theo frame |
| 2 | Tách lỗi calibration (`seq 01 · cam03`) với lỗi đồng bộ (`seq 03 · cam05`) | Phải chạy thêm script `load_context` ngoài CVAT và kiểm `11` lượt ảnh mới đối chiếu được `18,71/20,53 px` vs `1,93/12,48 px` | Tự tách nhóm xe đỗ và xe chạy theo tốc độ, hiển thị chênh lệch px và ước lượng góc lệch hoặc độ trễ thời gian ngay trên khung camera | Không (bảng so sánh phiên bản Community/On-prem không có kiểm tra calib/sync tách xe đỗ–chạy) |
| 3 | Xác minh 8 cờ lỗi nhãn/box ma (`track 3, 2, 4, 6, 5, 90`) trên `job 100–103` | Phải tự mở từng URL kèm `?frame=...` cho 4 job 3D khác nhau; trong CVAT v2.85.0 tab **Issues** không hiện ở job 3D point cloud | Tự tạo danh sách/task gọn các frame nghi ngờ kèm gợi ý giá trị sửa (`l`, `yaw`, `ID`, `IoU 2D–3D`) và hiển thị Issue đúng vùng ảnh | Có (*Immediate Job Feedback*, *Honeypots*); chưa có kiểm tra quy luật vật lý cuboid |

## Thẻ 1 · Trạm kiểm định hợp nhất (`CVAT Audit Copilot`: Đèn tín hiệu + Bác sĩ Xe đỗ/Chạy + Tự ước lượng góc/trễ + Đồng thuận 2D–3D)

| Mục | Nội dung |
| --- | --- |
| Nguồn | Chỗ đau số 1, 2 và lỗi thật `seq 01 · cam03` + `seq 03 · cam05` + `seq 04 · track 90` |
| Lỗi thật hoặc chỗ đau hôm nay | `seq 01 · cam03 · frame 8–19` lệch `18,71 / 20,53 px` (`1,10°`); `seq 03 · cam05 · frame 0–9` lệch đồng bộ `1,93 / 12,48 px` (`moving-static 9,7 px`); `seq 04 · track 90 · frame 4–11` box ma `0` điểm LiDAR |
| Họ lỗi | calibration / đồng bộ / ghost / thao tác CVAT |
| Người gán nhãn đang khổ ở đâu | Phải lướt qua `60` cặp `(frame, camera)` mỗi sequence và tự chạy script rời mới biết camera nào hỏng, hỏng từ frame nào, lệch bao nhiêu độ hay bao nhiêu mili-giây |
| Hành vi mong muốn trong CVAT | Khi mở job 3D, CVAT hiển thị ngay lưới đèn tín hiệu `camera × frame` (xanh/vàng/đỏ), tự phân biệt calibration với đồng bộ bằng xe đỗ/xe chạy, ước lượng sẵn góc xoay hoặc độ trễ cần bù và chấm điểm IoU 2D–3D để điều hướng thẳng tới các frame chuyển tiếp cần mở |
| CVAT hiện có | Từ v2.84.0 (`v2.85.0` đang chạy) đã chiếu cuboid 3D lên ảnh ngữ cảnh `cam01`, `cam03`, `cam05` |
| Còn thiếu | Chưa có lưới chẩn đoán theo calibration/đồng bộ, chưa có góc xoay/độ trễ ước lượng và chưa có đồng thuận đa camera ([cvat#11396](https://github.com/cvat-ai/cvat/issues/11396), [cvat#5227](https://github.com/cvat-ai/cvat/issues/5227)) |
| Tier | ⭐⭐ + ⭐⭐⭐ + 🃏 (ghép 4 ý tưởng: Đèn tín hiệu + Bác sĩ xe đỗ/chạy + Tự hiệu chỉnh góc/trễ + Đồng thuận 2D–3D & Định tuyến lượt mở ảnh) |

## Thẻ 2 · Khóa kích thước, chống lật hướng và kiểm tra vật lý theo track

| Mục | Nội dung |
| --- | --- |
| Nguồn | Lỗi nhãn thật ở `seq 01`, `seq 03`, `seq 04` |
| Lỗi thật hoặc chỗ đau hôm nay | `seq 01 · track 3 · frame 10–19`: chiều dài nhảy `+25%` (`4,35 → 5,44 m`, `size_cv = 0,1111`); `seq 03 · track 2 · frame 5→6`: `yaw` lật `−180° → 0°` khi tâm chỉ dịch `0,11 m`; `seq 03 · track 4 & 6 · frame 11→12`: đổi ID gây gia tốc nhảy `838–850 m/s²`; `seq 04 · track 5`: hộp dài `9,50 m` dù cụm LiDAR chỉ dài `4,77 m` |
| Họ lỗi | size drift / yaw lật / ID swap / vật lý |
| Người gán nhãn đang khổ ở đâu | Khi chỉnh hộp hoặc nội suy track qua nhiều frame, người gán nhãn dễ làm biến dạng kích thước xe cứng, lật ngược đầu xe `180°` hoặc tráo ID mà CVAT không phát ra cảnh báo tức thời |
| Hành vi mong muốn trong CVAT | Khi xác nhận cuboid ở một frame, CVAT khóa hoặc cảnh báo khi kích thước L/W/H lệch quá `10%` so với trung vị track, cảnh báo bước nhảy `yaw > 120°` trên xe không quay đầu, gia tốc phi vật lý (`> 50 m/s` bước nhảy), và gợi ý kích thước theo cụm điểm LiDAR |
| CVAT hiện có | Cho phép vẽ và nội suy track cuboid 3D theo từng frame |
| Còn thiếu | Cả bản Community lẫn bản trả phí đều chưa có kiểm tra vật lý cuboid (khóa L/W/H, chống lật hướng, đáy xe bám mặt đất, gia tốc hợp lý) và liên kết đồng thời 2D–3D ([cvat#6417](https://github.com/cvat-ai/cvat/issues/6417)) |
| Tier | ⭐ + ⭐⭐ |

## Thẻ 3 · Task chỉ chứa frame nghi ngờ kèm Issue định vị trên ảnh 2D

| Mục | Nội dung |
| --- | --- |
| Nguồn | Chỗ đau số 3 trong nhật ký |
| Lỗi thật hoặc chỗ đau hôm nay | Phải mở 4 job riêng (`job 100–103`, tổng `80` frame = `240` cặp camera–frame) và dò tọa độ `track_id` thủ công trên ảnh; trên CVAT v2.85.0 các Issue tạo qua API vào job 3D không hiển thị trên giao diện Standard 3D |
| Họ lỗi | thao tác CVAT / mọi họ lỗi |
| Người gán nhãn đang khổ ở đâu | Người duyệt mất thời gian chuyển qua lại các frame sạch và tự tìm đúng đối tượng bị cờ trong ảnh rộng `1920×1020` |
| Hành vi mong muốn trong CVAT | Khi có danh sách cờ `flags_0N.csv`, CVAT cho phép dựng job rút gọn chỉ gồm đúng các frame nghi ngờ và tự hiển thị hộp Issue khoanh đúng vùng `[x1, y1, x2, y2]` chiếu từ `project_box()` kèm ghi chú luật và số liệu |
| CVAT hiện có | Server v2.85.0 có `POST /api/issues` và `scripts/build_cvat_task.py` đã hỗ trợ đóng gói task từ danh sách frame |
| Còn thiếu | Workspace 3D chưa hiển thị tab Issues (chỉ hiện ở job ảnh 2D) và chưa có nút tạo task con lọc theo CSV cờ |
| Tier | ⭐⭐ + ⭐⭐⭐ |

---

## Tính năng đã làm thật: Thẻ số 1 (ghép với gợi ý sửa của Thẻ 2)

**Chạy lại (1 dòng lệnh, từ gốc repo):**

```powershell
python ket-qua/tinh-nang/cvat_audit_copilot.py --data data --thresholds ket-qua/thresholds.yaml --out-dir ket-qua/tinh-nang
```

**Đầu ra:**
- [audit_workbench.html](tinh-nang/audit_workbench.html): mở bằng trình duyệt (Chrome/Edge), xem trực tiếp lưới đèn tín hiệu `3 camera × 20 frame` cho từng sequence `01..04`, chẩn đoán `Calibration` vs `Đồng bộ` kèm góc xoay / độ trễ ước lượng, danh sách gợi ý sửa cho từng track lỗi, và hàng đợi cặp ảnh tối thiểu cần mở (không hiển thị ảnh camera).
- [copilot_summary.csv](tinh-nang/copilot_summary.csv): bảng số liệu tổng hợp trước/sau theo từng sequence.

**Số đo trước / sau (chạy trên `data/sequence_01..04`):**

| Sequence | Trước (cách cũ của nhóm) | Sau (có tính năng `cvat_audit_copilot.py`) | Ghi chú |
| --- | --- | --- | --- |
| 01 | `60` cặp `(frame, cam)` trong job (`4` lượt mở CVAT cho `2` cờ; tự tính góc bằng script ngoài) | Đèn tín hiệu khoanh `12/60` ô đỏ (`cam03` f8–19); hàng đợi còn **`4/60`** cặp ảnh; tự ước lượng góc **`-0,90°`** (giảm lệch xe đỗ/chạy `18,71/20,53 → 2,24/2,09 px`); gợi ý sửa `track 3` về `4,35 m` | Giảm `80%` số ô cần chú ý (`12/60`); bắt `2/2` cờ |
| 02 | `60` cặp `(frame, cam)` phải kiểm tra để yên tâm khi có `0` cờ | **`0/60`** ô đỏ/cam (60/60 ô xanh); **`0/60`** lượt mở ảnh bắt buộc | Giảm `100%` số frame phải lướt trong CVAT |
| 03 | `60` cặp `(frame, cam)` trong job (`5` lượt mở CVAT cho `4` cờ; chưa có độ trễ ms) | Đèn tín hiệu khoanh `10/60` ô cam (`cam05` f0–9); hàng đợi còn **`5/60`** cặp ảnh; tự ước lượng độ trễ **`+210 ms`** (giảm lệch xe chạy `12,48 → 2,07 px`); gợi ý sửa `track 2` về `-180°` và cảnh báo gia tốc `track 4/6` (`838–850 m/s²`) | Bắt `4/4` cờ; định lượng ngay độ trễ đồng bộ |
| 04 | `60` cặp `(frame, cam)` trong job (`2` lượt mở CVAT cho `2` cờ) | **`0/60`** ô camera lỗi; đồng thuận `2D–3D IoU` bắt ngay `track 90` (`IoU = 0,038`, `0` điểm LiDAR); gợi ý thu gọn `track 5` về `~4,77 m` (`378` điểm); hàng đợi **`2/60`** cặp ảnh | Bắt `2/2` cờ cả từ phía LiDAR lẫn ảnh 2D |

Tổng cộng trên cả 4 sequence (`240` cặp frame–camera): khoanh vùng còn **`22/240` ô nghi ngờ (`9,2%`)** và rút hàng đợi mở ảnh tối thiểu còn **`11/240` cặp (`4,6%`)**, đồng thời định lượng ngay `-0,90°` (`seq 01 cam03`) và `+210 ms` (`seq 03 cam05`).

**Giới hạn đã biết:**
- Hàm ước lượng calibration mới quét góc xoay quanh trục đứng (`yaw`) của camera bằng `rotate_camera()`, chưa tối ưu đồng thời `pitch`/`roll` hoặc sai số tịnh tiến `x, y, z`.
- Hàm ước lượng độ trễ thời gian giả định vận tốc tuyến tính đều trong đoạn bị cờ; độ chính xác giảm nếu xe đang rẽ gắt hoặc phanh gấp.
- Gợi ý chiều dài theo phân vị 2–98% điểm LiDAR (`4,77 m` ở `seq 04 track 5`) có thể bị hụt nếu thân xe thật bị che khuất một phần.
- Tuân thủ quy định holdout: không chạy tính năng này trên `sequence_05` và không chỉnh `flags_holdout.csv`.

**Dùng AI?** Có: dùng trợ lý AI viết mã Python/HTML tổng hợp trên số liệu và mã nguồn `scripts/`, không đưa ảnh vào; nhóm kiểm lại bằng cách chạy trực tiếp script trên `data/sequence_01..04` và đối chiếu kết quả (`-0,90°`, `+210 ms`, `IoU = 0,038`, `12/60`, `10/60`) với `flags_01..04.csv` và `check_report.md`.

**Tốn lượt mở ảnh?** Không (`0` lượt; giao diện HTML chỉ hiển thị lưới số liệu và biểu đồ SVG, không chứa ảnh camera).
