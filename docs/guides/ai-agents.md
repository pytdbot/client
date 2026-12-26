---
description: Give a coding agent the right documentation with the Pytdbot skill and the documentation in the terminal.
---

# AI agents

Language models know the HTTP Bot API well and TDLib less. Without help, they invent methods. Pytdbot comes with two things that prevent this.

## The skill

[`SKILL.md`](https://github.com/pytdbot/client/blob/main/pytdbot/ai/SKILL.md) is a short text that explains how to write bots with Pytdbot. For Claude Code, put it in your project:

```bash
mkdir -p .claude/skills/pytdbot
curl -o .claude/skills/pytdbot/SKILL.md \
  https://raw.githubusercontent.com/pytdbot/client/main/pytdbot/ai/SKILL.md
```

For other tools, use their folder for skills or rules, or ask the agent to read the file first.

## Documentation in the terminal

The package contains the reference of the version you have installed, and agents can search it. So can you.

```bash
pytdbot-docs search "send photo"
pytdbot-docs function sendMessage getChat
pytdbot-docs type message
pytdbot-docs helper reply_text
```

| Command | Shows |
| --- | --- |
| `search` | Names that match. `--kind function` limits it to one kind. |
| `function`, `type`, `class`, `update` | One or more entries of TDLib. |
| `helper` | Shortcuts and utilities of Pytdbot. `-q` searches them. |
| `batch` | Different kinds at once, such as `function:sendMessage type:message`. |
| `stats` | The version of TDLib and the number of entries. |

`python -m pytdbot.docs` is the same command. Add `--json` to get data for a program.

## Files for models

[`llms.txt`](https://github.com/pytdbot/client/blob/main/llms.txt) is an index of the documentation for language models.

Check what an agent writes, as you would with any code. A quick test is to look up each method it uses with `pytdbot-docs function`.
