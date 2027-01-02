#!/usr/bin/env bash
# Every test in this repository: bash tests/run.sh
cd "$(dirname "$0")/.." || exit 1
fail=0
ok() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }
C="python3 scripts/changed_facts.py"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT

echo "# The shipped instructions"
bash tests/guide_first.sh || fail=1

echo "# The example in the README"
out=$($C examples/grant-before.txt examples/grant-after.txt); code=$?
ok "names the changed amount" 'grep -q "R48 500  ->  R45 800" <<< "$out"'
ok "names the changed date" 'grep -q "15 March 2027  ->  15 May 2027" <<< "$out"'
ok "names may turned into will" 'grep -q "may  ->  will" <<< "$out"'
ok "says nothing about R12,000, 12 percent or anything else" 'grep -q "3 changed facts" <<< "$out"'
ok "exit status is 1" '[ $code -eq 1 ]'
ok "the README shows exactly this output" 'python3 -c "
import sys
sys.exit(0 if sys.argv[1].strip() in open(\"README.md\", encoding=\"utf-8\").read() else 1)" "$out"'
$C examples/grant-before.txt examples/grant-before.txt > /dev/null; ok "the same text gives exit status 0" '[ $? -eq 0 ]'
$C nowhere.txt nothing.txt 2> /dev/null; ok "a missing file gives exit status 2" '[ $? -eq 2 ]'

echo "# Git and Word"
( cd "$T" && git init -q . && git config user.email t@example.com && git config user.name t && printf 'The fee is R1 250 a month.\n' > fee.md && git add . && git commit -qm one && printf 'The fee is R1 520 a month.\n' > fee.md )
ok "compares a file with the last commit" '$C --git "$T/fee.md" | grep -q "R1 250  ->  R1 520"'
python3 - "$T" <<'PY'
import sys, zipfile
for name, text in (("a", "Payment is due within 30 days."), ("b", "Payment is due within 13 days.")):
    with zipfile.ZipFile("%s/%s.docx" % (sys.argv[1], name), "w") as z: z.writestr("word/document.xml", "<w:document><w:body><w:p><w:r><w:t>%s</w:t></w:r></w:p></w:body></w:document>" % text)
PY
ok "reads Word files" '$C "$T/a.docx" "$T/b.docx" | grep -q "30 days  ->  13 days"'

echo "# After Claude edits a file"
hooked() { python3 - "$@" <<'PY' | bash hooks/after_edit.sh
import json, sys
path, old, new, original = sys.argv[1:5]
d = {"hook_event_name": "PostToolUse", "tool_name": "Edit", "tool_input": {"file_path": path, "old_string": old, "new_string": new}, "tool_response": {"originalFile": original} if original else {}}
try: print(json.dumps(d), flush=True)
except BrokenPipeError: sys.stderr.close()
PY
}
ok "tells the writer and Claude" 'hooked "$T/fee.md" "R1 250" "R1 520" "The fee is R1 250 a month." | python3 -c "import json,sys; d=json.load(sys.stdin); assert \"R1 250  ->  R1 520\" in d[\"systemMessage\"]; assert \"Restore\" in d[\"hookSpecificOutput\"][\"additionalContext\"]"'
ok "works without the original file in the record" 'hooked "$T/fee.md" "R1 250" "R1 520" "" | grep -q "R1 250  ->  R1 520"'
printf 'The monthly fee is R1,250.\n' > "$T/same.md"
ok "stays silent when no fact changed" '[ -z "$(hooked "$T/same.md" x y "The fee is R1 250 per month.")" ]'
printf 'x = 2\n' > "$T/code.py"
ok "stays silent for code" '[ -z "$(hooked "$T/code.py" "x = 1" "x = 2" "x = 1")" ]'
ok "stays silent when switched off" '[ -z "$(ELARA_WRITER_HOOK=off hooked "$T/fee.md" "R1 250" "R1 520" "")" ]'
ok "never fails on a broken record" 'echo nonsense | bash hooks/after_edit.sh; [ $? -eq 0 ]'

ok "reads a prompt with line breaks" '[ -n "$(printf "%s" "{\"prompt\":\"Could you polish\\nthis?\"}" | bash hooks/writing_request.sh)" ]'

echo "# Faults that an independent reviewer found"
facts() { python3 - "$1" "$2" <<'PY'
import sys; sys.path.insert(0, "scripts")
from changed_facts import compare, say
print("; ".join(say(f) for f in compare(sys.argv[1], sys.argv[2])))
PY
}
ok "a lost minus sign" 'facts "Balance is -R500." "Balance is R500." | grep -q -- "-R500  ->  R500"'
ok "a lost minus sign before a plain figure" 'facts "The result was -12 000." "The result was 12 000." | grep -q -- "-12 000  ->  12 000"'
ok "a dash in a reference is no minus sign" '[ -z "$(facts "Invoice INV-204, pages 10-20." "Pages 10-20 of invoice INV-204.")" ]'
python3 - "$T" <<'PY'
import sys
open(sys.argv[1] + "/odd.md", "w").write("hundred " * 155 + "thousand, or " + "hundred " * 150 + "billion o'clock")
line = "Row %d: the fee for site %d is R%d and it must be paid by 5 May 2027.\n"
rows = [line % (i, i, 1000 + i) for i in range(6000)]
open(sys.argv[1] + "/long-a.md", "w").write("".join(rows)); rows[3000] = rows[3000].replace("R4000", "R4009")
open(sys.argv[1] + "/long-b.md", "w").write("".join(rows))
PY
$C "$T/odd.md" "$T/fee.md" > /dev/null 2> "$T/err"; ok "absurd numbers do not crash it" '! grep -q Traceback "$T/err"'
begin=$(date +%s); out=$($C "$T/long-a.md" "$T/long-b.md"); took=$(( $(date +%s) - begin ))
ok "6 000 lines within 30 seconds (took $took)" '[ $took -lt 30 ] && grep -q "R4000  ->  R4009" <<< "$out"'

echo "# Gaps that the second round of reviewers found"
python3 - <<'PY' || fail=1
import sys; sys.path.insert(0, "scripts")
from changed_facts import compare, firm
bad = 0
for row in open("tests/gaps.tsv", encoding="utf-8"):
    want, a, b = row.rstrip("\n").replace("\\n", "\n").split("\t"); found = compare(a, b)
    good = any(map(firm, found)) if want == "changed" else not found; bad += not good
    print("%s %s: %s" % ("ok  " if good else "FAIL", want, b.replace("\n", " / ")), "" if good else found)
sys.exit(bad > 0)
PY
printf 'New.\n' > "$T/new.md"
ok "a new file does not stop the others" '$C --git "$T/fee.md" "$T/new.md" 2> /dev/null | grep -q "R1 250  ->  R1 520"'
ok "no traceback when the reader stops early" '! ($C examples/grant-before.txt examples/grant-after.txt 2>&1 | head -1 | grep -q Traceback)'

echo "# The prompt hook"
while IFS=$'\t' read -r want prompt; do
  got=$(python3 -c 'import json,sys; print(json.dumps({"prompt": sys.argv[1]}))' "$prompt" | bash hooks/writing_request.sh)
  ok "$want: $prompt" '[ "$([ -n "$got" ] && echo fires || echo silent)" = "$want" ]'
done < tests/hook_prompts.tsv

echo "# What may not happen"
ok "no script opens a network connection" '! grep -nE "urllib|http\.client|requests|socket|curl|wget|nc " scripts/*.py hooks/*.sh | grep -v "https?://"'
ok "every manifest has one version" '[ "$(grep -hoE "\"version\": \"[0-9.]+\"" .claude-plugin/*.json gemini-extension.json server.json | sort -u | wc -l)" -eq 1 ]'

echo "# Practice edits, used while the check was written"
python3 tests/score.py tests/practice.jsonl
echo "# The fourth unseen set, as the README states it for today's code"
score=$(python3 tests/score.py tests/unseen-4.jsonl); echo "$score"
ok "42 listed as changed, 53 listed, 7 missed" 'grep -q "60, of which listed as changed 42, listed at all 53, missed 7" <<< "$score"'
ok "5 and 15 of the faithful edits" 'grep -q "60, of which listed as changed 5, listed at all 15" <<< "$score"'
[ $fail -eq 0 ] && echo "All tests passed." || echo "Some tests failed."
exit $fail
