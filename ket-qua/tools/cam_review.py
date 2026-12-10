"""Chiếu hộp của snapshot lên ảnh camera VF để kiểm hướng đầu / đáy (ảnh chỉ ghi vào local/).

  python ket-qua/tools/cam_review.py ket-qua/snapshots/r0_L1.csv --data-vf data --ids 5582,5592 --out local/review/L1.jpg
Mặt trước hộp (theo yaw) tô đỏ, mũi tên vàng từ tâm đáy chỉ hướng đầu xe.
"""
import argparse, csv, glob, json, math, re
from pathlib import Path
import numpy as np
TW, TH = 360, 300
from PIL import Image, ImageDraw, ImageFont


def corners(b):
    c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
    out = []
    for dz in (-1, 1):
        for du, dv in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
            u, v = du * b["l"] / 2, dv * b["w"] / 2
            out.append((b["x"] + c * u - s * v, b["y"] + s * u + c * v, b["z"] + dz * b["h"] / 2))
    return np.array(out)


def project(cal, pts):
    T = np.linalg.inv(np.array(cal["cam_to_velo"]))
    p = (T @ np.c_[pts, np.ones(len(pts))].T)[:3].T
    z = p[:, 2]
    x, y = p[:, 0] / z, p[:, 1] / z
    k1, k2, p1, p2, k3 = cal["distortion"]
    r2 = x * x + y * y
    rad = 1 + k1 * r2 + k2 * r2 ** 2 + k3 * r2 ** 3
    xd = x * rad + 2 * p1 * x * y + p2 * (r2 + 2 * x * x)
    yd = y * rad + p1 * (r2 + 2 * y * y) + 2 * p2 * x * y
    K = np.array(cal["cam_intrinsic"])
    return np.c_[K[0, 0] * xd + K[0, 1] * yd + K[0, 2], K[1, 1] * yd + K[1, 2]], z, np.hypot(x, y)


def render(data, b):
    seq, idx = re.fullmatch(r"s(\d{2})f(\d{2})", b["frame"]).groups()
    root = data / f"sequence_{seq}"
    stamp = Path(sorted(glob.glob(str(root / "lidar" / "*.bin")))[int(idx)]).stem
    calib = json.loads((root / "calib.json").read_text())["calib"]
    W, H = 1920, 1020
    best = None
    for cam, cal in calib.items():
        img = root / "cameras" / cam / f"{stamp}.jpg"
        if not img.exists():
            continue
        uv, z, r = project(cal, corners(b))
        if (z <= 0.5).any() or r.max() > 1.3:
            continue
        inside = ((uv[:, 0] > 0) & (uv[:, 0] < W) & (uv[:, 1] > 0) & (uv[:, 1] < H)).mean()
        score = inside - 0.1 * r.mean()
        if inside > 0.5 and (best is None or score > best[0]):
            best = (score, cam, img, uv)
    if best is None:
        return None, None, None
    _, cam, img, uv = best
    T = np.linalg.inv(np.array(calib[cam]["cam_to_velo"]))
    c4 = np.c_[corners(b), np.ones(8)]
    depth = (T @ c4.T)[2]
    near = "TRUOC gan cam" if depth[[0, 1, 4, 5]].mean() < depth[[2, 3, 6, 7]].mean() else "SAU gan cam"
    im = Image.open(img).convert("RGB")
    d = ImageDraw.Draw(im)
    edges = [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)]
    for a, c in edges:
        front = a in (0, 1, 4, 5) and c in (0, 1, 4, 5)
        d.line([tuple(uv[a]), tuple(uv[c])], fill=(255, 40, 40) if front else (40, 255, 40), width=4 if front else 2)
    d.polygon([tuple(uv[i]) for i in (0, 1, 5, 4)], outline=(255, 40, 40))
    # mũi tên đáy: tâm -> giữa mặt trước
    cb = np.array([[b["x"], b["y"], b["z"] - b["h"] / 2],
                   [b["x"] + math.cos(b["yaw"]) * b["l"] / 2, b["y"] + math.sin(b["yaw"]) * b["l"] / 2, b["z"] - b["h"] / 2]])
    a2, _, _ = project(calib[cam], cb)
    d.line([tuple(a2[0]), tuple(a2[1])], fill=(255, 220, 0), width=5)
    x0, y0 = uv.min(0) - 120; x1, y1 = uv.max(0) + 120
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    crop = im.crop((int(x0), int(y0), int(x1), int(y1)))
    crop.thumbnail((TW, TH - 30))
    return crop, cam, near


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("snapshot", type=Path); ap.add_argument("--data-vf", type=Path, required=True)
    ap.add_argument("--ids", required=True); ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    want = a.ids.split(",")
    rows = {r["id"]: r for r in csv.DictReader(open(a.snapshot, encoding="utf-8"))}
    tiles = []
    for i in want:
        r = rows[i]
        b = {k: float(r[k]) for k in "x y z l w h yaw".split()}; b["frame"] = r["frame"]
        crop, cam, near = render(a.data_vf, b)
        label = f"{r['frame']} #{i} {r['class']} d={math.hypot(b['x'], b['y']):.0f}m " + (f"{cam} | {near}" if cam else "khong camera")
        tile = Image.new("RGB", (TW, TH), (30, 30, 30))
        if crop:
            tile.paste(crop, ((TW - crop.width) // 2, 30))
        ImageDraw.Draw(tile).text((6, 6), label, fill=(255, 255, 255), font=ImageFont.load_default(size=15))
        tiles.append(tile)
    cols = 4
    sheet = Image.new("RGB", (TW * cols, TH * math.ceil(len(tiles) / cols)), (0, 0, 0))
    for n, t in enumerate(tiles):
        sheet.paste(t, ((n % cols) * TW, (n // cols) * TH))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(a.out, quality=85)
    print(f"{len(tiles)} ô -> {a.out}")


if __name__ == "__main__":
    main()
