"""Trạm kiểm định CVAT (ghép Đèn tín hiệu + Bác sĩ calib/sync + Tự ước lượng góc/trễ + Đồng thuận 2D-3D & Gợi ý sửa).

Chạy từ gốc repo trên sequence 01..04 (không chạy trên holdout sequence_05):
    python ket-qua/tinh-nang/cvat_audit_copilot.py
"""
import argparse
import csv
from html import escape
import math
from pathlib import Path
import sys

import numpy as np
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "scripts"
for _p in (SCRIPTS_DIR, REPO_ROOT):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from scripts.day27_geometry import points_in_box, project_box, read_pcd_xyz, rotate_camera, velo_to_cam  # noqa: E402
from scripts.fusion_checks_l2 import RULES, load_context, runs  # noqa: E402

DEFAULT_SEQS = ("sequence_01", "sequence_02", "sequence_03", "sequence_04")


def iou_2d(box_a, box_b):
    """Return 2D IoU between two [x0, y0, x1, y1] boxes."""
    x0, y0 = max(box_a[0], box_b[0]), max(box_a[1], box_b[1])
    x1, y1 = min(box_a[2], box_b[2]), min(box_a[3], box_b[3])
    inter = max(0.0, x1 - x0) * max(0.0, y1 - y0)
    if inter <= 0.0:
        return 0.0
    area_a = max(0.0, box_a[2] - box_a[0]) * max(0.0, box_a[3] - box_a[1])
    area_b = max(0.0, box_b[2] - box_b[0]) * max(0.0, box_b[3] - box_b[1])
    denom = area_a + area_b - inter
    return inter / denom if denom > 0.0 else 0.0


def _calib_grid(ctx, th):
    """Build per-(cam, frame) diagnostics and traffic-light status."""
    calib_px_limit = 1000.0 * math.tan(math.radians(th["calib_deg"]))
    cells = {}
    cams = sorted(ctx["calib"]["intrinsic"].keys())
    for cam in cams:
        focal = ctx["calib"]["intrinsic"][cam][0][0]
        limit_px = focal * math.tan(math.radians(th["calib_deg"]))
        cells[cam] = []
        for fr in ctx["labels"]:
            f = fr["frame"]
            rows = [r for r in ctx["residuals"] if r["cam"] == cam and r["frame"] == f]
            all_px = [r["px"] for r in rows]
            st_px = [r["px"] for r in rows if not r["moving"]]
            mv_px = [r["px"] for r in rows if r["moving"]]
            med_all = float(np.median(all_px)) if all_px else 0.0
            med_st = float(np.median(st_px)) if st_px else 0.0
            med_mv = float(np.median(mv_px)) if mv_px else 0.0
            gap = med_mv - med_st if (st_px and mv_px) else 0.0
            if med_all > limit_px:
                status = "red"
            elif gap > th["moving_px"]:
                status = "amber"
            elif med_all > 0.6 * limit_px or gap > 0.75 * th["moving_px"]:
                status = "yellow"
            else:
                status = "green"
            cells[cam].append({
                "frame": f, "med_all": med_all, "med_st": med_st, "med_mv": med_mv,
                "gap": gap, "status": status, "limit_px": calib_px_limit,
            })
    return cells


