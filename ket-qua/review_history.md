# Kết quả review người và sửa theo chỉ định · Day27

Nguyễn Hải Đăng(P5) trực tiếp kiểm tra trên CVAT, xác nhận lỗi yaw/ID dưới đây và chỉ định sửa. P1 sửa yaw track 2 ở sequence 03. P2 nối lại ID track 4/6 ở sequence 03. P3 nối lại ID track 3/8 ở sequence 05. Bản lưu CVAT dùng để kiểm tra kết quả trước và sau sửa. Lịch sử11 dòngAI ban đầu được giữ nguyên; không thêm lượt mở ảnh vì lần sửa này chỉ xử lý tọa độ/metadata.

## Các lỗi được người xác nhận và đã sửa

| Sequence | Track | Phạm vi sửa | Kết quả sau lưu |
|---|---|---|---|
|03|2, tham chiếu10|Yaw frame 6–9 từ 0 về−π; các frame khác đã khớp|Yaw track 2 trùng track 10 trên 20 frame;4 cuboid đổi yaw|
|03|4 và6|Nối lại ID từframe12 đến 19, giữ ID gốc/thuộc tính track|Tốc độ lớn nhất từ 84,458/84,444 xuống0,990/1,135 m/s;16 cuboid được gắn lại đúng ID|
|05|3 và8|Nối lại ID từframe15 đến 19|Tốc độ lớn nhất từ 94,592/90,895 xuống0,964/7,748 m/s;10 cuboid được gắn lại đúng ID|

Giao dịch có bản sao trước sửa, kiểm tra trạng thái trước khi ghi và đọc lại sau khi lưu. Đã xác minh30 cuboid thay đổi đúng phạm vi, các trường/track ngoài chỉ định giữ nguyên; cả 5job vẫn Completed. Việc nối ID kéo dài tới cuối sequence vì sau thời điểm switch, hai ID tiếp tục bám nhầm xe; chỉ đổi một frame sẽ tạo switch mới.

Các sửa trước đó của P5 vẫn giữ: track 5seq04 dài 9,50 m đã thu còn 4,722–4,896 m trên 20 frame nội suy; track 90 đã bị xóa; track 2seq05 frame 0 được chỉnh nhỏ. Không suy thêm kết luận nguyên nhân ghost từ thao tác xóa.

## Kết quả cờ và bàn giao hiện tại

- Thực hành: **4 cờ đúng được người xác nhận/8 đã xem**, 0 cờ sai được xác nhận,4 cờ chưa có kết luận nhị phân riêng (gồm track 90 đã xóa). Precision trên phần có kết luận là4/4; chưa đủ kết luận precision toàn bộ8 cờ, chưa đo recall.
- Holdout: **2 cờ ID đúng được người xác nhận/3 đã xem** và đã sửa; cờcalib cam01 còn chưa đủ kết luận. Giữ nguyên camera/track/frame/luật/giá trị của lần chạy detector gốc; chỉ cập nhật checked/correct, không chạy lại detector.
- QC6: **11 Release có điều kiện,4 Hold**. Đã bỏ Hold ởseq03cam01 vàseq05cam05 sau sửa có xác nhận.
-4 Hold còn lại: seq 01cam01(track 3), seq 01cam03(calib), seq 03cam05(sync), seq 05cam01(calib). P5 cho biết các mục còn lại không có vấn đề hoặc không đủ bằng chứng, chưa phân loại riêng; không tự đánh dấu tất cả là cờ sai. Hold giới hạn theo cảnh báo, không có nghĩa người chưa review.
-Quỹ vẫn **23/30 bộ duy nhất**, theo sequence 5,3,6,4,5; còn 7 lượt. Các thao tác sửa tọa độ không mở ảnh mới nên không cộng lượt.

Nguồn: [human_review_results.csv](human_review_results.csv), [correction_log.csv](correction_log.csv), [review_changes.csv](review_changes.csv). Snapshot trước/sau và receipt kỹ thuật ởlocal/human-review, không đưa lênGit. Các thông số yaw/vận tốc trên được tính trực tiếp từ annotation đã lưu, không phải chạy lại bộ detector holdout.

<details>
<summary>Lịch sử trước xác nhận bổ sung (đã được cập nhật bên trên)</summary>

# Kết quả review người và lịch sử sửa Day 27

Nguyễn Hải Đăng (`P5`, tài khoản CVAT local `Luma`) xác nhận đã review toàn bộ danh sách và xác nhận đúng 23 bộ sequence/frame/camera trong phiếu. Nhận xét của người kiểm: **“chỉ có 1 box bị sai, và tôi đã sửa”**. Đối chiếu annotation đã lưu và 141 sự kiện CVAT cho job 55–59 cho thấy một track được sửa lớn về kích thước, một track bị xóa và một chỉnh sửa nhỏ khác. Không quy đổi câu nhận xét tổng quát này thành 11 cờ đúng hoặc 10 cờ sai.

## Bằng chứng đã lấy

