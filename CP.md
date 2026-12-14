# Checklist Day 27 · Kiểm định Camera–LiDAR

Đánh dấu `[x]` sau khi hoàn thành từng việc. Chạy các lệnh PowerShell từ gốc repo. Hai mốc cần giữ là **phút 80 khóa ngưỡng** và **phút 135 khóa bài**. Các task 97–100 trong phần chuẩn bị là lịch sử máy trước; bản review P5 dùng task/job 55–59, xem phần tổng hợp cuối và `ket-qua/review_jobs.csv`.

## CP0 · Chuẩn bị trước buổi

- [x] Đã xác nhận fork của nhóm HaiDang ở chế độ public.
- [ ] Nhóm đối chiếu tên fork với [hướng dẫn nộp](SUBMISSION.md) và xác nhận quyền push cho từng thành viên.
- [x] [TEAM.md](TEAM.md) có tên nhóm, lớp, họ tên, MSSV, bí danh và vai trò của năm người, người giữ nhật ký và phân công sequence dự kiến.
- [x] Đã chốt nhánhA; P5 review trên máy local job 55–59. Email giữ theo thông tin thành viên đã cung cấp, không tự bổ sung.
- [x] Cài đủ thư viện trong `requirements.txt`.
- [x] Máy chuẩn bị trước ghiCVAT2.85.0; máyP5 review hiện chạy2.84.0, calibration đủ 300 cặp frame–camera ởjob55–59.
- [x] Nhận `day27_practice.zip` từ coach, giải nén để có `data/sequence_01` đến `data/sequence_04`. Giữ dữ liệu, ảnh, zip task và mật khẩu ngoài Git. [Quy định dữ liệu](RULES.md)

## CP1 · Phút 0–15 · Đối chiếu frame đầu

