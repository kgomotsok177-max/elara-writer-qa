#!/usr/bin/env bash
# Checks that every shipped instruction shares the guide-first default.
cd "$(dirname "$0")/.." || exit 1
fail=0
ok() { if eval "$2"; then echo "ok   $1"; else echo "FAIL $1"; fail=1; fi; }
hook() { printf '%s' "$1" | bash hooks/writing_request.sh; }
G=skills/evidence-led-writing/SKILL.md
M=skills/evidence-led-writing/references/full-method.md
ok "guide is at most 8000 bytes (was 40072)" '[ "$(wc -c < $G)" -le 8000 ]'
ok "guide links the full method, which exists" 'grep -q "references/full-method.md" $G && [ -s $M ]'
ok "full method keeps the approval rules" 'grep -q "finalize_writing" $M && grep -q "delivery.status is APPROVED" $M'
ok "every shipped instruction file exists" '[ -s $G ] && [ -s skills/get-started/SKILL.md ] && [ -s hooks/writing_request.sh ] && [ -s README.md ] && [ -s GEMINI.md ]'
# grep exits 1 for no match and 2 for an error, so only 1 counts as gone.
ok "old hosted default is gone" 'grep -rqE "instead of rewriting the text yourself|call refine_writing once|use it for every writing request" skills hooks README.md GEMINI.md; [ $? -eq 1 ]'
out=$(hook '{"prompt":"polish this paragraph for me"}')
ok "hook fires on an edit request" '[ -n "$out" ]'
ok "hook tells the assistant to write it itself" 'grep -q "yourself" <<< "$out" && grep -q "Do not call refine_writing unless" <<< "$out"'
ok "hook ignores code" '[ -z "$(hook "{\"prompt\":\"rewrite this python function\"}")" ]'
ok "hook ignores unrelated prompts" '[ -z "$(hook "{\"prompt\":\"what is the weather\"}")" ]'
ok "hook can be switched off" '[ -z "$(printf "%s" "{\"prompt\":\"polish this\"}" | ELARA_WRITER_HOOK=off bash hooks/writing_request.sh)" ]'
exit $fail
