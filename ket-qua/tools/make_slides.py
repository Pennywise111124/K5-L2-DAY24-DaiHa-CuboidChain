"""Sinh ket-qua/present.pdf (5 slide 16:9) từ số liệu trong ket-qua/. Chạy lại sau khi có gold_report."""
import csv, json, re
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch

R = Path(__file__).resolve().parents[1]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 22})
INK, MUTED, BLUE, GREEN, RED, AMBER = "#1f2933", "#6b7785", "#2f6fdb", "#2e9e5b", "#d64545", "#e0a100"


def slide(title):
    fig = plt.figure(figsize=(16, 9))
    fig.text(0.05, 0.92, title, fontsize=40, weight="bold", color=INK)
    return fig


def table(ax, rows, header, col_w=None, fs=24):
    ax.axis("off")
    t = ax.table(cellText=rows, colLabels=header, loc="center", cellLoc="center", colWidths=col_w)
    t.auto_set_font_size(False); t.set_fontsize(fs); t.scale(1, 3.6)
    for (r, c), cell in t.get_celld().items():
        cell.set_edgecolor("#d0d5db")
        if r == 0:
            cell.set_facecolor("#eef2f7"); cell.set_text_props(weight="bold")
    return t


def cost():
    out = {}
    for L in ["L1", "L2", "L3", "L4"]:
        p = R / f"local_cost_{L}.json"
    import subprocess, sys
    for L in ["L1", "L2", "L3", "L4"]:
        r = subprocess.run([sys.executable, str(R.parent / "scripts/prelabel.py"), "cost",
                            str(R / f"snapshots/r0_{L}.csv"), str(R / f"snapshots/r2_{L}_K2.csv")],
                           capture_output=True, text=True, check=True)
        out[L] = json.loads(r.stdout)
    return out


