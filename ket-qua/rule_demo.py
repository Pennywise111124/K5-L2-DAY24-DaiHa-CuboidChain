"""Ca tự tạo minh họa các luật mới của checks.py (ghi riêng, không tính vào số đo).

Chạy: python ket-qua/rule_demo.py
"""

import importlib.util
import math
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("checks", Path(__file__).with_name("checks.py"))
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)
rng = np.random.default_rng(24)


def ground(x0, x1, y0, y1, step=0.25):
    xs, ys = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step))
    return np.c_[xs.ravel(), ys.ravel(), rng.normal(-1.7, 0.02, xs.size), np.zeros(xs.size)]


def car_cloud(x, y, yaw, l=4.5, w=1.8, h=1.5, n=400):
    u, v = rng.uniform(-l / 2, l / 2, n), rng.uniform(-w / 2, w / 2, n)
    z = rng.uniform(-1.7 + 0.3, -1.7 + h, n)
    c, s = math.cos(yaw), math.sin(yaw)
    return np.c_[x + c * u - s * v, y + s * u + c * v, z, np.zeros(n)]


def box(ident, x, y, yaw, cls="Car", l=4.5, w=1.8, h=1.5):
    return dict(frame="demo", id=str(ident), cls=cls, x=x, y=y, z=-1.7 + h / 2,
                l=l, w=w, h=h, yaw=yaw, occluded=False)


CASES = []

# 1. Ba xe đỗ song song, hộp đúng → không luật mới nào cờ.
cars = [(10, 0), (10, 3), (10, 6)]
pts = np.vstack([ground(0, 25, -5, 15)] + [car_cloud(x, y, 0.0) for x, y in cars])
CASES.append(("Hộp đúng (đối chứng)", pts, [box(i + 1, x, y, 0.0) for i, (x, y) in enumerate(cars)], set()))

# 2. Hộp trùng: hộp 2 lệch 0,4 m so với hộp 1 và chứa ít điểm hơn.
CASES.append(("Hộp trùng", pts, [box(1, 10, 0, 0.0), box(2, 10.4, 0.6, 0.0)] + [box(3, 10, 6, 0.0)],
              {("2", "E6", "R_OVERLAP")}))

# 3. Lệch trục: hộp xoay 45° so với cụm điểm.
CASES.append(("Lệch trục 45°", pts, [box(1, 10, 0, math.radians(45))], {("1", "E1", "R_AXIS")}))

# 4. Ngược đầu: xe giữa có yaw = π trong khi hai xe cạnh có yaw = 0.
CASES.append(("Ngược đầu", pts, [box(1, 10, 0, 0.0), box(2, 10, 3, math.pi), box(3, 10, 6, 0.0)],
              {("2", "E1", "R_FLIP")}))

# 5. Hộp ma: hộp đặt trên mặt đường trống, hạ thấp nên chỉ chứa điểm mặt đất.
ghost = box(9, 20, 12, 0.0)
ghost["z"] = -1.7 + 0.2
CASES.append(("Hộp ma mặt đường", pts, [box(1, 10, 0, 0.0), ghost], {("9", "E6", "R_GROUND_GHOST")}))

NEW = {"R_OVERLAP", "R_AXIS", "R_FLIP", "R_GROUND_GHOST"}
rules = [(f"R_{n[5:].upper()}", f) for n, f in vars(checks).items() if n.startswith("rule_") and callable(f)]
ok = 0
for name, points, boxes, expected in CASES:
    ctx = checks.Context(points, boxes)
    got = {(b["id"], code, label) for b in boxes for label, rule in rules if label in NEW
           for code in rule(b, ctx)}
    passed = got == expected
    ok += passed
    print(f"{'ĐẠT ' if passed else 'LỖI '} {name}: mong đợi {sorted(expected)} · nhận {sorted(got)}")
print(f"{ok}/{len(CASES)} ca đạt")
