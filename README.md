# Elara Shakespeare QA

A writing assistant to rewrite essays, get feedback on a report, proposal or manuscript, and compare a draft with its original. Elara checks your text against the evidence you supply. For example, it flags a revision that turns a possible delivery into a promise, or that changes a date or quantity. It cannot verify truth or certify legal correctness.

This repository lets Claude Code and Gemini CLI find and connect to the hosted Elara service. It contains only connection settings, instructions and an icon. No local program is installed, and no credential is stored here, because the service runs at https://write.elara-cortex.com/ and you sign in there.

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

Then type `/mcp`, choose elara-writer-qa and select the sign-in option. Your browser opens the Elara sign-in page; when you finish, Claude Code connects.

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
| `assets/icon.png` | Icon |

## Plans and support

A short comparison needs no account. Plans are listed at https://write.elara-cortex.com/. Contact: hello@elara-cortex.com

Copyright ELARA·CORTEX. See `LICENSE.txt`.
