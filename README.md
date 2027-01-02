# Elara Shakespeare QA

A writing assistant to rewrite essays, get feedback on a report, proposal or manuscript, and compare a draft with its original. Elara Shakespeare QA checks your text against the evidence you supply. For example, it flags a revision that turns a possible delivery into a promise, or that changes a date or quantity.

This repository lets Claude Code and Gemini CLI find and connect to the hosted Elara Shakespeare QA service. It contains connection settings, instructions, an icon and, for Claude Code, one small prompt hook (below). No credential is stored here, because the service runs at https://write.elara-cortex.com/ and you sign in there.

## Install in Claude Code

```
/plugin install elara-writer-qa --marketplace kgomotsok177-max/elara-writer-qa
```

On older versions of Claude Code, run these two commands instead:

```
/plugin marketplace add kgomotsok177-max/elara-writer-qa
```

```
/plugin install elara-writer-qa@elara-writing
```

Then type `/mcp`, choose elara-writer-qa and select the sign-in option. Your browser opens the Elara Shakespeare QA sign-in page; when you finish, Claude Code connects.

## The Claude Code prompt hook

The assistant does the writing, and Elara Shakespeare QA guides it and checks facts. The plugin includes `hooks/writing_request.sh`, a Bash script that runs when you send a prompt. It reads only the prompt text. When the prompt asks for an edit of prose, such as a letter, a report or a design document, it asks Claude to follow the bundled writing guide, and to send your text to the Elara service only if you ask or agree. It is built to stay silent for requests about code, and a wrong guess adds one line of context. Otherwise it does nothing. It never blocks a prompt, sends nothing anywhere and stores nothing. Each comparison uses one writing check from your allowance. A hosted rewrite runs only when you ask for one.

To switch the hook off, set the environment variable `ELARA_WRITER_HOOK=off` before starting Claude Code, or disable the plugin.

## Check that an edit kept your figures

```
python3 scripts/changed_figures.py before.txt after.txt
```

It names the figures, amounts, percentages, dates and times that an edit replaced with others, and the line each is on:

```
line 2    amount     R1 250  ->  R1 520
```

It needs Python 3.9 or later, no account and no connection. The same value written another way is not a change: 24 months and two years, 3 pm and 15:00.

It does not judge wording. A "may" that became "will" passes in silence, so read the edit as well, or ask for `check_revision`.

**How often is it right?** An AI model that had not seen the tool wrote 120 edits, and we scored them once, on 2 January 2027. It named 54 of the 60 replaced figures and wrongly flagged 5 of the 60 other edits. An earlier version, on an earlier set, named 53 of 60 and flagged 1. Those are the first scores. We fixed some of the misses afterwards, so a run today gives a better number, which proves nothing. See the mistakes with `python3 tests/figures_score.py tests/figures-unseen-2.jsonl --show`. The [limits](specs/003-changed-figures/spec.md#limits) are written down.

## Where your text goes

| What you use | What leaves your computer |
|---|---|
| `changed_figures.py` | Nothing |
| The prompt hook | Nothing. When you ask for an edit of prose, it tells Claude to follow the writing guide, and to send your text to the Elara service only if you ask or agree |
| `check_revision`, `audit_text`, or `get_writing_rules` with your text | The text you submit goes to the Elara service. While your account has AI credits, it also passes through Floot AI to a model provider |
| A hosted rewrite | The same. The result can be collected for up to 60 minutes and is deleted some time after that |

Elara does not use submitted writing to train AI models. Model providers and hosts keep their own logs under their own policies. Work is saved only when you choose to save it, and stays until you delete it. The details are in the [privacy policy](https://write.elara-cortex.com/privacy) and the [terms](https://write.elara-cortex.com/terms).

## Install in Gemini CLI

```
gemini extensions install https://github.com/kgomotsok177-max/elara-writer-qa
```

Gemini CLI reads `gemini-extension.json` for the connection and `GEMINI.md` for usage guidance. To sign in, run this inside Gemini CLI:

```
/mcp auth elara-writer-qa
```

## What is in this repository

| Path | Purpose |
|---|---|
| `gemini-extension.json`, `GEMINI.md` | Gemini CLI extension |
| `.claude-plugin/`, `.mcp.json` | Claude Code plugin and marketplace entry |
| `skills/` | Writing instructions the assistant loads before drafting |
| `hooks/` | Claude Code prompt hook that points prose-editing requests at the writing guide |
| `tests/` | Regression test for the shipped instructions and hook |
| `assets/icon.png` | Icon |

## Plans and support

A short comparison needs no account. Plans are listed at https://write.elara-cortex.com/. Contact: hello@elara-cortex.com

The files in this repository are under the [MIT licence](LICENSE.txt), with two exceptions: the ELARA·CORTEX and Elara Shakespeare QA names, and the artwork in `assets/`. Neither may be used to present another product as ours.

The hosted Elara service is a separate product. Its code and scoring catalogue are not in this repository and are not covered by this licence. The service has its own [terms](https://write.elara-cortex.com/terms).
