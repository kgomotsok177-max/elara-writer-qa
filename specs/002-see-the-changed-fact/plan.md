# Implementation Plan: See the changed fact

**Branch**: `feat/see-the-changed-fact` | **Date**: 2 January 2027 | **Spec**: [spec.md](spec.md)

## Summary

One Python file with no dependencies does the local check in four ways: two files, a file against git, a hook record, and JSON output. It is new code and contains nothing from the hosted engine.

## Technical Context

Python 3.9 or later, standard library only. Bash for the prompt hook. Claude Code plugin hooks.

## Constitution Check

`.specify/memory/constitution.md` is the unfilled template and sets no gates.

## Research

- Graphify: `hooks/writing_request.sh` is called by `tests/guide_first.sh`. Its real caller, the hooks file, is not in the graph and was found by reading.
- Claude Code: `PostToolUse` runs after Edit and Write. `additionalContext` reaches the assistant and `systemMessage` reaches the user. A plugin can name its hooks file in `plugin.json`.
- Gemini CLI loads `hooks/hooks.json` from an extension and has no `UserPromptSubmit` event (reported by a reviewer from its source). The Claude Code hooks file therefore moves to `hooks/claude-code.json`.

## Structure

```text
scripts/changed_facts.py        the local check
hooks/claude-code.json          both Claude Code hooks
hooks/after_edit.sh             finds Python and runs the check
hooks/writing_request.sh        prompt hook
examples/                       the two texts shown in the README
tests/run.sh                    everything, one command
tests/hook_prompts.tsv          prompts and the expected answer
tests/unseen-*.jsonl            test sets written by someone who had not seen the check
```

## Results

- Unseen sets: see `tests/README.md`. SC-002, 90% caught and at most 10% false alarms, is not met: the fifth set's first score is 46 of 60 caught and 27 of 60 faithful edits listed. The check is not ready to release in this form.
- SC-004: two rounds of five reviewers, none would star it. The wow score rose from 2 or 3 to 4 or 5 of 10. Four of five named the licence in the second round. The round of twenty waits for the owner's decision on it.
- An independent reviewer on another model found nine faults in the first build, among them a lost minus sign, a slow run on very long files and a crash on absurd input. Seven were fixed, each important one with a test. Left open: a figure written with a wrong space, such as `R1 2500`, is shown cut short.
- Not tested: a hook firing in a signed-in Claude Code session. Claude Code loads the plugin and names both hooks, and the record it sends was simulated in the tests.