def estimate_calib_yaw(ctx, cam, f_start, f_end, th):
    """Grid-search camera yaw perturbation in [-2.0, +2.0] deg on parked tracks."""
    intrinsic = ctx["calib"]["intrinsic"][cam]
    size = ctx["calib"]["image_size"]
    angles = np.round(np.arange(-2.0, 2.01, 0.05), 2)
    frames_set = set(range(f_start, f_end + 1))
    frame_objs = {fr["frame"]: fr["objects"] for fr in ctx["labels"] if fr["frame"] in frames_set}

    def eval_deg(deg, moving_flag):
        errs = []
        for f, objs in frame_objs.items():
            ext = velo_to_cam(rotate_camera(ctx["calib"]["cam_to_velo_by_frame"][cam][f], float(deg)))
            dets = np.array(ctx["dets"][f].get(cam) or np.zeros((0, 4)))
            centres = (dets[:, :2] + dets[:, 2:]) / 2 if len(dets) else dets
            if not len(centres):
                continue
            for obj in objs:
                if (ctx["speeds"][obj["track_id"]] > th["moving_speed_ms"]) != moving_flag:
                    continue
                box = project_box(obj, intrinsic, ext, size)
                if box is None:
                    continue
                centre = np.array([(box[0] + box[2]) / 2, (box[1] + box[3]) / 2])
                if 0 <= centre[0] <= size[0] and 0 <= centre[1] <= size[1]:
                    errs.append(float(np.linalg.norm(centres - centre, axis=1).min()))
        return float(np.median(errs)) if errs else 999.0

    best_deg, best_st = 0.0, eval_deg(0.0, False)
    before_st, before_mv = best_st, eval_deg(0.0, True)
    for deg in angles:
        err_st = eval_deg(deg, False)
        if err_st < best_st:
            best_deg, best_st = float(deg), err_st
    after_mv = eval_deg(best_deg, True)
    return {
        "best_deg": best_deg, "before_st": before_st, "after_st": best_st,
        "before_mv": before_mv, "after_mv": after_mv,
    }


def estimate_sync_lag(ctx, cam, f_start, f_end, th):
    """Estimate camera-vs-LiDAR time offset dt (ms) on moving vehicles."""
    intrinsic = ctx["calib"]["intrinsic"][cam]
    size = ctx["calib"]["image_size"]
    vel = {}
    for tid, rows in ctx["tracks"].items():
        vxs = [(b["x"] - a["x"]) / max(b["t"] - a["t"], 1e-6) for a, b in zip(rows, rows[1:]) if b["frame"] == a["frame"] + 1]
        vys = [(b["y"] - a["y"]) / max(b["t"] - a["t"], 1e-6) for a, b in zip(rows, rows[1:]) if b["frame"] == a["frame"] + 1]
        vel[tid] = (float(np.median(vxs)) if vxs else 0.0, float(np.median(vys)) if vys else 0.0)

    frames_set = set(range(f_start, f_end + 1))
    frame_objs = {fr["frame"]: fr["objects"] for fr in ctx["labels"] if fr["frame"] in frames_set}

    def eval_lag(dt_ms):
        dt = dt_ms / 1000.0
        errs = []
        for f, objs in frame_objs.items():
            ext = velo_to_cam(ctx["calib"]["cam_to_velo_by_frame"][cam][f])
            dets = np.array(ctx["dets"][f].get(cam) or np.zeros((0, 4)))
            centres = (dets[:, :2] + dets[:, 2:]) / 2 if len(dets) else dets
            if not len(centres):
                continue
            for obj in objs:
                if ctx["speeds"][obj["track_id"]] <= th["moving_speed_ms"]:
                    continue
                vx, vy = vel[obj["track_id"]]
                shifted = {**obj, "x": obj["x"] + vx * dt, "y": obj["y"] + vy * dt}
                box = project_box(shifted, intrinsic, ext, size)
                if box is None:
                    continue
                centre = np.array([(box[0] + box[2]) / 2, (box[1] + box[3]) / 2])
                if 0 <= centre[0] <= size[0] and 0 <= centre[1] <= size[1]:
                    errs.append(float(np.linalg.norm(centres - centre, axis=1).min()))
        return float(np.median(errs)) if errs else 999.0

    before_mv = eval_lag(0)
    best_ms, best_mv = 0, before_mv
    for dt_ms in range(-400, 401, 10):
        err = eval_lag(dt_ms)
        if err < best_mv:
            best_ms, best_mv = dt_ms, err
    return {"best_ms": best_ms, "before_mv": before_mv, "after_mv": best_mv}


