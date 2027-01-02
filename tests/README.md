# How the local check was measured

Each set was written by an AI model that had not seen the check, and was opened only after the code was frozen. A set that had been opened was used to improve the check, so only its first score counts as unseen.

| Set | Written for | First score: changed facts listed | First score: faithful edits with something listed |
|---|---|---|---|
| `unseen-1.jsonl` | the first version | 48 of 50 | 25 of 50 |
| `unseen-2.jsonl` | the second version | 51 of 60 | 14 of 60 |
| `unseen-3.jsonl` | the version you have | 58 of 60 | 15 of 60 |

After the third score, the findings were split into two lists, "changed" and "worth a look". What is detected did not change. On the third set, "changed" alone lists 45 of the 60 changed facts and 2 of the 60 faithful edits.

The first scores of sets 1 and 2 belong to the code of that day. Today's code does better on them, because they were used to improve it.

Repeat the third score with `python3 tests/score.py tests/unseen-3.jsonl --show`, which prints every mistake. The sets are made up, in English, and short. Your texts will differ. `practice.jsonl` was written together with the check and proves nothing about it.
