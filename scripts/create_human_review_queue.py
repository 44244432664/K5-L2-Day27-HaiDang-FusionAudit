"""Create the pending human-review checklist and an image-free local form."""
import csv
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "local" / "human-review"
HOST = "http://localhost:8080"


def case(cid, seq, frames, cam, tracks, title, question, flags=(), old=False):
    return dict(id=cid, sequence=f"sequence_{seq:02}", task_id=54+seq, job_id=54+seq,
                frames=frames, camera=cam, tracks=tracks, title=title, question=question,
                flags=list(flags), previously_logged=old)


CASES = [
    case("R01", 1, [7, 8], "cam03", "2;7", "Calibration: trước / sau frame 8",
         "So cùng xe đỗ track 2 và xe chạy track 7 ở hai frame. Biên cuboid có cùng bắt đầu lệch khỏi thân xe không? Ghi hướng lệch và phần bị che, nếu có.", ["flags_01.csv:2 calib_step"], True),
    case("R02", 1, [9, 10], "cam01", "3", "Kích thước: trước / sau frame 10",
         "Theo dõi cùng track 3. Hộp có dài thêm trong khi thân xe và cụm điểm vẫn giữ kích thước không? Chỉ rõ cạnh nào ôm sai.", ["flags_01.csv:3 size_drift"], True),
    case("R03", 3, [0], "cam05", "7;1", "Đồng bộ: xe chạy so với xe đỗ",
         "So xe chạy track 7 với xe đỗ track 1 trên cùng ảnh. Xe nào khớp, xe nào lệch; hướng lệch so với chuyển động? Nếu che khuất không cho phép kết luận, chọn chưa đủ bằng chứng.", ["flags_03.csv:2 moving_only"], True),
    case("R04", 3, [5, 6], "cam01", "2", "Hướng xe: trước / sau bước nhảy yaw",
         "Kiểm tra đầu/đuôi xe và trục hướng cuboid track 2 qua hai frame. Hộp đối xứng có thể giữ cùng đường viền khi yaw đổi 180 độ; nếu không thấy đầu xe thì không xác nhận hướng chỉ bằng số yaw.", ["flags_03.csv:3 yaw_flip"], True),
    case("R05", 3, [11, 12], "cam01", "4;6", "ID: theo dõi riêng hai xe",
         "Đọc thuộc tính track_id gốc, theo từng thân xe qua hai frame. Track 4 và 6 có đổi đối tượng không? Ghi kết quả riêng cho từng cờ; lưu ý xe xa bị che có thể chưa đủ bằng chứng.", ["flags_03.csv:4 implied_speed track 4", "flags_03.csv:5 implied_speed track 6"], True),
    case("R06", 4, [0], "cam01", "5", "Chiều dài hộp so với vật thể",
         "Track 5: đối chiếu đầu/đuôi thân xe và cụm điểm 3D. Hộp quá dài hay vật thể thực sự là xe dài? Không lấy phân vị điểm bị che làm chiều dài chuẩn chắc chắn.", ["flags_04.csv:2 size_plausible"], True),
    case("R07", 4, [4], "cam01", "90", "Box thiếu điểm: vật thể hay vùng trống?",
         "Track 90: có thân xe hoặc cụm điểm tương ứng không? Kiểm tra vùng nhìn và che khuất. Phân biệt không có vật thể với camera không nhìn thấy; ghi rõ giới hạn nếu chưa kết luận được.", ["flags_04.csv:3 no_support"], True),
    case("R08", 5, [11, 12], "cam01", "1;7", "Holdout: bước nhảy camera",
         "So một xe đỗ và một xe chạy ở frame 11 và 12 (ưu tiên track 1 và 7 nếu thấy rõ). Có đồng thời bắt đầu lệch không? Chỉ review nhãn gốc, không sửa ngưỡng và không chạy lại detector.", ["flags_holdout.csv:2 calib_step"]),
    case("R09", 5, [14, 15], "cam05", "3;8", "Holdout: nghi đổi ID",
         "Theo hai thân xe mang track_id 3 và 8 từ frame 14 sang 15. ID có tráo đối tượng không? Kết luận riêng từng cờ, hoặc ghi chưa đủ bằng chứng nếu khuất.", ["flags_holdout.csv:3 implied_speed track 3", "flags_holdout.csv:4 implied_speed track 8"]),
    case("R10a", 2, [0], "cam01", "1;7", "Kiểm mẫu seq02 / cam01", "Chọn xe đỗ và xe chạy nhìn rõ. So ảnh, điểm LiDAR và cuboid; ghi track_id thực tế. Một frame khớp chỉ là kiểm mẫu, không chứng minh sạch cả sequence."),
    case("R10b", 2, [0], "cam03", "2;7", "Kiểm mẫu seq02 / cam03", "Chọn xe đỗ và xe chạy nhìn rõ, ghi ID và cạnh khớp/lệch. Nếu không thấy rõ đối tượng thì ghi chưa đủ bằng chứng."),
    case("R10c", 2, [0], "cam05", "3;7", "Kiểm mẫu seq02 / cam05", "Chọn xe đỗ và xe chạy nhìn rõ, ghi ID và cạnh khớp/lệch. Giữ phạm vi kết luận ở mẫu đã quan sát."),
    case("R11", 5, [12], "cam03", "1;7", "Kiểm mẫu camera chưa có cờ ở holdout", "So xe đỗ / xe chạy trên cam03 tại frame 12. Ghi ID thực tế và mọi dấu hiệu lệch, không suy kết luận từ cam01 sang cam03."),
    case("R12", 1, [0], "cam05", "1;7", "Kiểm mẫu seq01 / cam05", "Đối chiếu ảnh, điểm LiDAR và cuboid của xe đỗ / xe chạy nhìn rõ. Ghi phần khớp và giới hạn quan sát."),
    case("R13", 3, [0], "cam03", "1;7", "Kiểm mẫu seq03 / cam03", "Đối chiếu một xe đỗ và một xe chạy. Camera này có lệch tương tự cam05 không? Chỉ ghi những gì nhìn thấy."),
    case("R14", 4, [0], "cam03", "1;7", "Kiểm mẫu seq04 / cam03", "Đối chiếu một xe đỗ và một xe chạy nhìn rõ; ghi ID và biên khớp/lệch, không nhầm lỗi nhãn 3D với lỗi camera."),
    case("R15", 4, [0], "cam05", "2;7", "Kiểm mẫu seq04 / cam05", "Đối chiếu một xe đỗ và một xe chạy nhìn rõ; ghi ID và biên khớp/lệch, không nhầm lỗi nhãn 3D với lỗi camera."),
]

