"""Vẽ mọi hộp của một frame lên cả 7 camera (ảnh chỉ ghi vào local/) để quét thiếu vật E5.

  python ket-qua/tools/frame_sweep.py ket-qua/snapshots/r2_L4_K2.csv s03f27 --data-vf data --out local/review/sweep_L4.jpg
"""
import argparse, csv, glob, json, math, re, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
from cam_review import corners, project

ap = argparse.ArgumentParser()
ap.add_argument("snapshot"); ap.add_argument("frame"); ap.add_argument("--data-vf", type=Path, required=True)
ap.add_argument("--out", type=Path, required=True)
a = ap.parse_args()
seq, idx = re.fullmatch(r"s(\d{2})f(\d{2})", a.frame).groups()
root = a.data_vf / f"sequence_{seq}"
stamp = Path(sorted(glob.glob(str(root / "lidar" / "*.bin")))[int(idx)]).stem
calib = json.loads((root / "calib.json").read_text())["calib"]
boxes = [r for r in csv.DictReader(open(a.snapshot, encoding="utf-8")) if r["frame"] == a.frame]
tiles = []
for cam, cal in calib.items():
    im = Image.open(root / "cameras" / cam / f"{stamp}.jpg").convert("RGB")
    d = ImageDraw.Draw(im)
    for r in boxes:
        b = {k: float(r[k]) for k in "x y z l w h yaw".split()}
        uv, z, rr = project(cal, corners(b))
        if (z <= 0.5).any() or rr.max() > 1.3:
            continue
        for i, j in [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)]:
            d.line([tuple(uv[i]), tuple(uv[j])], fill=(0, 255, 0), width=3)
        d.text(tuple(uv[4]), f"{r['id']} {r['class'][:3]} {math.hypot(b['x'], b['y']):.0f}m", fill=(255, 255, 0),
               font=ImageFont.load_default(size=28))
    im.thumbnail((720, 400))
    ImageDraw.Draw(im).text((8, 8), cam, fill=(255, 0, 0), font=ImageFont.load_default(size=24))
    tiles.append(im)
sheet = Image.new("RGB", (720 * 2, 400 * math.ceil(len(tiles) / 2)))
for n, t in enumerate(tiles):
    sheet.paste(t, ((n % 2) * 720, (n // 2) * 400))
a.out.parent.mkdir(parents=True, exist_ok=True); sheet.save(a.out, quality=85)
print(f"{len(boxes)} hộp, {len(tiles)} camera -> {a.out}")
