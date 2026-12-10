"""Flag cuboids for review using a local VF point cloud and a snapshot CSV."""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import sys

import numpy as np

try:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    from prelabel import bev_iou
finally:
    sys.path.pop(0)

FIELDS = "frame,id,class,x,y,z,l,w,h,yaw,occluded".split(",")
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}


class Context:
    def __init__(self, points, boxes):
        self.points = points
        self.boxes = boxes

    def footprint(self, box):
        dx = self.points[:, 0] - box["x"]
        dy = self.points[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in_box(self, box):
        u, v = self.footprint(box)
        z = self.points[:, 2]
        return self.points[(u <= box["l"] / 2) & (v <= box["w"] / 2)
                           & (abs(z - box["z"]) <= box["h"] / 2)]

    def ground_z(self, box):
        u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = self.points[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        return ground

    def size_range(self, cls):
        return tuple((low * 0.85, high * 1.15) for low, high in SIZES[cls])

    def neighbors(self, box, radius):
        return [other for other in self.boxes if other["id"] != box["id"]
                and math.hypot(other["x"] - box["x"], other["y"] - box["y"]) <= radius]


def rule_day(box, ctx):
    ground = ctx.ground_z(box)
    bottom = box["z"] - box["h"] / 2
    return ["E2"] if ground is not None and abs(bottom - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = ctx.size_range(box["cls"])
    return ["E3"] if any(not low <= box[axis] <= high
                          for axis, (low, high) in zip(("l", "w", "h"), bounds)) else []


def rule_pts(box, ctx):
    # Few points are a reason to inspect E6, including when a real object is occluded.
    return ["E6"] if len(ctx.points_in_box(box)) < 5 else []


def _yaw_gap(a, b, period=math.tau):
    d = abs(a - b) % period
    return min(d, period - d)


def rule_overlap(box, ctx):
    # E6 hộp trùng: BEV-IoU > 0,3 với hộp khác cùng frame. Chỉ cờ hộp ít điểm hơn
    # (hòa thì ID lớn hơn), để hộp thật không bị cờ cùng hộp ma.
    for other in ctx.boxes:
        if other["id"] != box["id"] and bev_iou(box, other) > 0.3:
            mine, theirs = len(ctx.points_in_box(box)), len(ctx.points_in_box(other))
            if mine < theirs or (mine == theirs and box["id"] > other["id"]):
                return ["E6"]
    return []


def rule_axis(box, ctx):
    # E1 lệch trục: trục chính PCA của cụm điểm lệch > 30° so với yaw.
    # Cụm lấy trong vòng tròn bán kính 0,45·l quanh tâm (không phụ thuộc hướng hộp,
    # nếu lấy đúng trong hộp thì hộp xoay sai sẽ cắt cụm theo hướng của chính nó),
    # bỏ điểm thấp hơn 0,3 m trên mặt đường (ground_z, hoặc đáy hộp nếu không ước được).
    # Chỉ áp dụng khi có ≥ 30 điểm và l/w > 1,5 (hộp đủ dài để trục có nghĩa).
    if box["l"] / box["w"] <= 1.5:
        return []
    p = ctx.points
    bottom = box["z"] - box["h"] / 2
    ground = ctx.ground_z(box)
    floor = max(bottom, ground if ground is not None else bottom) + 0.3
    pts = p[(np.hypot(p[:, 0] - box["x"], p[:, 1] - box["y"]) <= 0.45 * box["l"])
            & (p[:, 2] > floor) & (p[:, 2] <= bottom + box["h"])]
    if len(pts) < 30:
        return []
    xy = pts[:, :2] - pts[:, :2].mean(axis=0)
    _, vecs = np.linalg.eigh(np.cov(xy.T))
    axis = math.atan2(vecs[1, 1], vecs[0, 1])
    return ["E1"] if _yaw_gap(axis, box["yaw"], math.pi) > math.radians(30) else []


def rule_flip(box, ctx):
    # E1 ngược đầu: Car ngược > 150° so với trung vị hướng của ≥ 2 Car lân cận
    # trong 10 m có trục song song (lệch trục < 20°).
    if box["cls"] != "Car":
        return []
    yaws = [o["yaw"] for o in ctx.neighbors(box, 10) if o["cls"] == "Car"
            and _yaw_gap(o["yaw"], box["yaw"], math.pi) < math.radians(20)]
    if len(yaws) < 2:
        return []
    ref = math.atan2(float(np.median(np.sin(yaws))), float(np.median(np.cos(yaws))))
    return ["E1"] if _yaw_gap(box["yaw"], ref) > math.radians(150) else []


def rule_ground_ghost(box, ctx):
    # E6 hộp ma mặt đường: đa số (> 50%) điểm trong hộp nằm < 0,3 m trên ground_z.
    ground = ctx.ground_z(box)
    pts = ctx.points_in_box(box)
    if ground is None or len(pts) < 5:
        return []
    return ["E6"] if np.mean(pts[:, 2] < ground + 0.3) > 0.5 else []


def rule_vegetation(box, ctx):
    # E6 hộp ma trên hàng cây/bụi cây (thêm sau vòng 1, AI đề xuất, HUYEN duyệt).
    # Hàng cây có nhiều điểm nên R_PTS bỏ qua. Hai dấu hiệu, lấy trong dải 0,3 m trên đáy đến nóc hộp:
    #   - cụm điểm kéo dài liên tục ra ngoài hai đầu hộp: điểm trong 0,3–1,5 m ngoài đầu hộp > 10% điểm trong hộp
    #   - trung vị cường độ > 0,15 (lá cây phản xạ đều; thân xe phần lớn < 0,05)
    # Ngưỡng chọn trên 78 hộp ma / 224 hộp thật đã kiểm camera ở vòng 1 (số đo trong mẫu).
    u, v = ctx.footprint(box)
    z = ctx.points[:, 2]
    bottom = box["z"] - box["h"] / 2
    band = (z > bottom + 0.3) & (z < bottom + box["h"]) & (v <= box["w"] / 2)
    inside = band & (u <= box["l"] / 2)
    n = np.count_nonzero(inside)
    if n < 5:
        return []
    ends = np.count_nonzero(band & (u > box["l"] / 2 + 0.3) & (u <= box["l"] / 2 + 1.5))
    return ["E6"] if ends / n > 0.1 or np.median(ctx.points[inside, 3]) > 0.15 else []


def load_snapshot(path):
    boxes = {}
    seen = set()
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not set(FIELDS) <= set(reader.fieldnames or ()):
            raise ValueError(f"{path}: thiếu cột snapshot")
        for row in reader:
            f, ident = row["frame"], row["id"]
            key = f, ident
            box = {k: float(row[k]) for k in ("x", "y", "z", "l", "w", "h", "yaw")}
            if (key in seen or not ident or row["class"] not in SIZES
                    or not all(map(math.isfinite, box.values()))
                    or min(box["l"], box["w"], box["h"]) <= 0
                    or row["occluded"] not in {"0", "1"}):
                raise ValueError(f"{path}:{reader.line_num}: hộp không hợp lệ hoặc trùng ID")
            seen.add(key)
            if math.hypot(box["x"], box["y"]) <= 50:
                boxes.setdefault(f, []).append(dict(box, frame=f, id=ident, cls=row["class"],
                                                    occluded=row["occluded"] == "1"))
    return boxes


def load_points(data_dir, frame):
    match = re.fullmatch(r"s(\d{2})f(\d{2})", frame)
    if match is None:
        raise ValueError(f"Frame không hợp lệ: {frame}")
    seq, idx = match.groups()
    files = sorted((data_dir / f"sequence_{seq}" / "lidar").glob("*.bin"))
    if int(idx) >= len(files):
        raise ValueError(f"Không tìm thấy BIN VF cho {frame}")
    path = files[int(idx)]
    if not path.stat().st_size or path.stat().st_size % 16:
        raise ValueError(f"{path}: kích thước BIN không hợp lệ")
    return np.fromfile(path, dtype="<f4").reshape(-1, 4)


def compare_flags(flags, boxes, audit):
    """Quick check on one snapshot. Only meaningful when the audit errors still exist in it;
    on a K2 snapshot they were already fixed, so recall would be near zero by construction."""
    comparable = {(box["frame"], box["id"]) for frame in boxes.values() for box in frame}
    with audit.open(newline="", encoding="utf-8-sig") as handle:
        rows = csv.DictReader(handle)
        if not {"frame", "box_id", "ma_loi"} <= set(rows.fieldnames or ()):
            raise ValueError("Nhật ký thiếu frame, box_id hoặc ma_loi")
        keys = {(r["frame"], r["box_id"], r["ma_loi"]) for r in rows if r["ma_loi"]}
    observed = {key for key in keys if key[:2] in comparable}
    raised = {(f, ident, code) for f, ident, code, _ in flags}
    hits = len(observed & raised)
    return {"khop": hits, "audit_so_duoc": len(observed), "audit_ngoai_mau": len(keys - observed),
            "co_duy_nhat": len(raised), "recall": hits / len(observed) if observed else None,
            "precision": hits / len(raised) if raised else None}


def write_flags(handle, flags):
    writer = csv.writer(handle, lineterminator="\n")
    writer.writerow(("frame", "box_id", "ma_loi", "luat"))
    writer.writerows(flags)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--data-vf", type=Path, required=True)
    parser.add_argument("--audit", type=Path,
                        help="Chỉ để thử nhanh trên MỘT snapshot chưa sửa. Recall/precision cho báo cáo: "
                             "dùng scripts/script_eval.py (chạy trên snapshot T và K1, không phải K2)")
    parser.add_argument("--out", type=Path, help="Ghi cờ CSV UTF-8 trực tiếp vào tệp")
    args = parser.parse_args()
    rules = [(f"R_{name[5:].upper()}", rule) for name, rule in globals().items()
             if name.startswith("rule_") and callable(rule)]
    try:
        boxes = load_snapshot(args.snapshot)
        flags = []
        for frame, rows in boxes.items():
            ctx = Context(load_points(args.data_vf, frame), rows)
            for box in rows:
                for label, rule in rules:
                    flags.extend((frame, box["id"], code, label) for code in rule(box, ctx))
        summary = {"cuboid": sum(map(len, boxes.values())), "co": len(flags)}
        if args.audit:
            summary.update(compare_flags(flags, boxes, args.audit))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    if args.out:
        with args.out.open("w", encoding="utf-8", newline="") as handle:
            write_flags(handle, flags)
    else:
        write_flags(sys.stdout, flags)
    print(json.dumps(summary, ensure_ascii=False), file=sys.stderr)


if __name__ == "__main__":
    main()
