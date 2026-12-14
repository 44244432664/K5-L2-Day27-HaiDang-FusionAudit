"""Summarize saved human review without treating every detector flag as true.

Input snapshots are local-only. This script neither contacts CVAT nor reruns
the detector. Human statements below were supplied in the task conversation.
"""
import csv
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "local" / "human-review"
OUT = ROOT / "ket-qua"


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, data, fields=None):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields or list(data[0]))
        w.writeheader()
        w.writerows(data)


def main():
    if (LOCAL / "requested_repairs_receipt.json").exists():
        from reconcile_confirmed_repairs import main as reconcile_repairs
        return reconcile_repairs()
    backup = ROOT / "local" / "finalization-backup"
    mutable = ["CP.md", "TEAM.md", "ket-qua/audit_log.csv", "ket-qua/check_report.md", "ket-qua/qc6.csv", "ket-qua/decision.md", "ket-qua/present.pdf", "ket-qua/cvat_features.md"]
    mutable += [f"ket-qua/flags_{n}.csv" for n in ["01", "02", "03", "04", "holdout"]]
    mutable += [str(p.relative_to(ROOT)) for p in (ROOT / "report/team").glob("*.md")]
    for name in mutable:
        src, dest = ROOT / name, backup / name
        if src.exists() and not dest.exists():
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
    annotations = json.loads((LOCAL / "cvat_reviewed_annotations.json").read_text(encoding="utf-8-sig"))
    meta = json.loads((LOCAL / "cvat_review_meta.json").read_text(encoding="utf-8-sig"))
    events = json.loads((LOCAL / "cvat_review_events.json").read_text(encoding="utf-8-sig"))["data"]
    queue = json.loads((LOCAL / "queue.json").read_text(encoding="utf-8"))
    jobs = sorted(meta["jobs"], key=lambda x: x["id"])
    assert len(jobs) == 5 and all(j["state"] == "completed" for j in jobs)
    new_tracks = {t["attributes"][0]["value"]: t for t in annotations["58"]["tracks"]}
    assert "90" not in new_tracks
    interpolated = meta["sequence_04_track_5_interpolated"]
    assert [s["frame"] for s in interpolated] == list(range(20))
    lengths = [s["points"][6] for s in interpolated]
    widths = [s["points"][7] for s in interpolated]
    assert all(3 <= x <= 6 for x in lengths) and all(1.4 <= x <= 2.3 for x in widths)
    length_mean = sum(lengths) / len(lengths)
    length_cv = (sum((x-length_mean)**2 for x in lengths)/len(lengths))**0.5/length_mean

    result = []
    for suffix in ["01", "02", "03", "04", "holdout"]:
        path = OUT / f"flags_{suffix}.csv"
        flags = rows(backup / "ket-qua" / path.name)
        for line, flag in enumerate(flags, 2):
            flag["checked"] = "yes"
            is_size = suffix == "04" and flag["rule"] == "size_plausible" and flag["track_id"] == "5"
            is_removed = suffix == "04" and flag["track_id"] == "90"
            flag["correct"] = "yes" if is_size else ""
            status = "confirmed_correct_repaired" if is_size else "removed_in_saved_review" if is_removed else "reviewed_outcome_not_individually_recorded"
            evidence = ("Nguoi kiem xac nhan mot box sai va da sua; CVAT track 5 giam 9.50 m xuong 4.722-4.896 m, 4 keyframe, noi suy du 20 frame."
                        if is_size else "CVAT da xoa track 90; lich su server delete:tracks ID 198. Ghi thao tac xoa, khong tu suy ra ket luan nguyen nhan ghost."
                        if is_removed else "Nguoi kiem xac nhan da review tat ca. Khong co nhan xet rieng dung/sai cho co nay; khong lay Completed hoac khong sua nhan lam bang chung ket luan.")
            result.append(dict(source_file=path.name, source_line=line, seq=flag["seq"], cam=flag["cam"], track_id=flag["track_id"], frame_from=flag["frame_from"], frame_to=flag["frame_to"], rule=flag["rule"], reviewer="P5", human_checked="yes", human_correct=flag["correct"], status=status, evidence=evidence))
        if flags:
            write_csv(path, flags)
        else:
            path.write_text((backup / "ket-qua" / path.name).read_text(encoding="utf-8"), encoding="utf-8")
    write_csv(OUT / "human_review_results.csv", result)

    old_audit = rows(backup / "ket-qua/audit_log.csv")
    logged = {(r["seq"], int(r["frame"]), r["cam"]) for r in old_audit}
    human_log = []
    for c in queue:
        for v in c["views"]:
            finding = ("Da review theo xac nhan cua P5; track 5 da sua chieu dai tren CVAT."
                       if c["id"] == "R06" else "Da review theo xac nhan cua P5; track 90 da bi xoa trong ban luu CVAT."
                       if c["id"] == "R07" else "P5 xac nhan da review muc nay; chua co mo ta quan sat rieng cho tung frame/camera. Khong tu suy ra co dung hoac sai.")
            record = dict(seq=c["sequence"], frame=v["frame"], track_id=c["tracks"].split(";")[0], cam=c["camera"], reviewer="P5", reason=f"{c['id']}: {c['title']}", finding=finding)
            human_log.append({"case_id":c["id"], **record, "already_in_old_audit":"yes" if c["previously_logged"] else "no"})
            key = (record["seq"], record["frame"], record["cam"])
            if key not in logged:
                old_audit.append(record)
                logged.add(key)
    assert len(old_audit) == 23 and len(human_log) == 23
    write_csv(OUT / "audit_log.csv", old_audit)
    write_csv(OUT / "human_review_log.csv", human_log)

    job_rows = []
    for j in jobs:
        date = datetime.fromisoformat(j["updated_date"]).astimezone(timezone(timedelta(hours=7)))
        seq = f"sequence_{j['id']-54:02}"
        job_rows.append(dict(seq=seq, task_id=j["id"], job_id=j["id"], state=j["state"], stage=j["stage"], completed_at_gmt7=date.isoformat(), reviewer="P5", cvat_account="Luma"))
    write_csv(OUT / "review_jobs.csv", job_rows)
    changes = [
        dict(seq="sequence_04",track_id=5,frames="0-19",operation="resize_and_interpolate",before="length=9.50 m; 20 keyframes",after=f"length={min(lengths):.6f}-{max(lengths):.6f} m; 4 keyframes; 20 interpolated frames",evidence="Saved annotations and CVAT TrackManager interpolation"),
        dict(seq="sequence_04",track_id=90,frames="4-11",operation="delete_track",before="8 visible cuboids; internal track ID 198",after="track absent from saved task 58",evidence="server delete:tracks event and annotation read-back"),
        dict(seq="sequence_05",track_id=2,frames="0",operation="minor_position_width_adjustment",before="y=6.128678 m; width=1.848372 m",after="y=6.061410 m; width=1.982908 m",evidence="Saved annotation comparison; does not resolve original cam01 / track3 / track8 flags"),
    ]
    for change in changes:
        change["qc_owner"] = "P4"
    write_csv(OUT / "review_changes.csv", changes)
    summary = dict(reviewer="P5", name="Nguyễn Hải Đăng", user_statement="kiểm tra lịch sử sửa của tôi, chỉ có 1 box bị sai, và tôi đã sửa", planned_views_confirmed_by_user=True, unique_views=23, prior_views=11, new_views=12, per_sequence=[5,3,6,4,5], confirmed_correct_practice=1, reviewed_practice=8, practice_without_binary_outcome=7, reviewed_holdout=3, holdout_without_binary_outcome=3, flags_false_confirmed=0, flags_removed_without_binary_outcome=1, length_min=min(lengths), length_max=max(lengths), length_cv=length_cv, completed_jobs=5, event_count=len(events), original_thresholds_sha256=hashlib.sha256((OUT/"thresholds.yaml").read_bytes()).hexdigest(), snapshot_sha256=hashlib.sha256((LOCAL/"cvat_reviewed_annotations.json").read_bytes()).hexdigest())
    (LOCAL / "final_review_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