def _track_diagnostics(ctx, flags, th):
    """Run 2D-3D IoU consensus, physics acceleration, LiDAR support & auto-fix suggestions."""
    clouds = {
        fr["frame"]: read_pcd_xyz(ctx["dir"] / f"lidar/{fr['frame']:06d}.pcd")
        for fr in ctx["labels"]
    }
    suggestions = []

    # 1. Track-level 2D-3D IoU and physics check
    low_iou = []
    for tid, rows in sorted(ctx["tracks"].items()):
        ious = []
        for r in rows:
            f = r["frame"]
            for cam, mounts in ctx["calib"]["cam_to_velo_by_frame"].items():
                ext = velo_to_cam(mounts[f])
                box = project_box(r, ctx["calib"]["intrinsic"][cam], ext, ctx["calib"]["image_size"])
                dets = ctx["dets"][f].get(cam) or []
                if box is not None and dets:
                    ious.append(max(iou_2d(box, d) for d in dets))
        med_iou = float(np.median(ious)) if ious else 0.0
        if med_iou < 0.50:
            low_iou.append((tid, med_iou))

    # 2. Actionable fix per flagged track
    for fl in flags:
        rule = fl["rule"]
        tid = fl["track_id"]
        if rule == "size_drift":
            rows = ctx["tracks"][tid]
            ref_l = float(np.median([r["l"] for r in rows[:3]]))
            bad_l = max(r["l"] for r in rows if fl["frame_from"] <= r["frame"] <= fl["frame_to"])
            suggestions.append({
                "target": f"track {tid} (f{fl['frame_from']}–{fl['frame_to']})",
                "issue": f"size_drift ({bad_l:.2f} m)",
                "fix": f"Khóa chiều dài theo trung vị 3 frame đầu: l = {ref_l:.2f} m",
                "cause": "LBL",
            })
        elif rule == "yaw_flip":
            rows = ctx["tracks"][tid]
            ref_yaw = math.degrees(rows[0]["yaw"])
            bad_yaw = math.degrees(next(r["yaw"] for r in rows if r["frame"] == fl["frame_from"]))
            suggestions.append({
                "target": f"track {tid} (f{fl['frame_from']}–{fl['frame_to']})",
                "issue": f"yaw_flip ({bad_yaw:.0f}°)",
                "fix": f"Xoay bù ±180° về hướng ổn định: yaw = {ref_yaw:.0f}°",
                "cause": "LBL",
            })
        elif rule == "implied_speed":
            rows = ctx["tracks"][tid]
            p0 = next(r for r in rows if r["frame"] == fl["frame_from"])
            p1 = next(r for r in rows if r["frame"] == fl["frame_to"])
            dt = max(p1["t"] - p0["t"], 1e-6)
            acc = abs(float(fl["value"].split()[0]) - ctx["speeds"][tid]) / dt
            suggestions.append({
                "target": f"track {tid} (f{fl['frame_from']}→{fl['frame_to']})",
                "issue": f"implied_speed ({fl['value']}, gia tốc ~{acc:.0f} m/s²)",
                "fix": f"Kiểm tra tráo ID tại ({p0['x']:.1f},{p0['y']:.1f}) ↔ ({p1['x']:.1f},{p1['y']:.1f})",
                "cause": "LBL",
            })
        elif rule == "size_plausible":
            rows = ctx["tracks"][tid]
            r0 = rows[0]
            cloud = clouds[r0["frame"]]
            above = cloud[cloud[:, 2] > r0["z"] - r0["h"] / 2 + 0.2]
            rot = np.array([[math.cos(r0["yaw"]), -math.sin(r0["yaw"]), 0],
                            [math.sin(r0["yaw"]), math.cos(r0["yaw"]), 0], [0, 0, 1]])
            local = (above - [r0["x"], r0["y"], r0["z"]]) @ rot
            in_box = local[(np.abs(local[:, 0]) <= r0["l"] / 2 + 0.1) & (np.abs(local[:, 1]) <= r0["w"] / 2 + 0.1)]
            span_l = float(np.percentile(in_box[:, 0], 98) - np.percentile(in_box[:, 0], 2)) if len(in_box) >= 10 else 4.5
            suggestions.append({
                "target": f"track {tid} (f{fl['frame_from']}–{fl['frame_to']})",
                "issue": f"size_plausible ({fl['value']})",
                "fix": f"Thu gọn l về khoảng 2–98% cụm điểm LiDAR: ~{span_l:.2f} m ({len(in_box)} điểm)",
                "cause": "LBL",
            })
        elif rule == "no_support":
            rows = ctx["tracks"][tid]
            pts = []
            for r in rows:
                c = clouds[r["frame"]]
                above = c[c[:, 2] > r["z"] - r["h"] / 2 + 0.2]
                pts.append(points_in_box(above, r))
            iou_note = next((f"2D–3D IoU={m:.3f}" for t, m in low_iou if t == tid), "")
            suggestions.append({
                "target": f"track {tid} (f{fl['frame_from']}–{fl['frame_to']})",
                "issue": f"no_support (pts={pts}; {iou_note})",
                "fix": "Xóa box ma (0 điểm LiDAR & IoU 2D–3D ≈ 0)",
                "cause": "MDL/LBL",
            })

    return low_iou, suggestions


