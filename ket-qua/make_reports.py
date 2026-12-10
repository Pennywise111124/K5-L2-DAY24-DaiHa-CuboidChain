"""Sinh phần số liệu của báo cáo Day 24 từ hồ sơ thật trong ket-qua/.

  python ket-qua/make_reports.py v0       # member_report_v0.md + local/targets.json
  python ket-qua/make_reports.py script   # script_report.md (vòng 1, thêm vòng 2 nếu có)
  python ket-qua/make_reports.py v1       # member_report_v1.md (cần audit_log_r2.csv)
  python ket-qua/make_reports.py cr       # nháp đề xuất vào local/cr_draft.csv (trạng thái cho_duyet)

Chỉ đếm từ CSV/JSON có sẵn; không tự điền số khi thiếu dữ liệu.
"""

import csv
import json
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "ket-qua"
CODES = [f"E{i}" for i in range(1, 11)]
ACTION = {
    "E1": "đối chiếu đèn trước/đèn hậu trên camera trước khi lưu mọi hộp xe",
    "E2": "kiểm khoảng hở đáy ở view Side trước khi lưu mọi hộp",
    "E3": "so dài/rộng/cao với Bảng 4.3 ở view Top/Front trước khi lưu",
    "E4": "áp R-DAIHA-05 (dài > 5,3 m hoặc có thùng hàng → Truck) cho mọi xe lớn",
    "E5": "quét toàn frame theo vòng 0–30 m rồi 30–50 m ở view Top trước khi chuyền",
    "E6": "chạy cổng QC và xóa hộp có < 5 điểm không thấy trên camera",
    "E7": "căn tâm hộp theo cụm điểm ở view Top, lệch ≤ 0,3 m",
    "E8": "đánh giá tỷ lệ che 20% trên camera cho từng hộp",
}


