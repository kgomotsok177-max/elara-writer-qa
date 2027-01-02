# Elara Shakespeare QA

Your assistant makes your writing read better. Sometimes it also changes what you said, and a smoother sentence makes that harder to see. This plugin tells you which facts an edit changed, before you send it.

![Left, your text. Right, the edit. May became will, 15 March became 15 May and R48 500 became R45 800.](assets/catch.svg)

## Try it now, with no account

```
git clone https://github.com/kgomotsok177-max/elara-writer-qa && cd elara-writer-qa
python3 scripts/changed_facts.py examples/grant-before.txt examples/grant-after.txt
```

```
examples/grant-after.txt: 3 changed facts

  line 1   certainty   may  ->  will
                       …ts first year, the training programme will reach 120 teachers once venues ar…
  line 2   date        15 March 2027  ->  15 May 2027
                       …nues are confirmed by the province by 15 May 2027. Our request is R45 800 for trave…
  line 2   amount      R48 500  ->  R45 800
                       …ovince by 15 May 2027. Our request is R45 800 for travel and R12,000 for printi…

Check that each one is meant.
```

The edit also turned `R12 000` into `R12,000`, `12%` into `12 percent` and `provided that` into `once`. Those mean the same, so they are not listed.

It needs Python 3.9 or later and nothing else. It runs on your computer and opens no network connection: [read the file](scripts/changed_facts.py).

```
python3 scripts/changed_facts.py draft-v1.docx draft-v2.docx    # Word with footnotes, Markdown, text
python3 scripts/changed_facts.py --git report.md                # what changed since the last commit
python3 scripts/changed_facts.py --git origin/main docs/*.md    # what changed since any branch or commit
```

The exit status is 1 when a fact changed and 0 when none did, so a build or a commit hook can stop on it. `--strict` also stops on a word that is worth a look, and `--json` gives the list to another program.

## Use it inside Claude Code

```
/plugin install elara-writer-qa --marketplace kgomotsok177-max/elara-writer-qa
```

From then on the same check runs by itself each time Claude edits a Markdown or text file. You see what changed, and Claude is asked to restore anything that you did not ask for. It stays silent for code files. Claude Code loads both hooks, and the tests replay its edit record. We have not yet watched them in a signed-in session.

Before version 2.1.275 of Claude Code, use two commands: `/plugin marketplace add kgomotsok177-max/elara-writer-qa`, then `/plugin install elara-writer-qa@elara-writing`.

## How often is it right?

We asked a model that had never seen the check to write 120 edits, and scored them once:

| | Listed as changed | Worth a look | Nothing listed |
|---|---|---|---|
| 60 edits that changed one fact | 44 | 9 | 7 missed |
| 60 faithful edits that changed nothing | 12 | 9 | 39 |

We then fixed the number formats it had misread, such as `10k` for 10,000. On the same edits it now lists 42 and 11 of the changed facts, misses 7, and lists 5 and 10 of the faithful ones. Treat the table as the fair measure, because those fixes were made after seeing the answers.

Expect it to find most slips and to raise some false alarms. The misses include two figures that swapped places inside a rewritten sentence, and changes that only a reader would notice. Inside Claude Code you are shown the "changed" list, and Claude reads the "worth a look" passages.

See every mistake with `python3 tests/score.py tests/unseen-4.jsonl --show`. The [test notes](tests/README.md) give the scores of all four sets.

## What it cannot see, and what the hosted service adds

The local check compares words, figures, settings in code blocks and links. It notices two figures that changed places when their labels are near. It does not read meaning, so a swapped name, "delivery" turned into "order", or a claim credited to the wrong person gets past it.

The plugin also connects Claude Code and Gemini CLI to the hosted service at [write.elara-cortex.com](https://write.elara-cortex.com/), where an independent reader compares both versions for meaning. In its closing test on 80 unseen edits it missed none of the 40 real changes and questioned 9 of the 40 faithful ones ([release 10.3.0](https://write.elara-cortex.com/releases)). Your assistant also gets a writing guide that works out the sums and dates in your text before it writes, and a full rewrite when you ask for one.

To sign in, type `/mcp` in Claude Code and choose elara-writer-qa. You can skip this step and keep the local check.

The [free revision checker](https://write.elara-cortex.com/revision-checker) on the website compares two passages of up to 4,000 characters without an account.

| Plan | Price a month | Writing checks | AI reviews |
|---|---|---|---|
| Local check | Free, no account | No limit | |
| Free | $0 | 500 | Up to 20 |
| Essential and Professional | $7 and $18 | [See the plans](https://write.elara-cortex.com/#pricing) | |

## Where your text goes

| What you use | What leaves your computer |
|---|---|
| `changed_facts.py` and the check after each edit | Nothing |
| The prompt hook | Nothing. When you ask for an edit of prose, it tells Claude to follow the writing guide, and to send your text to the Elara service only if you ask or agree |
| `check_revision`, `audit_text` and the writing guide with your text | The text you submit goes to the Elara service. While your account has AI credits, it also passes through Floot AI to a model provider |
| A hosted rewrite | The same. The result can be collected for up to 60 minutes and is deleted some time after that |

Elara does not use submitted writing to train AI models. Model providers and hosts keep their own logs under their own policies. Work is saved only when you choose to save it, and stays until you delete it. The details are in the [privacy policy](https://write.elara-cortex.com/privacy) and the [terms](https://write.elara-cortex.com/terms).

To switch both hooks off, set `ELARA_WRITER_HOOK=off` before you start Claude Code. Set it to `check` to keep only the local check.

## When something else suits you better

- For house style, such as banned words or heading case, use [Vale](https://vale.sh/). The two work well side by side.
- For spelling and grammar, use LanguageTool or Grammarly.
- To see every changed word, use `git diff`. This check is for the moment when the whole paragraph was rewritten and the diff is solid red and green.

## Gemini CLI

```
gemini extensions install https://github.com/kgomotsok177-max/elara-writer-qa
```

Sign in with `/mcp auth elara-writer-qa`. The checks that run by themselves are for Claude Code; in Gemini CLI, run the Python file yourself.

## In this repository

| Path | Purpose |
|---|---|
| `scripts/changed_facts.py` | The local check |
| `hooks/` | The two Claude Code hooks |
| `skills/` | The writing guide and the setup guide |
| `examples/`, `tests/` | The texts above and every test: `bash tests/run.sh` |
| `.claude-plugin/`, `.mcp.json`, `gemini-extension.json`, `GEMINI.md`, `server.json` | Connection settings for each host |
| `specs/`, `.specify/`, `.claude/`, `.agents/`, `AGENTS.md` | How the maintainers plan changes. The plugin does not use them |

The writing guide uses South African English unless you or your text show another variety.

Questions and wrong results: open an issue, or write to hello@elara-cortex.com. A pair of sentences that the check got wrong is the most useful thing you can send.

Copyright ELARA·CORTEX. The terms of use are in [LICENSE.txt](LICENSE.txt).