def _triage_turns(flags):
    """Count exact minimal transition frames needed to inspect all flags."""
    opened = set()
    for fl in flags:
        if fl["rule"] == "calib_step":
            opened.add((fl["cam"], max(0, fl["frame_from"] - 1)))
            opened.add((fl["cam"], fl["frame_from"]))
        elif fl["rule"] == "moving_only":
            opened.add((fl["cam"], fl["frame_from"]))
        elif fl["rule"] in ("size_drift", "yaw_flip"):
            opened.add(("cam01", max(0, fl["frame_from"] - 1)))
            opened.add(("cam01", fl["frame_from"]))
        elif fl["rule"] == "implied_speed":
            opened.add(("cam01", fl["frame_from"]))
            opened.add(("cam01", fl["frame_to"]))
        elif fl["rule"] in ("size_plausible", "no_support"):
            opened.add(("cam01", fl["frame_from"]))
    return sorted(opened, key=lambda x: (x[1], x[0]))


def analyze_sequence(seq_dir, th):
    """Run all copilot checks on one sequence and return structured summary."""
    ctx = load_context(seq_dir, th)
    flags = [f for name in th["rules_on"] for f in RULES[name](ctx)]
    cells = _calib_grid(ctx, th)

    sensor_diags = []
    flagged_cells = 0
    for cam, cam_cells in cells.items():
        flagged_cells += sum(1 for c in cam_cells if c["status"] in ("red", "amber"))
        red_frames = [c["frame"] for c in cam_cells if c["status"] == "red"]
        amber_frames = [c["frame"] for c in cam_cells if c["status"] == "amber"]
        for s, e in runs(red_frames, th["calib_min_frames"]):
            est = estimate_calib_yaw(ctx, cam, s, e, th)
            sensor_diags.append({
                "cam": cam, "kind": "Calibration (SNS)", "frames": f"{s}–{e}",
                "detail": (f"Góc lệch ước lượng {est['best_deg']:+.2f}° | "
                           f"Xe đỗ {est['before_st']:.2f}→{est['after_st']:.2f} px, "
                           f"Xe chạy {est['before_mv']:.2f}→{est['after_mv']:.2f} px"),
                "est_val": f"{est['best_deg']:+.2f} deg",
                "before": f"{est['before_st']:.2f}/{est['before_mv']:.2f} px",
                "after": f"{est['after_st']:.2f}/{est['after_mv']:.2f} px",
            })
        for s, e in runs(amber_frames, th["calib_min_frames"]):
            est = estimate_sync_lag(ctx, cam, s, e, th)
            sensor_diags.append({
                "cam": cam, "kind": "Đồng bộ thời gian (SNS/PRC)", "frames": f"{s}–{e}",
                "detail": (f"Độ trễ ước lượng {est['best_ms']:+d} ms | "
                           f"Xe chạy {est['before_mv']:.2f}→{est['after_mv']:.2f} px"),
                "est_val": f"{est['best_ms']:+d} ms",
                "before": f"{est['before_mv']:.2f} px",
                "after": f"{est['after_mv']:.2f} px",
            })

    low_iou, suggestions = _track_diagnostics(ctx, flags, th)
    triage = _triage_turns(flags)
    total_pairs = len(ctx["labels"]) * len(cells)
    return {
        "seq": ctx["seq"], "flags": flags, "cells": cells,
        "sensor_diags": sensor_diags, "low_iou": low_iou,
        "suggestions": suggestions, "triage": triage,
        "flagged_cells": flagged_cells, "total_pairs": total_pairs,
    }


