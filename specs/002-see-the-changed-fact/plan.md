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
tests/heldout.jsonl             test set written by someone who has not seen the check
```
