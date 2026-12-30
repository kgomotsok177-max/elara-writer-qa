# Implementation Plan: Guide-first writing

**Branch**: `feat/guide-first-writing` | **Date**: 2026-12-31 | **Spec**: [spec.md](spec.md)

## Summary

Replace the hosted-rewrite default with a short guide the assistant applies itself. Keep the complete method in a reference file that is loaded only for consequential work.

## Technical Context

**Language/Version**: Markdown skills and one Bash hook

**Primary Dependencies**: Hosted Elara Shakespeare QA MCP server 10.1.22

**Testing**: `bash tests/guide_first.sh`

**Constraints**: The server and its tool descriptions are outside this repository

## Constitution Check

`.specify/memory/constitution.md` is still the unfilled template, so it sets no gates.

## Research

- Graphify's index covers the hook only through its README entry and returned no callers or linked tests for it. The hook's real caller is `hooks/hooks.json`, found by reading the file.
- The old quick path appeared in both skills, and the hook, README and `GEMINI.md` repeated it. All five must change together.
- A brief is not evidence, so `check_revision` is used only when a real original exists.

## Project Structure

```text
skills/evidence-led-writing/SKILL.md                   short guide, the default
skills/evidence-led-writing/references/full-method.md  complete method, on demand
skills/get-started/SKILL.md                            setup only
hooks/writing_request.sh                               guide-first context line
GEMINI.md, README.md                                   same default
tests/guide_first.sh                                   regression test
```