with PdfPages(R / "present.pdf") as pdf:
    # 1 · pre-label
    c = cost()
    fig = slide("1 · Pre-label: giữ / sửa / xóa / thêm")
    ax = fig.add_axes([0.08, 0.14, 0.62, 0.68])
    L = list(c); bottom = [0] * 4
    for key, col, lab in [("kept", GREEN, "Giữ"), ("edited", AMBER, "Sửa"), ("deleted", RED, "Xóa"), ("added", BLUE, "Thêm")]:
        v = [c[l][key] for l in L]
        ax.bar(L, v, bottom=bottom, color=col, label=lab, width=0.6)
        bottom = [b + x for b, x in zip(bottom, v)]
    ax.set_ylabel("Số hộp"); ax.spines[["top", "right"]].set_visible(False)
    ax.legend(ncol=4, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.12))
    tot_p = sum(c[l]["prelabel"] for l in L); tot_d = sum(c[l]["deleted"] for l in L)
    fig.text(0.74, 0.62, f"{tot_d}/{tot_p}", fontsize=64, weight="bold", color=RED)
    fig.text(0.74, 0.55, "hộp pre-label bị xóa", fontsize=24, color=MUTED)
    fig.text(0.74, 0.40, f"{min(c[l]['tiet_kiem'] for l in L):.0%}–{max(c[l]['tiet_kiem'] for l in L):.0%}", fontsize=56, weight="bold", color=GREEN)
    fig.text(0.74, 0.33, "tiết kiệm so với vẽ lại", fontsize=24, color=MUTED)
    pdf.savefig(fig); plt.close(fig)

    # 2 · dây chuyền
    fig = slide("2 · Dây chuyền: kế hoạch và thực tế")
    ax = fig.add_axes([0.03, 0.05, 0.94, 0.8]); ax.axis("off"); ax.set_xlim(0, 16); ax.set_ylim(0, 8)
    steps = ["Pre-label\nPointPillars", "Lượt T", "K1", "K2", "Cổng QC\nvòng 2", "QC 5"]
    plan = ["HUYEN", "tác giả", "người kế", "người kế 2", "tác giả", "HIEU"]
    real = ["HUYEN", "autofix +\nAI camera", "AI", "AI", "AI camera", "AI"]
    for i, (s, p, r) in enumerate(zip(steps, plan, real)):
        x = 0.3 + i * 2.65
        ax.add_patch(FancyBboxPatch((x, 4.6), 2.2, 1.6, boxstyle="round,pad=0.05", fc="#eef2f7", ec=BLUE, lw=2))
        ax.text(x + 1.1, 5.4, s, ha="center", va="center", fontsize=22, weight="bold")
        ax.text(x + 1.1, 3.8, p, ha="center", va="center", fontsize=22, color=MUTED)
        ax.text(x + 1.1, 2.4, r, ha="center", va="center", fontsize=22, color=RED)
        if i < 5:
            ax.annotate("", xy=(x + 2.6, 5.4), xytext=(x + 2.25, 5.4), arrowprops=dict(arrowstyle="->", lw=2))
    ax.text(0.0, 3.8, "Kế hoạch", fontsize=16, color=MUTED, ha="left", va="center", rotation=90)
    ax.text(0.0, 2.4, "Thực tế", fontsize=16, color=RED, ha="left", va="center", rotation=90)
    ax.text(8, 0.8, "4 task trên máy HUYEN · DAI, DUNG, HIEU không thao tác", ha="center", fontsize=22, color=INK)
    pdf.savefig(fig); plt.close(fig)

    # 3 · điểm yếu
    fig = slide("3 · Điểm yếu → hành động → trước / sau")
    ax = fig.add_axes([0.04, 0.1, 0.92, 0.72])
    table(ax, [["HUYEN", "E6 sót sau T (L2)", "Cổng QC + camera", "25/76", "0/47"],
               ["AI", "E1 do lượt T", "Chỉ xoay khi rõ đèn", "1", "0"],
               ["DAI, DUNG, HIEU", "không có số", "—", "—", "—"]],
          ["Người", "Điểm yếu", "Hành động", "Vòng 1", "Vòng 2"], [0.2, 0.26, 0.32, 0.11, 0.11], fs=26)
    fig.text(0.05, 0.05, "Mức đạt mục tiêu nhóm: 1/4 thành viên = 25%", fontsize=24, color=MUTED)
    pdf.savefig(fig); plt.close(fig)

    # 4 · script
    d = json.loads((R / "script_eval_r1.json").read_text())
    fig = slide("4 · Script: luật nào bắt tốt nhất (vòng 1)")
    ax = fig.add_axes([0.24, 0.14, 0.42, 0.68])
    rules = sorted(d["theo_luat"].items(), key=lambda kv: kv[1]["khop"])
    ax.barh([k.replace("R_", "") for k, _ in rules], [v["khop"] for _, v in rules],
            color=[GREEN if k == "R_VEGETATION" else BLUE for k, _ in rules])
    for i, (_, v) in enumerate(rules):
        ax.text(v["khop"] + 0.3, i, f"{v['khop']}/{v['co']}", va="center", fontsize=20)
    ax.set_xlabel("Cờ khớp audit / số cờ"); ax.spines[["top", "right"]].set_visible(False)
    e6 = d["theo_ma_loi"]["E6"]
    fig.text(0.70, 0.62, "Recall E6", fontsize=26, color=MUTED)
    fig.text(0.70, 0.50, f"2/27 → {e6['khop']}/{e6['audit']}", fontsize=40, weight="bold", color=GREEN)
    fig.text(0.70, 0.40, "nhờ R_VEGETATION", fontsize=24, color=MUTED)
    fig.text(0.70, 0.25, f"Recall tổng {d['khop']}/{d['audit_so_duoc']}", fontsize=28)
    pdf.savefig(fig); plt.close(fig)

    # 5 · QC + gold
    fig = slide("5 · Quyết định lô: Rework")
    ax = fig.add_axes([0.04, 0.38, 0.55, 0.45])
    table(ax, [["Lỗi nặng trong mẫu", "0/60"], ["Lỗi chính", "2/60"], ["E5 nặng (quét 4 frame)", "4/4 frame"]],
          ["QC 5", "Số"], [0.65, 0.3], fs=30)
    gold = (R / "gold_report.md").read_text()
    m = re.search(r"\| Trung bình theo số hộp gold \|[^|]*\|[^|]*\|[^|]*\|[^|]*\|\s*([0-9.,]+)\s*\|", gold)
    fig.text(0.64, 0.70, "Gold F1", fontsize=28, color=MUTED)
    fig.text(0.64, 0.56, m.group(1) if m else "chờ coach", fontsize=52, weight="bold", color=BLUE)
    fig.text(0.04, 0.22, "Bài học: xóa hộp ma chưa đủ, phải quét vật thiếu", fontsize=28, weight="bold", color=INK)
    fig.text(0.04, 0.13, "PointPillars bỏ sót xe máy và xe buýt trong 30 m", fontsize=24, color=MUTED)
    pdf.savefig(fig); plt.close(fig)
print("present.pdf: 5 slide")
