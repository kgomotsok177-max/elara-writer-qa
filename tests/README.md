# How the local check was measured

Each set was written by an AI model that had not seen the check, and was opened only after the code was frozen. A set that had been opened was used to improve the check, so only its first score counts as unseen.

| Set | Written for | First score: changed facts listed | First score: faithful edits with something listed |
|---|---|---|---|
| `unseen-1.jsonl` | the first version | 48 of 50 | 25 of 50 |
| `unseen-2.jsonl` | the second version | 51 of 60 | 14 of 60 |
| `unseen-3.jsonl` | the third version | 58 of 60 | 15 of 60 |
| `unseen-4.jsonl` | the fourth version, commit 3530fc7 | 53 of 60 | 21 of 60 |

After the third score, the findings were split into two lists, "changed" and "worth a look". On the fourth set, "changed" alone listed 44 of the 60 changed facts and 12 of the 60 faithful edits at the first score.

Number formats that the fourth set showed to be misread were fixed afterwards. Today's code therefore does better on every set than its first score, and that improvement proves little. A new set would be needed to measure it.

Repeat a score with `python3 tests/score.py tests/unseen-4.jsonl --show`, which prints every mistake. The sets are made up, in English, and short. Your texts will differ. `practice.jsonl` was written together with the check and proves nothing about it.