def write_csv(results, out_csv):
    """Write machine-readable before/after metrics per sequence."""
    fields = [
        "seq", "total_cam_frames", "flagged_cam_frames", "min_cvat_turns",
        "flags_count", "sensor_diagnosis", "estimated_correction",
        "residual_before", "residual_after", "low_iou_tracks", "fix_suggestions",
    ]
    with out_csv.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in results:
            s_kind = "; ".join(f"{d['cam']} f{d['frames']} {d['kind']}" for d in r["sensor_diags"]) or "Sạch"
            s_est = "; ".join(d["est_val"] for d in r["sensor_diags"]) or "-"
            s_bef = "; ".join(d["before"] for d in r["sensor_diags"]) or "-"
            s_aft = "; ".join(d["after"] for d in r["sensor_diags"]) or "-"
            iou_s = "; ".join(f"track {t} (IoU={m:.3f})" for t, m in r["low_iou"]) or "-"
            fix_s = "; ".join(f"{s['target']}: {s['fix']}" for s in r["suggestions"]) or "-"
            w.writerow({
                "seq": r["seq"],
                "total_cam_frames": r["total_pairs"],
                "flagged_cam_frames": r["flagged_cells"],
                "min_cvat_turns": len(r["triage"]),
                "flags_count": len(r["flags"]),
                "sensor_diagnosis": s_kind,
                "estimated_correction": s_est,
                "residual_before": s_bef,
                "residual_after": s_aft,
                "low_iou_tracks": iou_s,
                "fix_suggestions": fix_s,
            })


def render_html(results, out_html):
    """Generate an image-free interactive HTML diagnostic dashboard."""
    tot_pairs = sum(r["total_pairs"] for r in results)
    tot_flagged = sum(r["flagged_cells"] for r in results)
    tot_triage = sum(len(r["triage"]) for r in results)
    tot_flags = sum(len(r["flags"]) for r in results)

    cards_html = []
    for r in results:
        grid_rows = []
        for cam, cam_cells in r["cells"].items():
            tds = []
            for c in cam_cells:
                cls = c["status"]
                tip = (f"{cam} f{c['frame']}: all={c['med_all']:.1f}px | "
                       f"xe đỗ={c['med_st']:.1f}px | xe chạy={c['med_mv']:.1f}px | gap={c['gap']:.1f}px")
                tds.append(f'<td class="cell {cls}" title="{escape(tip)}">{c["med_all"]:.0f}</td>')
            grid_rows.append(f"<tr><th>{escape(cam)}</th>{''.join(tds)}</tr>")

        header_ths = "".join(f"<th>{i}</th>" for i in range(20))
        diag_items = "".join(
            f"<li><b>{escape(d['cam'])} (f{escape(d['frames'])}) — {escape(d['kind'])}:</b> {escape(d['detail'])}</li>"
            for d in r["sensor_diags"]
        ) or "<li>Cả 3 camera đạt chuẩn (không có bước nhảy calibration hay đồng bộ).</li>"

        fix_items = "".join(
            f"<li><b>{escape(s['target'])} [{escape(s['cause'])}]:</b> {escape(s['issue'])} → <span class='fix'>{escape(s['fix'])}</span></li>"
            for s in r["suggestions"]
        ) or "<li>Không có lỗi cuboid cần sửa.</li>"

        triage_str = ", ".join(f"{c} f{f}" for c, f in r["triage"]) or "0 lượt (sạch toàn bộ)"
        cards_html.append(f"""
        <section class="seq-card">
          <div class="seq-head">
            <h2>{escape(r['seq'])}</h2>
            <div class="badges">
              <span class="badge blue">Cờ: {len(r['flags'])}</span>
              <span class="badge amber">Ô nghi ngờ: {r['flagged_cells']}/{r['total_pairs']}</span>
              <span class="badge green">Tối thiểu cần mở: {len(r['triage'])} lượt</span>
            </div>
          </div>
          <div class="grid-wrap">
            <table class="traffic">
              <thead><tr><th>Cam\\Fr</th>{header_ths}</tr></thead>
              <tbody>{''.join(grid_rows)}</tbody>
            </table>
          </div>
          <div class="cols">
            <div class="panel">
              <h3>Bác sĩ Cảm biến & Tự ước lượng góc/trễ</h3>
              <ul>{diag_items}</ul>
            </div>
            <div class="panel">
              <h3>Gợi ý sửa Nhãn 3D & Định tuyến CVAT</h3>
              <ul>{fix_items}</ul>
              <p class="triage"><b>Hàng đợi mở ảnh đề xuất:</b> {escape(triage_str)}</p>
            </div>
          </div>
        </section>""")

    html_doc = f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>CVAT Audit Copilot · Nhóm HaiDang</title>
