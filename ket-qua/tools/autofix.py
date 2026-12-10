"""Đề xuất sửa tự động (có AI hỗ trợ, coach cho phép) cho một snapshot: chỉ sửa đáy z (E2).

Chỉ sửa khi hai bằng chứng khớp nhau trong 0,25 m:
  ground_z  = mặt đường ước từ vành 4 m quanh hộp (checks.Context.ground_z)
  low_pts   = phân vị 2% độ cao các điểm nằm trong footprint hộp (bánh xe / chân)
và đáy hiện tại lệch > 0,15 m so với trung bình hai giá trị đó. Thêm chốt thứ ba: nếu mặt đường
ước cao hơn nền rộng (phân vị 5% trong bán kính 8 m) quá 0,3 m, phần dưới vật có thể bị che,
cả hai bằng chứng cùng sai → "xem_tay". Hộp không đủ bằng chứng
được ghi "xem_tay". Không xoay, không xóa, không đổi lớp: các lỗi đó cần camera.

  python ket-qua/tools/autofix.py ket-qua/snapshots/r0_L2.csv --data-vf data --out local/fix_L2.csv
"""

import argparse
import csv
import importlib.util
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("checks", Path(__file__).resolve().parents[1] / "checks.py")
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)


def low_pts(ctx, box):
    u, v = ctx.footprint(box)
    z = ctx.points[(u <= box["l"] / 2) & (v <= box["w"] / 2), 2]
    return float(np.percentile(z, 2)) if len(z) >= 10 else None


def wide_floor(ctx, box):
    p = ctx.points
    z = p[np.hypot(p[:, 0] - box["x"], p[:, 1] - box["y"]) <= 8, 2]
    return float(np.percentile(z, 5)) if len(z) >= 50 else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("snapshot", type=Path)
    ap.add_argument("--data-vf", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    boxes = checks.load_snapshot(args.snapshot)
    out, n_fix, n_manual = [], 0, 0
    for frame, rows in sorted(boxes.items()):
        ctx = checks.Context(checks.load_points(args.data_vf, frame), rows)
        for b in rows:
            bottom = b["z"] - b["h"] / 2
            g, w = ctx.ground_z(b), low_pts(ctx, b)
            if g is None or w is None:
                if checks.rule_day(b, ctx):
                    out.append((frame, b["id"], b["cls"], "xem_tay", "", round(bottom, 2), "thiếu bằng chứng mặt đường"))
                    n_manual += 1
                continue
            target = (g + w) / 2
            gap = bottom - target
            floor = wide_floor(ctx, b)
            if floor is not None and target - floor > 0.3 and abs(gap) > 0.15:
                out.append((frame, b["id"], b["cls"], "xem_tay", "", round(bottom, 2),
                            f"mặt đường ước {target:.2f} cao hơn nền rộng {floor:.2f}: có thể bị che phần dưới"))
                n_manual += 1
                continue
            if abs(g - w) > 0.25:
                if abs(bottom - g) > 0.3:
                    out.append((frame, b["id"], b["cls"], "xem_tay", "", round(bottom, 2),
                                f"ground_z {g:.2f} và điểm thấp {w:.2f} lệch nhau {abs(g - w):.2f} m"))
                    n_manual += 1
                continue
            if abs(gap) > 0.15:
                new_z = target + b["h"] / 2
                out.append((frame, b["id"], b["cls"], "sua_day", round(new_z, 3), round(bottom, 2),
                            f"đáy {'cao' if gap > 0 else 'chìm'} {abs(gap):.2f} m so với mặt đường {target:.2f}"))
                n_fix += 1
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(("frame", "id", "class", "hanh_dong", "z_moi", "day_cu", "ly_do"))
        wr.writerows(out)
    print(f"{n_fix} hộp sửa đáy, {n_manual} hộp cần xem tay -> {args.out}")


if __name__ == "__main__":
    main()
