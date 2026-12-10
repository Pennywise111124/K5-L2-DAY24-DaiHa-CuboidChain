#!/usr/bin/env bash
# Phần tự động của tác giả cho một phần việc (AI hỗ trợ, coach cho phép):
#   T2: tạo task CVAT, PointPillars (best_config chung), nạp pre-label, xuất r0_<L>.csv
#   Lượt 1 (phần tự động): autofix đáy z (E2) có kiểm chéo, áp vào task
# Dừng lại để tác giả xem tay rồi mới xuất r1_<L>_T.csv.
#
#   bash ket-qua/tools/author_pass.sh L1 ~/đường/dẫn/repo-Day14
set -euo pipefail
LAT="${1:?Thiếu phần việc, ví dụ L1}"
D14="$(cd "${2:?Thiếu đường dẫn repo Day 14}" && pwd)"
D24="$(cd "$(dirname "$0")/../.." && pwd)"
PY="${PY:-$D14/.venv/bin/python}"; [ -x "$PY" ] || PY=python3
HOST="${CVAT_HOST:-http://localhost:8080}"
DATA="${DATA_VF:-$D24/data}"
cd "$D24"

ls "$DATA"/sequence_01/lidar/*.bin >/dev/null 2>&1 || { echo "Thiếu Data-VF ở $DATA (đặt DATA_VF=...)"; exit 1; }
curl -fs "$HOST/api/server/about" >/dev/null || { echo "CVAT chưa bật ở $HOST"; exit 1; }
[ -n "${CVAT_USER:-}" ] || read -rp "Tài khoản CVAT: " CVAT_USER
[ -n "${CVAT_PASSWORD:-}" ] || { read -rsp "Mật khẩu CVAT: " CVAT_PASSWORD; echo; }
export CVAT_PASSWORD
mkdir -p local ket-qua/snapshots

FR="$(awk -v l="$LAT" -F, '$1==l{print $2}' ket-qua/schedule.csv)"
[ -n "$FR" ] || { echo "Không có $LAT trong ket-qua/schedule.csv"; exit 1; }
echo "== $LAT: $FR"

if [ -f "ket-qua/snapshots/r0_$LAT.csv" ]; then
  TASK="$(grep -oE '/tasks/[0-9]+' "local/task_$LAT.log" | tail -1 | cut -d/ -f3)"
  echo "== Đã có r0_$LAT.csv, task $TASK: bỏ qua T2"
else
  printf '%s\n' $FR > "$D14/frames_$LAT.txt"
  echo "== 1/5 Tạo task CVAT 3D"
  (cd "$D14" && "$PY" scripts/vf_cvat.py prelabel --student "DAY24-DAIHA-$LAT" --task A --data "$DATA" \
     --frames "frames_$LAT.txt" --host "$HOST" --user "$CVAT_USER") | tee "local/task_$LAT.log"
  TASK="$(grep -oE '/tasks/[0-9]+' "local/task_$LAT.log" | tail -1 | cut -d/ -f3)"
  [ -n "$TASK" ] || { echo "Không đọc được task ID"; exit 1; }
  echo "== 2/5 PointPillars"
  (cd "$D14" && "$PY" scripts/pp_prelabel.py --data "$DATA" --frames "frames_$LAT.txt" \
     --config "$D24/ket-qua/tools/best_config.json" --out "$D24/local/pp_$LAT.json")
  echo "== 3/5 Nạp pre-label, xuất r0"
  "$PY" scripts/prelabel.py to-csv "local/pp_$LAT.json" --out "local/pre_$LAT.csv"
  "$PY" scripts/prelabel.py push "local/pre_$LAT.csv" --host "$HOST" --user "$CVAT_USER" --task "$TASK"
  "$PY" scripts/export_snapshot.py --host "$HOST" --user "$CVAT_USER" --task "$TASK" --out "ket-qua/snapshots/r0_$LAT.csv"
fi

echo "== 4/5 Autofix đáy z"
"$PY" ket-qua/tools/autofix.py "ket-qua/snapshots/r0_$LAT.csv" --data-vf "$DATA" --out "local/fix_$LAT.csv"
"$PY" ket-qua/tools/apply_fix.py "local/fix_$LAT.csv" --host "$HOST" --user "$CVAT_USER" --task "$TASK"
echo "== 5/5 Cờ còn lại cần xem tay"
"$PY" ket-qua/checks.py "ket-qua/snapshots/r0_$LAT.csv" --data-vf "$DATA" --out "local/flags_r0_$LAT.csv" || true
grep xem_tay "local/fix_$LAT.csv" | cut -d, -f1,2,3,7 || true
cat <<MSG

XONG phần tự động. Task $TASK: $HOST/tasks/$TASK
Bây giờ mở task, xem tay: hộp xem_tay ở trên, cờ R_FLIP/R_AXIS trong local/flags_r0_$LAT.csv,
quét thiếu vật trong 30 m. Lưu rồi mới xuất:
  "$PY" scripts/export_snapshot.py --host $HOST --user $CVAT_USER --task $TASK --out ket-qua/snapshots/r1_${LAT}_T.csv
MSG
