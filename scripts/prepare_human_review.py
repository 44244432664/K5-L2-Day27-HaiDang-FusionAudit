"""Prepare Day 27 human-review tasks without running detection or inspecting images.

Run from the repository root. Coach ZIPs are unpacked into ignored data/;
CVAT ZIPs and intermediate annotation payloads stay in the system temp folder.
"""
from pathlib import Path
import argparse
import hashlib
import json
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_cvat_task import build
from push_cvat_labels import LABEL_SPEC, build_tracks_payload


def prepare():
    data = ROOT / "data"
    bundles = Path(tempfile.gettempdir()) / "day27-human-review-cvat"
    bundles.mkdir(parents=True, exist_ok=True)
    for name in ("day27_practice.zip", "day27_holdout_seq05.zip"):
        with zipfile.ZipFile(ROOT / name) as archive:
            names = archive.namelist()
            if any("coach" in Path(n).parts or any(p.startswith("coach_") for p in Path(n).parts) for n in names):
                raise SystemExit("Coach directory found. Stop and notify the coach.")
            for entry in archive.infolist():
                target = (data / entry.filename).resolve()
                if not target.is_relative_to(data.resolve()):
                    raise SystemExit("Unsafe ZIP entry")
                if entry.is_dir():
                    target.mkdir(parents=True, exist_ok=True)
                elif target.exists():
                    if hashlib.sha256(target.read_bytes()).digest() != hashlib.sha256(archive.read(entry)).digest():
                        raise SystemExit(f"Existing data differs; preserve it: {target}")
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(archive.read(entry))
    manifest = []
    for n in range(1, 6):
        seq = f"sequence_{n:02}"
        seqdir = data / seq
        output = bundles / f"seq{n:02}.zip"
        build(seqdir, output)
        tracks = build_tracks_payload(seqdir / "labels.json", {i: i for i in range(20)}, 0, 0)
        payload = {"tags": [], "shapes": [], "tracks": tracks}
        (bundles / f"seq{n:02}.annotations.json").write_text(json.dumps(payload), encoding="utf-8")
        spec = {"name": f"D27-HaiDang-HUMAN-REVIEW-seq{n:02}", "labels": LABEL_SPEC}
        (bundles / f"seq{n:02}.task.json").write_text(json.dumps(spec), encoding="utf-8")
        with zipfile.ZipFile(output) as archive:
            if archive.testzip():
                raise SystemExit(f"Corrupt task ZIP: {output}")
            names = archive.namelist()
            counts = {ext: sum(x.endswith(ext) for x in names) for ext in (".pcd", ".jpg", ".jpg.json")}
        item = {"sequence": seq, "name": spec["name"], "zip": str(output),
                "tracks": len(tracks), "cuboids": sum(not s["outside"] for t in tracks for s in t["shapes"]),
                "counts": counts, "zip_sha256": hashlib.sha256(output.read_bytes()).hexdigest()}
        manifest.append(item)
        print(json.dumps(item))
    (bundles / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Bundles: {bundles}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    prepare()
