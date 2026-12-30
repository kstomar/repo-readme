# Terminal demo

For repos that people use by typing: Claude Code plugins, skills, slash commands and command-line tools. It shows the available commands, the command menu, and a command being run.

## Start from the scan

```sh
python3 scripts/build_terminal.py --scan <repo> > demo.json
```

It lists every command and skill a user can type, with descriptions copied from their own files. Then edit the draft: fill in the empty fields, put the most useful commands first, and delete `found`. For a command-line tool the scan finds nothing, so take the commands from its help output.

Keep the table to about 10 rows. Shorten long skill descriptions to what the command does, without changing the meaning. Put the full list in the README text.

## Format

```json
{
  "name": "my-plugin",
  "about": "One line, under 90 characters",
  "folder": "~/my-project",
  "alt": "Animated terminal demo of ...",
  "events": [
    { "say": "This plugin adds 3 commands:" },
    { "table": { "columns": ["Command", "What it does"], "rows": [["/my:check", "Check the setup"]] } },
    { "type": "/my:check", "menu": [{ "name": "/my:check", "description": "Check the setup" }] },
    { "output": ["✓ Ready"], "recorded_from": "node scripts/check.mjs" }
  ]
}
```

| Event | Shows |
|---|---|
| `say` | A line of narration |
| `table` | Two columns, row by row |
| `type` | A command typed at the prompt, with an optional `menu` of up to 5 commands |
| `output` | Printed lines. Lines starting with ✓ or ✗ turn green or red |
| `tree` | `{ "title": "Running 3 agents", "items": [["name", "what it does"]] }` |

`theme` is optional. Give it the same preset or `accent` as the story, so the two visuals match.

## What follows a command must be real

Readers take a terminal for a recording. So everything after the first `type` needs `recorded_from`, naming the run it was copied from. You may shorten a long run, but not reword it or add results.

Only run a command yourself if it is read-only, free and needs no account: help, status, version. Run it in a temporary clone. For anything that costs money, changes files or calls a service, ask in the plan for the user to paste a real session. Without one, end the demo on the typed command and its menu.

Remove personal paths, names, tokens and account details from recorded output.
