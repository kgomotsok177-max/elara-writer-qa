#!/usr/bin/env bash
# The prompt hook fires for prose and stays silent for code: bash tests/prompt_hook.sh
cd "$(dirname "$0")/.." || exit 1
fail=0
while IFS=$'\t' read -r want prompt || [ -n "$want" ]; do
  got=$(python3 -c 'import json,sys; print(json.dumps({"prompt": sys.argv[1]}))' "$prompt" | bash hooks/writing_request.sh)
  [ "$([ -n "$got" ] && echo fires || echo silent)" = "$want" ] && echo "ok   $want: $prompt" || { echo "FAIL $want: $prompt"; fail=1; }
done < tests/hook_prompts.tsv
[ -n "$(printf '%s' '{"prompt":"Could you polish\nthis?"}' | bash hooks/writing_request.sh)" ] && echo "ok   reads a prompt with line breaks" || { echo "FAIL line breaks"; fail=1; }
printf '%s' '{"prompt":"polish this"}' | bash hooks/writing_request.sh | grep -q "Do not send the text to the Elara service unless" && echo "ok   asks before sending" || { echo "FAIL asks before sending"; fail=1; }
fires() { [ -n "$(printf '%s' "$1" | bash hooks/writing_request.sh)" ]; }
for e in '{"prompt":"Polish my r\u00e9sum\u00e9"}' '{"prompt":"Polish my résumé"}' '{"prompt":"polish this email","meta":{"prompt":"rewrite the python function"}}'; do
  fires "$e" && echo "ok   $e" || { echo "FAIL $e"; fail=1; }
done
LC_ALL=C bash hooks/writing_request.sh <<< '{"prompt":"Polish my résumé"}' | grep -q . && echo "ok   résumé in the C locale" || { echo "FAIL résumé in the C locale"; fail=1; }
for f in GEMINI.md skills/get-started/SKILL.md skills/evidence-led-writing/SKILL.md hooks/writing_request.sh; do
  grep -qE "(unless|if|when|only if) the (user|author) (asks for it or )?has (asked for (it|the Elara service) or )?agreed" "$f" && echo "ok   $f asks before sending" || { echo "FAIL $f asks before sending"; fail=1; }
done
# The command in hooks.json, run as Claude Code runs it, with the fields of a real event.
event='{"session_id":"a1","transcript_path":"/tmp/prompt/t.jsonl","cwd":"/tmp/the \"prompt\": x","permission_mode":"default","hook_event_name":"UserPromptSubmit","prompt":"Polish my letter"}'
cmd=$(python3 -c 'import json; print(json.load(open("hooks/hooks.json"))["hooks"]["UserPromptSubmit"][0]["hooks"][0]["command"])')
out=$(printf '%s' "$event" | CLAUDE_PLUGIN_ROOT="$PWD" bash -c "$cmd"); code=$?
[ $code = 0 ] && grep -q "Elara Shakespeare QA plugin: this looks like a request to improve prose" <<< "$out" && echo "ok   hooks.json runs the hook" || { echo "FAIL hooks.json runs the hook"; fail=1; }
exit $fail