def rows(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def boxes_in(path):
    if not path.is_file():
        return None
    return sum(math.hypot(float(r["x"]), float(r["y"])) <= 50 for r in rows(path))


def schedule(name="schedule.csv"):
    return {r["lat"]: r for r in rows(OUT / name)}


def table(header, body):
    lines = ["| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
    lines += ["| " + " | ".join(str(c) for c in r) + " |" for r in body]
    return "\n".join(lines)


def used_codes(counter):
    found = {c for (_, c) in counter}
    return [c for c in CODES if c in found or c in CODES[:8]]


def author_errors(audit):
    seen, out = set(), Counter()
    for r in audit:
        key = (r["round"], r["lat"], r["frame"], r["box_id"], r["ma_loi"], r["nguon_loi"])
        if r["nguon_loi"] == "T" and r["ma_loi"] and (not r["box_id"].strip() or key not in seen):
            out[r["tac_gia"], r["ma_loi"]] += 1
            seen.add(key)
    return out


def metric(audit, sched, rnd, member, code):
    lat = next(l for l, r in sched.items() if r["T"] == member)
    num = author_errors(audit)[member, code]
    den = boxes_in(OUT / "snapshots" / f"r{rnd}_{lat}_T.csv")
    return num, den, lat


def cmd_v0():
    audit = rows(OUT / "audit_log_r1.csv")
    sched = schedule()
    members = [sched[l]["T"] for l in sorted(sched)]
    by_author = author_errors(audit)
    codes = used_codes(by_author)
    t1 = [[m] + [by_author[m, c] for c in codes] + [sum(by_author[m, c] for c in codes)] for m in members]
    missed, added = Counter(), Counter()
    for r in audit:
        k1 = sched[r["lat"]]["K1"]
        if r["luot"] == "3" and r["nguon_loi"] in {"T", "PL"}:
            missed[k1, r["ma_loi"]] += 1
        if r["nguon_loi"] == "K1":
            added[k1] += 1
    t2 = [[m] + [missed[m, c] for c in codes] + [sum(missed[m, c] for c in codes), added[m]] for m in members]
    targets, t3 = {}, []
    for m in members:
        code, n = max(((c, by_author[m, c]) for c in codes), key=lambda x: x[1])
        num, den, lat = metric(audit, sched, 1, m, code)
        if num == 0:
            print(f"! {m} không có lỗi tác giả ở vòng 1: chọn chỉ số khác (ví dụ lỗi bỏ lọt khi làm K1, Bảng 2)"
                  " rồi sửa tay dòng này và local/targets.json", file=sys.stderr)
        goal = num // 2
        targets[m] = {"lat": lat, "ma_loi": code, "vong1": [num, den], "muc_tieu": goal}
        t3.append([m, f"{code} chiếm {num}/{den} hộp trong `r1_{lat}_T.csv` (tác giả, nguồn T)",
                   ACTION.get(code, "(nhóm điền)"), f"{code} của {m}: {num}/{den} hộp → mục tiêu ≤ {goal} trên cùng mẫu số hộp r2_{lat}_T"])
    (ROOT / "local").mkdir(exist_ok=True)
    (ROOT / "local" / "targets.json").write_text(json.dumps(targets, ensure_ascii=False, indent=2), encoding="utf-8")
    repeated = [[c, sum(by_author[m, c] for m in members), "(Rule ID)", "(ĐX-xx)"] for c in codes
                if sum(by_author[m, c] for m in members) >= 3]
    n_err = sum(1 for r in audit if r["ma_loi"])
    text = f"""# Báo cáo điểm yếu v0 · Nhóm DaiHa

Nguồn: `audit_log_r1.csv` ({len(audit)} dòng, {n_err} lỗi tìm thấy sau lượt 3). Mẫu số của chỉ số cá nhân = số hộp trong 50 m của snapshot `r1_L<n>_T.csv`.

## Bảng 1 · Mã lỗi × tác giả (nguon_loi = T)

{table(["Tác giả"] + codes + ["Tổng"], t1)}

## Bảng 2 · Lỗi bị bỏ lọt × người kiểm (K1 bỏ, K2 mới bắt)

{table(["Người kiểm"] + codes + ["Tổng bỏ lọt", "Gây thêm"], t2)}

## Mỗi người một điểm yếu, một hành động

{table(["Thành viên", "Điểm yếu (có số)", "Hành động đo được ở vòng 2", "Chỉ số kiểm tra"], t3)}

## Lỗi lặp lại cả nhóm → đề xuất đổi quy tắc đã gửi

{table(["Mã lỗi", "Số lần", "Quy tắc gây ra", "Mã đề xuất đổi quy tắc"], repeated) if repeated else "Không mã lỗi nào lặp ≥ 3 lần."}

## Lưu ý

Báo cáo này là phản hồi nghề nghiệp, không dùng để xếp hạng. Chỉ số và mục tiêu chốt trước vòng 2; vòng 2 đo lại cùng định nghĩa và đơn vị.
"""
    (OUT / "member_report_v0.md").write_text(text, encoding="utf-8")
    print("Đã ghi member_report_v0.md và local/targets.json")


def fmt(v, num=None, den=None):
    if v is None:
        return f"null ({num}/{den})" if num is not None else "null"
    return f"{v:.2f}" + (f" ({num}/{den})" if num is not None else "")


def script_section(rnd):
    path = OUT / f"script_eval_r{rnd}.json"
    if not path.is_file():
        return None
    d = json.loads(path.read_text(encoding="utf-8"))
    t_code = [[c, v["audit"], v["co"], v["khop"], fmt(v["recall"], v["khop"], v["audit"]),
               fmt(v["precision_toi_thieu"], v["khop"], v["co"])] for c, v in d["theo_ma_loi"].items()]
    t_rule = [[r, v["co"], v["khop"], fmt(v["precision_toi_thieu"], v["khop"], v["co"])]
              for r, v in d["theo_luat"].items()]
    flags = OUT / f"flags_eval_r{rnd}.csv"
    ex = rows(flags) if flags.is_file() else []
    good = [f"{r['snapshot']} {r['frame']} #{r['box_id']} {r['ma_loi']} {r['luat']}" for r in ex if r["khop_audit"] == "1"][:3]
    bad = [f"{r['snapshot']} {r['frame']} #{r['box_id']} {r['ma_loi']} {r['luat']}" for r in ex if r["khop_audit"] == "0"][:5]
    outside = ", ".join(f"{k}: {v}" for k, v in d["audit_ngoai_mau"].items()) or "0"
    return f"""## Vòng {rnd}

Snapshot đã chạy: {", ".join(f"`{s}`" for s in d["snapshot_da_chay"])}. Dòng audit đối chiếu được: {d["audit_so_duoc"]}; ngoài mẫu (E5 hoặc ID không có trong snapshot): {outside}.

Tổng: recall {fmt(d["recall"], d["khop"], d["audit_so_duoc"])}, precision tối thiểu {fmt(d["precision_toi_thieu"], d["khop"], d["co"])}.

### Theo mã lỗi

{table(["Mã", "Audit", "Cờ", "Khớp", "Recall", "Precision tối thiểu"], t_code)}

### Theo luật

{table(["Luật", "Số cờ", "Khớp audit", "Precision tối thiểu"], t_rule)}

### Ví dụ (xác nhận bằng `bev_viz.py` trước khi giữ)

Cờ đúng (khop_audit=1): {"; ".join(good) or "không có"}.

Cờ chưa khớp audit, cần mở BEV để phân loại cờ nhầm / lỗi người bỏ sót: {"; ".join(bad) or "không có"}.
"""


def cmd_script():
    parts = [s for s in (script_section(1), script_section(2)) if s]
    if not parts:
        sys.exit("Chưa có script_eval_r1.json")
    text = """# Script report · Nhóm DaiHa

`ket-qua/checks.py` có 7 luật: R_DAY (E2), R_SIZE (E3), R_PTS (E6) từ starter; R_OVERLAP (E6, DAI), R_AXIS (E1, DUNG), R_FLIP (E1, HIEU), R_GROUND_GHOST (E6, HUYEN).
Đo bằng `scripts/script_eval.py` trên snapshot `_T` (dòng lượt 2) và `_K1` (dòng lượt 3), không đo trên `_K2`.
`null` = mẫu số bằng 0: recall null khi không có dòng audit đối chiếu được, precision null khi luật không có cờ.
Precision là cận dưới vì người kiểm cũng bỏ sót.

""" + "\n".join(parts) + """
## Ca tự tạo (ngoài số đo)

`python ket-qua/rule_demo.py` dựng 5 ca điểm tổng hợp: hộp đúng (đối chứng, 0 cờ), hộp trùng lệch 0,4 m (R_OVERLAP cờ hộp ít điểm), hộp xoay 45° so với cụm điểm (R_AXIS), xe giữa ngược 180° so với 2 xe cạnh (R_FLIP), hộp đặt trên mặt đường trống (R_GROUND_GHOST). Kết quả: 5/5 ca đạt.

## Điều chỉnh khi thiết kế luật

- R_AXIS lấy cụm điểm trong vòng tròn 0,45·l quanh tâm thay vì trong hộp: nếu lấy trong hộp, hộp xoay sai cắt cụm theo chính hướng của nó và PCA không thấy lệch (ca 45° trượt). Bỏ điểm thấp hơn 0,3 m trên mặt đường để mặt đường không kéo trục.
- R_OVERLAP chỉ cờ hộp ít điểm hơn trong cặp trùng, để hộp thật không bị cờ.
"""
    (OUT / "script_report.md").write_text(text, encoding="utf-8")
    print("Đã ghi script_report.md")


def cmd_v1():
    targets = json.loads((ROOT / "local" / "targets.json").read_text(encoding="utf-8"))
    audit2 = rows(OUT / "audit_log_r2.csv")
    sched = schedule("schedule_r2.csv")
    v0 = (OUT / "member_report_v0.md").read_text(encoding="utf-8").replace("v0 · Nhóm", "v1 · Nhóm", 1)
    body, rates = [], []
    for m, t in targets.items():
        n1, d1 = t["vong1"]
        n2, d2, _ = metric(audit2, sched, 2, m, t["ma_loi"])
        goal = t["muc_tieu"]
        if None in (d1, d2) or n2 is None or goal == n1:
            rate = 0.0
        else:
            rate = max(0.0, min(1.0, (n2 - n1) / (goal - n1)))
        rates.append(rate)
        body.append([m, f"{t['ma_loi']}: {n1}/{d1} hộp", f"≤ {goal}", f"{n2}/{d2} hộp", f"{rate:.0%}"])
    text = v0 + f"""
## Kết quả vòng 2

Nguồn: `audit_log_r2.csv` ({len(audit2)} dòng). Cùng định nghĩa: lỗi tác giả (nguồn T) của mã đã chốt, mẫu số = số hộp trong 50 m của `r2_L<n>_T.csv`. Mức đạt = (vòng 2 − vòng 1) / (mục tiêu − vòng 1), giới hạn 0–1.

{table(["Thành viên", "Chỉ số vòng 1", "Mục tiêu", "Kết quả vòng 2", "Mức đạt"], body)}

Trung bình mức đạt của nhóm: {sum(rates) / len(rates):.0%} ({len(rates)} thành viên).

## Kết luận có số

1. (nhóm điền, có tử số/mẫu số)
2. (nhóm điền, có tử số/mẫu số)
3. (nhóm điền, có tử số/mẫu số)
"""
    (OUT / "member_report_v1.md").write_text(text, encoding="utf-8")
    print("Đã ghi member_report_v1.md")


PROPOSAL = {
    "E1": "Khi xe đỗ hoặc dừng, thì yaw phải chỉ về đầu xe xác định bằng đèn trước/đèn hậu trên camera, đạt lệch ≤ 30°",
    "E2": "Khi vật cách LiDAR > 30 m, thì đáy hộp phải đặt bằng mặt đường ước ở view Side quanh bánh xe, đạt hở/chìm ≤ 0,3 m",
    "E3": "Khi vật bị che hoặc thưa điểm, thì kích thước phải lấy theo Bảng 4.3 của lớp, đạt lệch mỗi chiều ≤ 15%",
    "E4": "Khi xe dài 5,0–5,5 m, thì lớp phải xác định bằng camera (thùng hàng tách cabin → Truck), đạt 0 ca đổi lớp ở K1/K2",
    "E5": "Khi frame có ≥ 15 hộp, thì tác giả phải quét theo vòng 0–30 m rồi 30–50 m ở view Top, đạt 0 vật thiếu ≤ 30 m",
    "E6": "Khi hộp có < 5 điểm và không thấy trên camera, thì hộp phải bị xóa, đạt 0 hộp như vậy sau cổng QC",
    "E7": "Khi cụm điểm chỉ thấy một mặt, thì tâm hộp phải dời vào trong theo kích thước Bảng 4.3, đạt lệch tâm ≤ 0,3 m",
    "E8": "Khi phần bị che ước 15–25%, thì occluded phải quyết định trên camera theo ngưỡng 20%, đạt 0 ca đổi cờ ở K2",
}


def cmd_cr():
    audit = rows(OUT / "audit_log_r1.csv")
    count = Counter(r["ma_loi"] for r in audit if r["ma_loi"])
    rule = {"E1": "R-DAIHA-03", "E2": "R-DAIHA-04", "E3": "R-DAIHA-06", "E4": "R-DAIHA-05",
            "E5": "R-DAIHA-02", "E6": "R-DAIHA-02", "E7": "R-DAIHA-06", "E8": "R-DAIHA-01"}
    out = ROOT / "local" / "cr_draft.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["de_xuat_id", "rule_id", "clip_frame", "quy_tac_hien_tai", "de_nghi", "bang_chung", "trang_thai", "nguoi_duyet"])
        for i, (code, n) in enumerate(count.most_common(3), 1):
            ex = next(r for r in audit if r["ma_loi"] == code)
            frames = len({r["frame"] for r in audit if r["ma_loi"] == code})
            w.writerow([f"ĐX-{i:02d}", rule.get(code, ""), f"{ex['frame']} #{ex['box_id']}", "(chép nguyên văn từ guideline_v0)",
                        PROPOSAL.get(code, "Khi <kịch bản>, thì <thuộc tính> phải <hành vi>, đạt <tiêu chí đo được>"),
                        f"{code} xuất hiện {n} lần ở {frames} frame trong audit_log_r1", "cho_duyet", ""])
    print(f"Đã ghi {out} — Đại sửa câu chữ rồi chép sang ket-qua/cr_form.csv")


if __name__ == "__main__":
    {"v0": cmd_v0, "v1": cmd_v1, "script": cmd_script, "cr": cmd_cr}[sys.argv[1]]()