- Cả năm job 55–59 có `state=completed`; bảng thời gian GMT+7 ở [review_jobs.csv](review_jobs.csv). Đây là hoàn tất công việc review, không tự xác nhận nguyên nhân từng cờ.
- Kết luận và giới hạn từng cờ ở [human_review_results.csv](human_review_results.csv); 23 mục người kiểm đã xác nhận xem ở [human_review_log.csv](human_review_log.csv).
- So sánh nhãn trước/sau ở [review_changes.csv](review_changes.csv). Bản annotation, metadata nội suy và sự kiện thô lưu trong `local/human-review/`, không đưa lên Git.
- Các file `data/`, ngưỡng và số đo detector gốc giữ nguyên. Không chạy lại detector holdout.

## Sửa nhãn đã lưu thực tế

| Sequence / track | Trước review | Sau review | Căn cứ |
|---|---|---|---|
| 04 / track 5 (ID nội bộ CVAT 192) | Chiều dài 9,50 m; 20 keyframe | 4 keyframe ở frame 0, 1, 3, 19; nội suy đủ 20 frame, chiều dài 4,722–4,896 m; CV chiều dài 0,00862 | Nhiều sự kiện `update:tracks` đều tác động cùng ID 192; so sánh annotation và nội suy bằng chính `TrackManager` của CVAT |
| 04 / track 90 (ID nội bộ 198) | 8 cuboid hiện hữu ở frame 4–11 | Track không còn trong bản lưu task 58 | Sự kiện server `delete:tracks` lúc 20:39:10 GMT+7 và đọc lại annotation. Ghi nhận hành động xóa; chưa tự gán người kiểm kết luận riêng về ghost |
| 05 / track 2, frame 0 (ID nội bộ 200) | Y = 6,128678 m; W = 1,848372 m | Y = 6,061410 m; W = 1,982908 m | Sự kiện `update:tracks` và so sánh tọa độ. Chỉnh nhỏ này không xử lý ba cờ gốc của holdout |

Sequence 01, 02, 03 không có thay đổi nhãn lưu so với bản gốc đã nạp. Track 3 và 8 của sequence 05 cũng giữ nguyên. **Không sửa không đồng nghĩa cờ sai**: calibration/đồng bộ thuộc cảm biến, và việc hoàn tất job không cho biết kết luận đúng/sai của từng cảnh báo.

## Đối chiếu cờ và precision

- 8 cờ thực hành đều đã được người kiểm xem theo xác nhận của P5. Có **1 cờ đúng được xác nhận bằng phản hồi và sửa nhãn**: `size_plausible`, sequence 04 track 5. Track 90 được xóa nhưng không có nhận xét nguyên nhân riêng. 6 cờ còn lại không có kết luận nhị phân riêng.
- Vì vậy bảng đối chiếu là **1 đúng / 8 đã xem, 0 sai được xác nhận, 7 chưa có kết luận nhị phân**. `1/8` là tỷ lệ cờ đã xác nhận đúng trên số đã xem, không phải precision đầy đủ. Trên phần có kết luận nhị phân: 1/1; mẫu quá nhỏ và chưa đại diện toàn bộ. Không tiếp tục dùng `8/8` của bản AI làm precision cuối của người kiểm.
- 3 cờ holdout đã được xem; chưa có nhận xét đúng/sai riêng hoặc sửa tương ứng. Chỉ cập nhật `checked=yes`, để trống `correct`; giữ Hold tại phạm vi camera/track đang nghi ngờ. Không coi Completed là bằng chứng 3/3 đúng hoặc 0/3 đúng.
- Các dòng chưa có kết luận không bị đánh dấu `correct=no`. Điều kiện Hold ghi cụ thể trong [decision.md](decision.md).

## Ngân sách và nguồn quan sát

Nhật ký mở ảnh có **23/30 bộ duy nhất**, theo sequence 01–05 là **5, 3, 6, 4, 5**; mỗi track chính tối đa 3 lượt, còn 7 lượt. Giữ nguyên 11 dòng AI cũ làm lịch sử; thêm 12 bộ mới của P5. Việc P5 xem lại 11 bộ cũ được ghi riêng, không đếm thêm lượt.

Con số 23 dựa trên xác nhận trực tiếp của P5 theo phiếu. Nhật ký sự kiện CVAT có nhiều thao tác chuyển frame, nhưng không có camera tương ứng để tái dựng chính xác số ảnh thực sự được quan sát. Không dùng số lần chuyển frame hoặc số ảnh tải trước để tự suy ra số lượt mở ảnh. Phát hiện mới không có nhận xét cụ thể được ghi đúng là chưa có nhận xét riêng; không viết thay quan sát của người.

## Phạm vi bàn giao

Phần nhãn track 5 sequence 04 đã sửa, track 90 đã được xóa trong bản review. Phần camera không có cờ được Release có điều kiện dựa trên số đo và mẫu đã review, không tuyên bố recall 100%. Các nghi vấn calibration/đồng bộ, size drift/yaw/ID chưa có kết luận riêng được Hold với số đo và điều kiện rõ ràng. Bài lab là hồ sơ kiểm định; Hold có căn cứ là một kết quả hợp lệ, không bắt buộc sửa hết nguồn dữ liệu để nộp.

</details>
