"""Áp quyết định sửa vào task CVAT, giữ nguyên mọi thuộc tính không nhắc tới.

Nhận một hoặc nhiều CSV:
  fix_<L>.csv  (autofix.py)   : hanh_dong=sua_day, cột z_moi
  cam_<L>.csv  (kiểm camera)  : hanh_dong=xoay | xoa | sua_hop (class,x,y,z,l,w,h,yaw)

  python ket-qua/tools/apply_fix.py local/fix_L2.csv [local/cam_L2.csv] --host http://localhost:8080 --user <TK> --task 26
"""
import argparse, csv, getpass, math, os
from cvat_sdk import make_client, models

ap = argparse.ArgumentParser()
ap.add_argument("files", nargs="+"); ap.add_argument("--host", required=True)
ap.add_argument("--user", required=True); ap.add_argument("--task", type=int, required=True)
a = ap.parse_args()
todo = {}
for path in a.files:
    for r in csv.DictReader(open(path, encoding="utf-8")):
        if r["hanh_dong"] in {"sua_day", "xoay", "xoa", "sua_hop"}:
            todo.setdefault(int(r["id"]), []).append(r)
pw = os.environ.get("CVAT_PASSWORD") or getpass.getpass("Mật khẩu CVAT: ")
with make_client(a.host, credentials=(a.user, pw)) as client:
    task = client.tasks.retrieve(a.task)
    labels = {l.name: l.id for l in task.get_labels()}
    upd, dele, n = [], [], {}
    for s in task.get_annotations().shapes:
        if s.id not in todo:
            continue
        pts, label = list(s.points), s.label_id
        acts = todo[s.id]
        if any(r["hanh_dong"] == "xoa" for r in acts):
            dele.append(models.LabeledShapeRequest(id=s.id, type=s.type, frame=s.frame, label_id=s.label_id, points=pts))
            n["xoa"] = n.get("xoa", 0) + 1
            continue
        for r in acts:
            if r["hanh_dong"] == "sua_day":
                pts[2] = float(r["z_moi"])
            elif r["hanh_dong"] == "xoay":
                pts[5] = (pts[5] + math.pi) % math.tau
            elif r["hanh_dong"] == "sua_hop":
                pts[0], pts[1], pts[2] = float(r["x"]), float(r["y"]), float(r["z"])
                pts[5], pts[6], pts[7], pts[8] = float(r["yaw"]), float(r["l"]), float(r["w"]), float(r["h"])
                label = labels[r["class"]]
            n[r["hanh_dong"]] = n.get(r["hanh_dong"], 0) + 1
        upd.append(models.LabeledShapeRequest(
            id=s.id, type=s.type, frame=s.frame, label_id=label, points=pts,
            occluded=s.occluded, outside=getattr(s, "outside", False), z_order=s.z_order,
            rotation=s.rotation, group=s.group, source="semi-auto",
            attributes=[] if label != s.label_id else
            [models.AttributeValRequest(spec_id=x.spec_id, value=x.value) for x in s.attributes]))
    api = client.api_client.tasks_api
    if upd:
        api.partial_update_annotations(id=a.task, action="update",
                                       patched_labeled_data_request=models.PatchedLabeledDataRequest(shapes=upd))
    if dele:
        api.partial_update_annotations(id=a.task, action="delete",
                                       patched_labeled_data_request=models.PatchedLabeledDataRequest(shapes=dele))
    missing = sorted(set(todo) - {s.id for s in upd} - {s.id for s in dele})
print(f"Task {a.task}: {n}" + (f"; không thấy ID {missing}" if missing else ""))