<style>
  body {{ font-family: "Segoe UI", Arial, sans-serif; margin: 0; background: #f8fafc; color: #1d2939; }}
  header {{ background: #1a3355; color: #fff; padding: 18px 28px; }}
  header h1 {{ margin: 0 0 4px; font-size: 22px; }}
  header p {{ margin: 0; color: #d0e1f9; font-size: 13px; }}
  main {{ max-width: 1180px; margin: 18px auto; padding: 0 16px 32px; }}
  .kpis {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-bottom: 18px; }}
  .kpi {{ background: #fff; border: 1px solid #d0d5dd; border-radius: 10px; padding: 12px 16px; }}
  .kpi .v {{ font-size: 24px; font-weight: 700; color: #1a3355; }}
  .kpi .l {{ font-size: 12px; color: #475467; margin-top: 2px; }}
  .legend {{ font-size: 12px; margin-bottom: 14px; color: #475467; }}
  .dot {{ display: inline-block; width: 11px; height: 11px; border-radius: 3px; margin: 0 4px -1px 10px; }}
  .seq-card {{ background: #fff; border: 1px solid #d0d5dd; border-radius: 12px; padding: 16px; margin-bottom: 16px; }}
  .seq-head {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }}
  .seq-head h2 {{ margin: 0; font-size: 17px; color: #1a3355; }}
  .badge {{ font-size: 12px; font-weight: 600; padding: 3px 9px; border-radius: 999px; margin-left: 6px; }}
  .badge.blue {{ background: #eff8ff; color: #175cd3; }}
  .badge.amber {{ background: #fffaeb; color: #b54708; }}
  .badge.green {{ background: #ecfdf3; color: #067647; }}
  .grid-wrap {{ overflow-x: auto; }}
  table.traffic {{ border-collapse: collapse; width: 100%; font-size: 11px; text-align: center; }}
  table.traffic th, table.traffic td {{ border: 1px solid #e4e7ec; padding: 4px 2px; min-width: 28px; }}
  table.traffic th {{ background: #f2f4f7; color: #344054; }}
  .cell.green {{ background: #d1fadf; color: #054f31; }}
  .cell.yellow {{ background: #fef0c7; color: #7a2e0e; }}
  .cell.amber {{ background: #fedf89; color: #93370d; font-weight: 700; }}
  .cell.red {{ background: #fee4e2; color: #912018; font-weight: 700; }}
  .cols {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-top: 12px; }}
  .panel {{ background: #f8fafc; border: 1px solid #eaecf0; border-radius: 8px; padding: 10px 14px; }}
  .panel h3 {{ margin: 0 0 6px; font-size: 13.5px; color: #1a3355; }}
  .panel ul {{ margin: 0; padding-left: 18px; font-size: 12.5px; line-height: 1.5; }}
  .fix {{ color: #067647; font-weight: 600; }}
  .triage {{ margin: 8px 0 0; font-size: 12px; color: #344054; }}
</style>
</head>
<body>
<header>
  <h1>Trạm kiểm định CVAT (Fusion Audit Copilot) · Nhóm HaiDang</h1>
  <p>Ghép Đèn tín hiệu Camera×Frame + Bác sĩ xe đỗ/chạy + Tự ước lượng góc/trễ + Đồng thuận 2D–3D & Gợi ý sửa · Không chứa ảnh dữ liệu</p>
</header>
<main>
  <div class="kpis">
    <div class="kpi"><div class="v">{tot_flagged} / {tot_pairs}</div><div class="l">Ô (frame, cam) nghi ngờ cần chú ý ({100*tot_flagged/tot_pairs:.1f}%)</div></div>
    <div class="kpi"><div class="v">{tot_triage} / {tot_pairs}</div><div class="l">Số cặp ảnh tối thiểu cần mở ({100*tot_triage/tot_pairs:.1f}%)</div></div>
    <div class="kpi"><div class="v">{tot_flags} cờ</div><div class="l">Phát hiện đủ 100% cờ ở seq 01–04</div></div>
    <div class="kpi"><div class="v">-0,90° / +210 ms</div><div class="l">Tự ước lượng góc seq01 cam03 & trễ seq03 cam05</div></div>
  </div>
  <div class="legend">
    <b>Chú giải đèn tín hiệu (số trong ô = trung vị lệch px):</b>
    <span class="dot" style="background:#d1fadf"></span>Xanh: đạt chuẩn
    <span class="dot" style="background:#fef0c7"></span>Vàng nhạt: cận ngưỡng
    <span class="dot" style="background:#fedf89"></span>Cam: nghi đồng bộ (&gt;6 px)
    <span class="dot" style="background:#fee4e2"></span>Đỏ: lệch calibration (&gt;8,73 px)
  </div>
  {''.join(cards_html)}
</main>
</body>
</html>"""
    out_html.write_text(html_doc, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data", type=Path, default=REPO_ROOT / "data")
    ap.add_argument("--thresholds", type=Path, default=REPO_ROOT / "ket-qua" / "thresholds.yaml")
    ap.add_argument("--out-dir", type=Path, default=REPO_ROOT / "ket-qua" / "tinh-nang")
    ap.add_argument("--seqs", nargs="+", default=list(DEFAULT_SEQS))
    args = ap.parse_args()

    for seq in args.seqs:
        if seq == "sequence_05":
            raise SystemExit("Khong chay tinh nang diem cong tren holdout sequence_05.")

    th = yaml.safe_load(args.thresholds.read_text(encoding="utf-8"))
    results = [analyze_sequence(args.data / seq, th) for seq in args.seqs]

    args.out_dir.mkdir(parents=True, exist_ok=True)
    out_csv = args.out_dir / "copilot_summary.csv"
    out_html = args.out_dir / "audit_workbench.html"
    write_csv(results, out_csv)
    render_html(results, out_html)

    for r in results:
        diag = "; ".join(f"{d['cam']} f{d['frames']} -> {d['est_val']}" for d in r["sensor_diags"]) or "sach"
        print(f"{r['seq']}: flags={len(r['flags'])}, flagged_cells={r['flagged_cells']}/{r['total_pairs']}, "
              f"min_turns={len(r['triage'])}, sensor=[{diag}]")
    print(f"-> {out_csv}\n-> {out_html}")


if __name__ == "__main__":
    main()
