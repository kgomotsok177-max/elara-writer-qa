#!/usr/bin/env bash
# Elara Shakespeare QA: point the assistant at the writing guide when the prompt asks to improve prose.
# Reads the UserPromptSubmit event on stdin; prints one line of context or nothing. Never blocks.
[ "${ELARA_WRITER_HOOK:-on}" = "off" ] && exit 0
input=$(cat | tr '\n\r' '  ')
prompt=$(printf '%s' "$input" | sed -nE 's/.*"prompt"[[:space:]]*:[[:space:]]*"(([^"\\]|\\.)*)".*/\1/p')
prompt=$(printf '%s' "$prompt" | sed -E 's/\\[nrt]/ /g')   # a line break arrives as the two characters \\n
[ -z "$prompt" ] && exit 0
asks() { printf '%s' "$prompt" | grep -qiE "$1"; }
# What is asked: an edit of writing.
verbs='\b(proof-?read|reword|rephrase|copy-?edit|revise|improve|polish|tighten|rewrite|re-write|edit|shorten|summari[sz]e|clarify|humani[sz]e|clean up|punch (it )?up|cut .{1,60} (down )?to|better way to (say|put|word)|(make|get) .{1,60}\b(clear(er|ly)?|warmer|shorter|sharper|stronger|friendlier|politer|read|sound)|fix (the |my |any )?(grammar|tone|wording|spelling|typos?|punctuation|flow))\b'
# What it is about: a kind of writing always counts, whatever its subject. Other words decide only when none is named.
writing='\b(e-?mail|letter|essay|paragraph|sentence|section|chapter|abstract|proposal|report|article|blog|memo|minutes|speech|toast|eulogy|bio|cv|resume|résumé|statement|narrative|aims|summary|introduction|intro|conclusion|wording|tone|grammar|typos?|prose|essay|thesis|dissertation|manuscript|story|press release|newsletter|announcement|notice|complaint|appeal|application|invitation|brief|rfc|design doc(ument)?|white ?paper|documentation|docs|readme|case for support|policy|lease|contract|my (query|note|message|text|writing|draft|post|copy)|this (note|message|text|draft|post|copy))\b'
code='\b(code|functions?|methods?|class(es)?|scripts?|regexp?|sql|query|queries|typescript|javascript|python|java|rust|golang|bash|shell|commands?|components?|endpoints?|api|tests?|bugs?|builds?|modules?|configs?|configuration|pipeline|branch(es)?|commits?|compile|stack trace|json|yaml|css|html|server|database|schema|deploy(ment)?|performance|urls?|video|image|photo|audio|spreadsheet|csv|xlsx|sleep|diet)\b|\.(py|ts|tsx|js|jsx|go|rs|java|sql|sh|css|html|csv|xlsx|json|ya?ml|toml)\b|```'
source='\.(py|ts|tsx|js|jsx|go|rs|java|sql|sh|css|html|json|ya?ml|toml)\b|```|\b(docstring|code comment)s?\b'
here='\b(this|it|that|these|the following)\b'
asks "$verbs" || exit 0
asks "$source" && exit 0
asks "$writing" || { asks "$code" && exit 0; asks "$here" || exit 0; }
echo "Elara Shakespeare QA plugin: this looks like a request to improve prose. Unless it is about code or the user has asked you not to use Elara Shakespeare QA, load the evidence-led-writing skill and write the edit yourself. If the text carries names, dates, amounts, conditions or degrees of certainty, call mcp__elara-writer-qa__check_revision once with the original as source and your edit as candidate. That call sends both texts to the Elara service, so leave it out if the user wants the text kept on this computer. Do not call refine_writing unless the user asks for a hosted rewrite."
exit 0
