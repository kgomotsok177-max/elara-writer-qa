#!/usr/bin/env bash
# Elara Shakespeare QA: point the assistant at the writing guide when the prompt asks to improve prose.
# Reads the UserPromptSubmit event on stdin; prints one line of context or nothing. Never blocks.
[ "${ELARA_WRITER_HOOK:-on}" = "off" ] && exit 0
input=$(cat | tr '\n\r' '  ')
prompt=$(printf '%s' "$input" | sed -nE 's/.*"prompt"[[:space:]]*:[[:space:]]*"(([^"\\]|\\.)*)".*/\1/p')
[ -z "$prompt" ] && exit 0
verbs='\b(proof-?read|reword|rephrase|copy-?edit|improve|polish|tighten|rewrite|re-write|edit|shorten|summari[sz]e|clarify|clean up|punch (it )?up|better way to (say|put|word)|make (this|it|my|the|our)\b.{0,40}\b(clearer|warmer|shorter|sharper|stronger|friendlier|politer|better|more|less|sound)|fix (the |my )?(grammar|tone|wording|spelling|punctuation|flow))\b'
code='\b(code|function|method|class|script|regex|regexp|sql|query|typescript|javascript|python|java|rust|golang|bash|shell|command|component|endpoint|api|test|bug|compile|stack trace|json|yaml|css|html)\b|\.(py|ts|tsx|js|jsx|go|rs|java|sql|sh|css|html)\b|```'
printf '%s' "$prompt" | grep -qiE "$code" && exit 0
printf '%s' "$prompt" | grep -qiE "$verbs" || exit 0
echo "Elara Shakespeare QA plugin: this looks like a request to improve prose. Unless it is about code or the user has asked you not to use Elara Shakespeare QA, load the evidence-led-writing skill and write the edit yourself. If the text carries names, dates, amounts, conditions or degrees of certainty, call mcp__elara-writer-qa__check_revision once with the original as source and your edit as candidate. Do not call refine_writing unless the user asks for a hosted rewrite."
exit 0
