#!/usr/bin/env bash
# The figure check: bash tests/figures.sh
cd "$(dirname "$0")/.." || exit 1
d=$(mktemp -d); fail=0
awk -F'\t' 'NF != 3 || $2 == "" || $3 == "" { print "FAIL row " NR " needs three fields"; bad = 1 } END { exit bad }' tests/figures.tsv || fail=1
while IFS=$'\t' read -r want before after || [ -n "$want" ]; do
  printf '%s\n' "$before" > "$d/a"; printf '%s\n' "$after" > "$d/b"
  python3 scripts/changed_figures.py "$d/a" "$d/b" > "$d/out" 2>&1; code=$?
  [ "$code" = "$([ "$want" = replaced ] && echo 1 || echo 0)" ] && ! grep -q Traceback "$d/out" && echo "ok   $want: $after" || { echo "FAIL $want: $before -> $after"; cat "$d/out"; fail=1; }
done < tests/figures.tsv
python3 scripts/changed_figures.py "$d/none" "$d/b" 2>/dev/null; [ $? = 2 ] && echo "ok   a missing file gives 2" || { echo "FAIL missing file"; fail=1; }
printf 'Line one.\nPay R5.\n' > "$d/a"; printf 'Line one.\nPay R6.\n' > "$d/b"
python3 scripts/changed_figures.py "$d/a" "$d/b" | grep -q "^line 2 .*R5  ->  R6" && echo "ok   names the line" || { echo "FAIL names the line"; fail=1; }
see() { python3 - "$@" <<'PY'
import sys, time; sys.path.insert(0, "scripts")
from changed_figures import compare
import random
def says(before, after, want): got = [(f["line"], f["was"], f["now"]) for f in compare(before, after)]; assert got == want, got
row = "Fee R100 each.\n"
if sys.argv[1] == "twins": says(row * 3, "Fee R200 each.\n" + row * 2, [(1, "R100", "R200")]); says(row * 3, "Fee R200 each.\n" * 3, [(n, "R100", "R200") for n in (1, 2, 3)])
if sys.argv[1] == "line": says("Fund R6000 ok.\nFee R500 now.\n", "Fund R6000 ok.\nFee R600 now.\n", [(2, "R500", "R600")])
if sys.argv[1] == "verb": says("Soldiers march 3 miles.", "Soldiers march 4 miles.", [(1, "3 miles", "4 miles")])
if sys.argv[1] == "numbering": says("Steps:\n1. Pay R5\n2. Sign\n3.1 Scope\n", "Steps:\n1. Pay R5\n3. Sign\n3.2 Scope\n", [])
if sys.argv[1] == "table": says("| A | R10 |\n| B | R20 |\n", "| A | R10 |\n| B | R25 |\n", [(2, "R20", "R25")])
if sys.argv[1] == "speed":
    t = time.time(); long = "Fee R100 and term 12 months. " * 40000
    says(long, long + "Fee R7 more.", []); compare("1" * 100000 + " x", "1" * 100000 + " y"); compare("1," * 50000, "1." * 50000)
    random.seed(1); rows = lambda: "\n".join("Line %d costs R%d and takes %d days." % (n, random.randint(1, 999999), random.randint(1, 90)) for n in range(6000))
    assert len(compare(rows(), rows())) > 5000; assert time.time() - t < 30, time.time() - t
PY
}
for c in twins line verb numbering table speed; do timeout 120 bash -c "$(declare -f see); see $c" >"$d/out" 2>&1 && echo "ok   $c" || { echo "FAIL $c: $(tail -1 "$d/out")"; fail=1; }; done
python3 - <<'PY' && echo "ok   imports nothing that opens a connection" || fail=1
import ast, sys
names = {n for f in ("scripts/figures.py", "scripts/changed_figures.py") for x in ast.walk(ast.parse(open(f).read())) for n in ([a.name for a in x.names] if isinstance(x, ast.Import) else [x.module] if isinstance(x, ast.ImportFrom) else [])}
sys.exit(bool(names - {"os", "re", "sys", "bisect", "difflib", "figures"}))
PY
printf 'Pay R5.\n' > "$d/a"; python3 -I scripts/changed_figures.py "$d/a" "$d/a" >/dev/null 2>&1 && echo "ok   runs in isolated mode" || { echo "FAIL isolated mode"; fail=1; }
rm -rf "$d"; exit $fail
