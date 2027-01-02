# Feature specification: the prompt hook knows prose from code

**Created**: 2 January 2027. **Status**: Draft. **Size**: one task, inside the limit of 150 product lines and 6 product files.

## Why

The hook fired on requests about code and missed ordinary requests about writing. It also told the assistant to compare an edit through the hosted service without asking the author first.

## User story (P1)

An author asks for an edit of prose and gets the writing guide. A developer asks for a change to code and sees nothing. No text goes to the Elara service unless the author asks or agrees.

**Independent test**: `bash tests/prompt_hook.sh`.

## Requirements

- **FR-001**: The hook prints one line for a request to edit prose, and nothing for a request about code, on every prompt in `tests/hook_prompts.tsv`. Other prompts can be guessed wrongly; see Limits.
- **FR-002**: The hook always exits 0, so it can never block a prompt.
- **FR-003**: The hook reads prompts that contain line breaks and escaped quotes.
- **FR-004**: The hook, both skills and `GEMINI.md` all say that text goes to the service only when the author asks or agrees.
- **FR-005**: `ELARA_WRITER_HOOK=off` silences the hook.

## Plan

Change `hooks/writing_request.sh` only, with word lists for the edit asked for, a kind of writing, code, and the names of software. Bring the texts of FR-004 into line. No new dependency.

## Tasks

- [x] T001 Write `tests/hook_prompts.tsv` and `tests/prompt_hook.sh`, and see them fail on the old hook.
- [x] T002 Rewrite the word lists and the context line.
- [x] T003 Bring both skills, `README.md` and `GEMINI.md` into line with FR-004.
- [x] T004 An independent reviewer on another model tries to break it. Round 1: 38 of its 40 prompts right, and it refused to pass. Round 2, after fixes: 40 of 40 new prompts right, 3 of 10 harder probes wrong, no merge blocker.
- [x] T005 Test the command in `hooks/hooks.json` and an event with the documented fields.

## Limits

The hook matches words, so it will sometimes be wrong about what a prompt is about. A wrong guess costs one line of context.

Known wrong guesses: "Rewrite the function names paragraph in my essay" and "Proofread the summary of the build script" stay silent.