- [x] `python check_setup.py --data data --cvat-url http://localhost:8080` trả về **Sẵn sàng**. Đã đối chiếu ma trận calibration cho cả 240 cặp frame–camera trong job 100–103 qua API với các tệp gốc.
- [x] Đã tạo bốn gói `../d27-cvat/seq01.zip` đến `seq04.zip` cho các máy phụ trách. Mỗi gói có 20 frame × 3 camera và đã qua kiểm tra CRC.
- [x] Đã nạp sequence 01 vào CVAT local và đọc lại qua API: task 97, 20 frame, 10 track, 200 cuboid. [Mở job 100](http://localhost:8080/tasks/97/jobs/100)
- [x] Đã nạp cả 4 sequence trên máy CVAT hiện tại. Đã đối chiếu track ID và frame của từng cuboid với `labels.json` nguồn.
- [x] Mở frame 0 của sequence 01. Ghi vào `TEAM.md` track của một xe đỗ, một xe chạy và nhận xét khi so ảnh camera, điểm LiDAR và cuboid. Lượt làm quen này được miễn quỹ ảnh.
- [x] Qua kiểm tra cấu trúc `python -m labkit --checkpoint team`. Mục quan sát frame 0 phía trên được xác nhận riêng.

### Job CVAT trên máy chuẩn bị trước (lịch sử)

| Người phụ trách dự kiến | Sequence | Task |
|---|---|---|
| P1 · Cao Quang Linh | 01 | [Job 100](http://localhost:8080/tasks/97/jobs/100) |
| P2 · Đặng Minh Quân | 02 | [Job 101](http://localhost:8080/tasks/98/jobs/101) |
| P3 · Đặng Quốc Thái | 03 | [Job 102](http://localhost:8080/tasks/99/jobs/102) |
| P4 · Nguyễn Tuấn Hưng | 04 | [Job 103](http://localhost:8080/tasks/100/jobs/103) |
| P5 · Nguyễn Hải Đăng | Điều phối | Xem cùng người phụ trách sequence |

Nếu cần dựng lại trên máy phụ trách, giải nén gói thực hành của coach vào `data/`, mở CVAT local và chạy đoạn PowerShell sau từ gốc repo. Nhập số sequence gồm hai chữ số theo bảng. Script sẽ hỏi mật khẩu CVAT khi đăng nhập.

```powershell
$seq = Read-Host 'Sequence cua ban (02, 03, 04)'
if ($seq -notin '02','03','04') { throw 'Nhap 02, 03 hoac 04' }
$cvatUser = Read-Host 'Ten dang nhap CVAT local'
python check_setup.py --data data --cvat-url http://localhost:8080
if ($LASTEXITCODE -ne 0) { throw 'Kiem tra loi moi truong o tren' }
python scripts/build_cvat_task.py --seq "data/sequence_$seq" --out "../d27-cvat/seq$seq.zip"
if ($LASTEXITCODE -ne 0) { throw 'Chua tao duoc zip' }
python scripts/push_cvat_labels.py create --seq "data/sequence_$seq" --zip "../d27-cvat/seq$seq.zip" --group HaiDang --name "D27-HaiDang-seq$seq" --host http://localhost:8080 --user $cvatUser
```

## CP2 · Phút 15–40 · Chọn ngưỡng từ dữ liệu

- [x] Đã tạo bốn bảng `ket-qua/track_health_01.csv` đến `track_health_04.csv`, lần lượt có 10, 10, 10 và 11 track.

  ```powershell
  foreach ($s in '01','02','03','04') {
      python -m labkit --health "sequence_$s"
  }
  ```

- [x] Đã ghi lý do chọn ngưỡng từ sequence 01–04 trong [thresholds.yaml](ket-qua/thresholds.yaml), giữ `calib_deg: 0.5`.
- [x] `python -m labkit --checkpoint thresholds` đã trả mã 0.

## CP3 · Phút 40–80 · Xác minh cờ và khóa ngưỡng

- [x] Nhóm đã chọn nhánh A. **A** dùng sáu luật có sẵn. **B** thêm hai luật và bảng độ lệch xe đỗ/xe chạy theo camera. **C** thực hiện CUSUM, hồi quy độ lệch theo tốc độ và báo recall có mẫu số. [Chi tiết các nhánh](ngay-27/lab-27.md)
- [x] Đã sinh bốn tệp cờ. Sequence 01–04 lần lượt có 2, 0, 4 và 2 cờ.

  ```powershell
  foreach ($s in '01','02','03','04') {
      python scripts/fusion_checks_l2.py --seq "data/sequence_$s" --thresholds ket-qua/thresholds.yaml --out "ket-qua/flags_$s.csv"
  }
  ```

- [x] Đã tạo [nhật ký](ket-qua/audit_log.csv) và [báo cáo có lịch mở frame](ket-qua/check_report.md). Checkpoint `flags` đã đạt phần cấu trúc.
- [x] P5 review cả 8 cờ thực hành; đã xác nhận yaw2, ID4/6seq03 và kích thước track 5seq04. Các sửa đã lưu, track 90 đã xóa; các mục chưa phân loại riêng giữ Hold.
- [x] Mỗi lượt mở mới (sequence, frame, camera) ghi một dòng nhật ký có track, reviewer, lý do và phát hiện. Tối đa **30 lượt/nhóm, 10/sequence, 3/track**. Điền `checked=yes` và `correct=yes` hoặc `no` cho từng cờ đã xem.
- [x] Báo cáo có so sánh độ lệch xe đỗ/xe chạy, nhận xét sequence 02 có 0 cờ và số liệu đối chiếu từng track bị gắn cờ.
- [x] Tổng hợp kết quả người: **4 đúng xác nhận/8 đã xem** ở thực hành, 0 sai xác nhận, 4 chưa kết luận nhị phân; holdout có 2 đúng/3 đã xem. Không dùng lại kết luận AI8/8 hoặc tự gán cờ còn lại là sai.
- [x] Khi nhóm sẵn sàng khóa ngưỡng, chạy lại `python -m labkit --checkpoint flags`, commit kết quả CP1–CP3 rồi gắn và đẩy tag `lock-d27`.

  ```powershell
  git add TEAM.md ket-qua
  # Nếu nhóm đã sửa luật, chạy thêm: git add scripts/fusion_checks_l2.py
  git diff --cached --stat
  git commit -m "Khoa nguong Day 27"
  git tag lock-d27
  git push origin HEAD
  git push origin lock-d27
  ```

## CP4 · Phút 80–95 · Chạy sequence 05 đúng một lần

- [x] Sau khi push tag, nhận `day27_holdout_seq05.zip` từ coach và giải nén vào `data/`.
- [x] Chạy **một lần duy nhất** với ngưỡng đã khóa. Sau đó tự kiểm bằng lệnh ở ô kế tiếp.

  ```powershell
  python scripts/fusion_checks_l2.py --seq data/sequence_05 --thresholds ket-qua/thresholds.yaml --out ket-qua/flags_holdout.csv
  ```

- [x] Qua mốc `python -m labkit --checkpoint holdout`. Nếu mở ảnh xác minh, dùng phần quỹ còn lại và cập nhật nhật ký.

## CP5 · Phút 95–135 · Chốt quyết định và hồ sơ

- [x] Chép [qc6.csv](templates/qc6.csv) và [decision.md](templates/decision.md) vào `ket-qua/`. Trong QC6, điền một dòng cho mỗi camera × sequence, kèm mã nguyên nhân khi xác định được.
- [x] Ghi **Release / Hold / Rework** ở phạm vi nhỏ nhất có bằng chứng (camera từ frame nào, track nào hoặc cả sequence). Mỗi Hold/Rework có điều kiện kiểm lại. Phần chưa kiểm ghi `sync_signature=chua_kiem`, chọn Hold và nêu việc cần kiểm.
- [x] Hoàn tất [báo cáo nhóm](report/team/group_report.md). **Từng thành viên** sao chép [mẫu cá nhân](report/team/MSSV_HoTen.md) thành `report/team/<MSSV>_<HoTen>.md` và trả lời đủ ba câu Exit ticket.
- [x] Xuất `ket-qua/present.pdf` gồm5slide chính và slide 6demo điểm cộng. Năm slide chính theo thứ tự: ngưỡng, cờ đúng/sai, calibration hay đồng bộ, kết quả sequence 05, quyết định và điều kiện. Dùng bảng hoặc biểu đồ với số liệu dẫn về tệp của nhóm.
- [x] Nếu làm điểm cộng, hoàn thành `ket-qua/cvat_features.md` và mã trong `ket-qua/tinh-nang/`. [Xưởng tính năng CVAT](ngay-27/nang-cao-cvat.md)
- [x] Chạy checkpoint submit; đối chiếu rubric, quỹ23/30 và kết quả review người.
- [ ] Commit/push bản hoàn thiện mới lên fork; không coi commit bàn giao cũ là đã xuất bản bản review này.

## CP6 · Phút 135–180 và hạn LMS

- [ ] Trình bày 6 phút, chất vấn 3 phút. Mỗi kết luận dẫn về được một số đo trong hồ sơ.
- [ ] Mở URL fork trong cửa sổ ẩn danh để kiểm tra khả năng truy cập.
- [ ] **Mỗi thành viên tự nộp URL fork trên LMS.** Hạn mặc định theo GMT+7 là trước 23h59 cùng ngày với ca sáng, trước 11h59 hôm sau với ca chiều/tối. Ưu tiên mốc coach công bố. [Hướng dẫn nộp](SUBMISSION.md)

## Tổng hợp hoàn thiện sau review P5

- [x] Đọc annotation, metadata nội suy và141 sự kiệnCVAT; cả 5job Completed.
- [x] Ghi sửa một track kích thước, xóa track 90, chỉnh nhỏ track 2seq05; giữ nguyên dữ liệu coach, ngưỡng, không chạy lại holdout.
- [x] Bổ sung human_review_results.csv, human_review_log.csv, review_jobs.csv, review_changes.csv, review_history.md.
- [x] Đồng bộ flags, QC6, decision, báo cáo nhóm/cá nhân và slide. Các Hold còn lại là quyết định có điều kiện, không ghi chưa xemCVAT.
- [x] Giữ lịch sử11 dòngAI; thêm 12 bộ mớiP5, tổng 23/30. Không tự điền quan sát người chưa mô tả.
- [ ] Xác nhận trình bày/demo, quyền collaborator và việc nộpLMS của từng người theo thực tế.

## Sửa bổ sung theo kết luận người

P5 xác nhận yaw/IDseq03 và IDseq05; assistant đã sửa theo chỉ định, có đọc lạiCVAT. Reviewer vẫnP5; người thực thi sửa bổ sung làassistant.30 cuboid thay đổi đúng phạm vi, không thêm lượt mở ảnh. Hiện4 đúng/8 cờ thực hành đã xem,2 đúng/3 cờ holdout đã xem; QC6=11 Release,4 Hold. Chi tiết trong ket-qua/review_history.md và correction_log.csv.