for c in CASES:
    c["views"] = [dict(frame=f, camera=c["camera"], url=f"{HOST}/tasks/{c['task_id']}/jobs/{c['job_id']}?frame={f}",
                       new_cost=0 if c["previously_logged"] else 1) for f in c["frames"]]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if not (OUT / "cvat_receipt.json").exists():
        raise SystemExit("Missing verified local task mapping")
    (OUT / "queue.json").write_text(json.dumps(CASES, ensure_ascii=False, indent=2), encoding="utf-8")
    csv_path = OUT / "review_queue.csv"
    if not csv_path.exists():
        with csv_path.open("w", encoding="utf-8-sig", newline="") as stream:
            fields = ["case_id", "sequence", "task_id", "job_id", "frame", "camera", "track_ids_hint", "previously_logged", "new_opening_cost", "question", "url", "human_viewed", "reviewer", "finding"]
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            for c in CASES:
                for v in c["views"]:
                    writer.writerow(dict(case_id=c["id"], sequence=c["sequence"], task_id=c["task_id"], job_id=c["job_id"], frame=v["frame"], camera=c["camera"], track_ids_hint=c["tracks"], previously_logged="yes" if c["previously_logged"] else "no", new_opening_cost=v["new_cost"], question=c["question"], url=v["url"], human_viewed="", reviewer="", finding=""))
    template = (ROOT / "scripts" / "human_review_form.html").read_text(encoding="utf-8")
    state = None
    results_path = ROOT / "ket-qua" / "human_review_results.csv"
    if (OUT / "final_review_summary.json").exists() and results_path.exists():
        with results_path.open(encoding="utf-8-sig", newline="") as f:
            results = list(csv.DictReader(f))
        state = {"schema": 1, "reviewer": "P5 · Nguyễn Hải Đăng", "cases": {}, "extras": []}
        for c in CASES:
            flags = {}
            for flag in c["flags"]:
                name, detail = flag.split(":", 1)
                source_line = detail.split()[0]
                row = next((r for r in results if r["source_file"] == name and r["source_line"] == source_line), None)
                flags[flag] = "yes" if row and row["human_correct"] == "yes" else "unclear"
            state["cases"][c["id"]] = {"views": {str(v["frame"]): True for v in c["views"]}, "finding": "P5 xác nhận đã review đúng danh sách. Chi tiết lịch sử sửa và giới hạn kết luận ở ket-qua/review_history.md; không tự điền quan sát biên hộp chưa được người mô tả.", "flags": flags, "sample": "pending"}
    rendered = template.replace("__QUEUE_DATA__", json.dumps(CASES, ensure_ascii=False).replace("</", "<\\/"))
    rendered = rendered.replace("__REVIEW_STATE__", json.dumps(state, ensure_ascii=False).replace("</", "<\\/"))
    (OUT / "index.html").write_text(rendered, encoding="utf-8")
    lines = ["# Phiếu review ảnh Day 27 — chờ người kiểm", "", "Mở `local/human-review/index.html` để dùng phiếu có lưu nháp và xuất JSON/CSV. Các kết quả mặc định để trống; chuẩn bị task không có nghĩa là đã review.", "", "## Task trên máy hiện tại", "", "CVAT local 2.84.0, tài khoản đang đăng nhập: Luma. Các task 55–59 là bản sao review mới, không phải task 97–100 của máy trong báo cáo cũ.", "", "| Sequence | Task / job | Frame | Track / cuboid |", "|---|---|---|---|"]
    for n in range(1,6):
        id = 54+n
        lines.append(f"| {n:02} | [Task {id}]({HOST}/tasks/{id}) / job {id} | 0–19 | {'11 / 208' if n == 4 else '10 / 200'} |")
    lines += ["", "Đã kiểm qua API: tất cả frame có 3 camera; track ID, frame, outside và tọa độ cuboid khớp nguồn (sai số 0). Đã đối chiếu thêm metadata calibration của đủ 300 cặp frame–camera trên job 55–59: không thiếu ma trận, sai số lớn nhất 0. Bước kiểm API này chỉ đối chiếu cấu trúc dữ liệu và tọa độ. P5 phụ trách xác nhận trực quan trên CVAT. Chi tiết kiểm: `local/human-review/cvat_receipt.json`.", "", "## Thứ tự review", "", "| Mục | Sequence | Camera | Frame cần mở | Track gợi ý | Việc cần kiểm |", "|---|---|---|---|---|---|"]
    for c in CASES:
        links = ", ".join(f"[{v['frame']}]({v['url']})" for v in c["views"])
        lines.append(f"| {c['id']} | {c['sequence'][-2:]} | {c['camera']} | {links} | {c['tracks']} | {c['title']} |")
    lines += ["", "## Cách thao tác", "", "1. Mở đúng frame bằng link, chọn camera ghi trong phiếu; nếu CVAT đang hiện nhiều ảnh thì chỉ để camera mục tiêu khi có thể. `track_id` là thuộc tính nhãn gốc, không phải số ID nội bộ CVAT.", "2. So ảnh camera với đường chiếu cuboid, rồi dùng khung 3D để đối chiếu điểm LiDAR. Không sửa cuboid trong lượt kiểm này. Đánh giá riêng từng cờ ID của cặp xe.", "3. Chỉ tick Đã xem sau khi chính bạn quan sát. Điền tên/bí danh người kiểm, mô tả ngắn điều nhìn thấy và kết luận đúng / sai / chưa đủ bằng chứng. Các track ở mục kiểm mẫu là gợi ý; ghi ID thực tế bạn đã dùng.", "4. Nếu che khuất, ngoài vùng nhìn hoặc không phân biệt được đầu xe, ghi chưa đủ bằng chứng; không xác nhận chỉ từ số liệu script. Ảnh camera chỉ xem local, không chụp/gửi cho AI.", "5. Xuất JSON để giữ đủ kết luận từng cờ; CSV dùng tổng hợp các lượt xem. Không tự ghi đè các file nộp hoặc đổi reviewer=AI thành tên người. Kết quả người kiểm là lớp xác nhận bổ sung có nguồn gốc riêng.", "", "## Quỹ lượt mở ảnh", "", "- Nhật ký cũ: 11 lượt (seq01=4, seq02=0, seq03=5, seq04=2, seq05=0). Xem lại đúng bộ sequence/frame/camera đã ghi không thêm lượt.", "- R01–R07: 11 lượt xem lại; R08–R09: 4 lượt mới cho holdout; các mục kiểm mẫu: 8 lượt mới. Nếu hoàn tất đúng danh sách: 23/30 lượt, còn 7; theo sequence: 5, 3, 6, 4, 5 (đều ≤10).", "- Mỗi camera mới thực sự xem đều tính lượt, kể cả ảnh mặc định hoặc mở ngoài danh sách. Ghi thêm vào phiếu; không xem quá 3 lượt/track, 10/sequence, 30/nhóm. Không tự coi toàn bộ ảnh CVAT tải trước là đã được người review.", "- Mở lại ảnh cũ trên task sao chép này vẫn là cùng bộ dữ liệu/frame/camera; giữ nguyên 11 dòng lịch sử, không đếm thêm hoặc xóa đi.", "", "## Sau review", "", "Đối chiếu kết quả người với flags_01..04 và holdout; cập nhật finding/checked/correct, precision, QC6, decision và slide theo bằng chứng thực. Chỗ chưa kiểm/không đủ bằng chứng giữ Hold và điều kiện rõ ràng. Kiểm mẫu một frame không chứng minh cả camera/sequence sạch. Không chạy lại holdout, không đổi thresholds, không di chuyển tag lock-d27. Chạy lại `python -B -m labkit --checkpoint submit` sau khi cập nhật hồ sơ."]
    if state is None:
        (ROOT / "ket-qua" / "human_review.md").write_text("\n".join(lines)+"\n", encoding="utf-8")
    status = "human review recorded" if state is not None else "pending human review"
    print(f"Prepared {len(CASES)} review cards / {sum(len(c['views']) for c in CASES)} image views; {status}. Form: {OUT / 'index.html'}")


if __name__ == "__main__":
    main()
