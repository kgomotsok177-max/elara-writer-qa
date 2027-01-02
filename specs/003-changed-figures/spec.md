# Feature specification: name every figure that an edit replaced

**Created**: 2 January 2027. **Status**: Draft. Approved by Kgomotso the same day ("yes to all") after the wider fact check missed its target (#6).

## Why

An assistant that polishes a text can change R1 250 to R1 520 and the sentence still reads well. A wider check that also judged wording flagged 27 of 60 honest edits, so nobody would have kept it on. This one does less and can be believed.

## User story (P1)

An author compares two versions of a text and sees each figure, amount, percentage, date or time that was replaced, with its line. An honest rewrite gives no finding.

## Requirements

- **FR-001**: A finding needs a figure that has gone and another of the same kind in its place.
- **FR-002**: A value written another way is the same value: 48 500 and 48.500,00, 3 pm and 15:00, 24 months and two years.
- **FR-003**: The tool says that it did not check wording.
- **FR-004**: The line given is the line in the new text.
- **FR-005**: Standard library only, no account, no network.
- **FR-006**: A file of 1 MB is compared within 30 seconds.

## Success criteria

On edits that the author of the code has not seen: at least 90% of replaced figures named, and at most 10% of other edits flagged. Each set is scored once. Later scores on it are not evidence.

## Tasks, each its own pull request

- [x] T1 Read a figure as a value (`scripts/figures.py`, `tests/reading.sh`)
- [ ] T2 Compare two texts (`scripts/changed_figures.py`, `tests/figures.sh`)

## Limits

Not reported: a changed word, name or condition; a period such as "a week" that became "a month"; a fraction in words; most clock times in words, such as "a quarter past seven"; "a dozen" that became "two dozen"; a date that starts with a small "may" or "march", unless "on" or "by" stands before it; two figures that changed places; a figure broken over two lines.

A value that also stands on the other side of another changed passage counts as moved. So a table in which every row goes up by one row's step can stay silent, or show a pair from two rows.

Reported although it is not an amount: a version number, and part of a telephone number. Flagged by mistake: an equal value in units it does not convert, such as hectares and square metres, 3 hours and 20 minutes and 200 minutes, or 0.5 percentage points and 50 basis points. So is a figure that stood twice, now stands once, and has a new figure such as a total beside it.

Graphify held no Python for this repository, so there were no callers to check. The spec was written by hand, not with the Spec Kit commands.
