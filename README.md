<p align="center">
  <img src="assets/readme/hero.svg" width="1200" alt="Pixel-art game beside a terminal: a robot, a fox and a drone carry a README draft past unrecorded output, dead links, unexplained keys, a missing browser and clashing text, while the terminal shows the skill's own checks. It ends as a README with an animated hero, a terminal demo and checked links." />
</p>

<div align="center">

# repo-readme

**A skill for Claude Code, Codex and other coding agents that writes a complete README from your code, with an animated pixel-art story that looks like your product and, for tools people type, a terminal demo.**

[What it does](#what-it-does) · [See it in action](#see-it-in-action) · [Quick start](#quick-start) · [How to use](#how-to-use) · [Configuration](#configuration) · [How it works](#how-it-works) · [Update and uninstall](#update-and-uninstall) · [Troubleshooting](#troubleshooting) · [Contributing](#contributing)

[![Licence: MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)

</div>

## What it does

- **Explains your project to a stranger.** The README covers what it does, how to install, use, configure and update it, and what to do when it breaks.
- **Starts from the code.** The agent reads the manifests, entry points, routes and compose file. If your old README disagrees with the code, it tells you.
- **Checks what applies.** Deployment steps need a verified production procedure. Licence badges need a tracked project licence. The skill checks visibility and contribution rules before inviting contributions. When visibility is unknown, it follows only explicit contribution guidance.
- **Shows a story.** The hero is a small game about real problems your code solves. Each level names the file that solves its problem.
- **Looks like your product.** Beside the game stands a phone chat, a call, a browser, an editor, a terminal or API requests, in your project's colours. A WhatsApp agent gets a green chat.
- **Shows the commands.** Plugins, skills and command-line tools also get an animated terminal demo.
- **Explains each setting.** For every required environment variable, the skill tells the agent to say how to generate it or where to get it.
- **Opens and closes well.** The name, pitch and links are centred under the hero. The page ends with a thank-you to readers and, for confirmed public open-source projects, contributors.
- **Asks first.** You see a plan before anything is written to your repo. Committing and pushing are left to you.

Both animations are SVG files that play inside GitHub. Readers who prefer reduced motion see the final scene without movement.

## See it in action

<p align="center">
  <img src="assets/readme/demo.svg" width="900" alt="Animated terminal demo of the repo-readme skill: a table of the three ways to run it, followed by /repo-readme being typed at the Claude Code prompt" />
</p>

One skill, two passes. Nothing is written to your repo until you approve the plan.

| You type | What it does |
|---|---|
| `/repo-readme` | Plan a README for the repo in the current folder |
| `/repo-readme <repo path>` | Plan a README for another repo |
| `/repo-readme approved <plan.md>` | Build the approved plan: `README.md` and `assets/readme/` |

The demo stops at the typed command. It shows no results, because no session has been recorded for it.

### What your hero will look like

The skill picks the screen that fits your project. The hero at the top of this page uses the terminal.

| Your project | Screen beside the game | Ready-made colours |
|---|---|---|
| WhatsApp or Telegram agent | Phone chat with typing dots and ticks | `whatsapp` green, `telegram` blue |
| Voice agent | Phone call with a timer and live transcript | `voice` violet |
| Web app or dashboard | Browser page whose statuses change | `web` navy |
| Library or code tool | Editor whose lines turn from red to green | `code` pink |
| Command-line tool, plugin or skill | Terminal | `terminal` amber |
| Backend or webhook service | API requests and responses | `api` teal |

If your project has its own brand colours, those come first. Chats, calls, pages, code and requests use made-up data and are labelled as examples. Terminal output must come from a real run.

## Quick start

**You need**

- Git and a coding agent that can read local files and run Python
- Python 3.8 or later for the builders and static checks
- Optional Playwright for Python with Chromium or Google Chrome for layout checks and contact sheets. Use a Python version supported by your Playwright release.

**Codex and other agents**

1. Clone the whole skill into any folder. A raw GitHub URL alone lacks the local scripts and references.

   ```sh
   git clone https://github.com/kstomar/repo-readme.git
   ```

2. Give the agent the local path to [SKILL.md](SKILL.md) and the target repository:

   ```text
   Follow /path/to/repo-readme/SKILL.md and plan a README for /path/to/project.
   ```

3. Review the plan, then send the path it gives you:

   ```text
   approved /path/to/plan.md
   ```

The slash command and the forked context come from Claude Code. Other agents can run both passes in the same conversation.

**[Claude Code](https://code.claude.com/docs/en/overview)**

1. Install the skill for all your projects:

   ```sh
   git clone https://github.com/kstomar/repo-readme.git ~/.claude/skills/repo-readme
   ```

   To install it for one project only, clone it into `.claude/skills/repo-readme` inside that project.

2. For visual checks, optionally install Playwright and its browser:

   ```sh
   python3 -m pip install playwright
   python3 -m playwright install chromium
   ```

3. Open Claude Code in the repo that needs a README, and type:

   ```text
   /repo-readme
   ```

You should see a short plan: the pitch, the sections, the levels of the story, the screen and colours, and questions about anything the repo does not say. Your repo has not changed yet.

If the command is not in the menu, type `/reload-skills`.

## How to use

### Approve the plan, or change it

Reply in your own words, for example "yes, but leave out the deploy section". The agent then runs the build pass. In Claude Code you can also start it yourself, with any changes after the path:

```text
/repo-readme approved /path/to/plan.md Leave out the deploy section
```

In other agents, send the same text without `/repo-readme` in the conversation.

The build writes `README.md` and `assets/readme/`, then reports what it could not verify. Review the result and commit it when you are happy.

### Refresh an existing README

Run `/repo-readme` again. The plan lists what is kept, moved or dropped from the README you have, so check that part before you approve.

### Change the story or the demo by hand

The text of each animation is in `assets/readme/story.json` and `assets/readme/demo.json` in your repo. Edit the file, then rebuild the SVG from the skill's folder:

```sh
cd ~/.claude/skills/repo-readme
python3 scripts/build_story.py ~/my-project/assets/readme/story.json ~/my-project/assets/readme/hero.svg
python3 scripts/build_terminal.py ~/my-project/assets/readme/demo.json ~/my-project/assets/readme/demo.svg
```

Each command prints the file, its size and the length of the loop. The formats are described in [references/story.md](references/story.md) and [references/terminal.md](references/terminal.md).

### Change the animation, colours or screen

In the plan, ask for what you want, for example "use our brand orange" or "show a phone chat". You can also merge these fields into `story.json`, update the alt text and rebuild the hero with the command above.

```json
{
  "style": "space",
  "characters": "astronauts",
  "speed": "slow",
  "theme": { "preset": "web" }
}
```

Changing `screen.type` also means rewriting the `screen` events of each level, because each screen shows different things. [references/story.md](references/story.md) lists them.

### List a repo's commands for a demo

```sh
python3 scripts/build_terminal.py --scan ~/my-project
```

This prints a draft `demo.json` with the commands and skills found in files tracked by git. Fill in the empty fields and delete `found` before you build it.

### Run the checks by hand

```sh
python3 scripts/check.py ~/my-project/README.md
python3 scripts/check.py ~/my-project/assets/readme/hero.svg --static
python3 scripts/check.py ~/my-project/assets/readme/hero.svg --sheet /tmp/hero.png
```

A clean file ends with `0 problem(s)`. For SVGs, `--static` checks XML, the SVG root, integer dimensions, any viewBox and script elements. Without flags, the checker also tests layout and reduced motion when a browser is available. If Playwright or Chromium is missing, it reports the skipped checks. `--sheet` requires both and fails if either is unavailable. `--sheet` saves a picture of several moments in the animation. Open it, because the check cannot tell whether a picture is ugly or misleading.

## Configuration

The skill has no environment variables, keys or accounts of its own. You can set the look of each animation:

| File | Setting | What it changes | Default |
|---|---|---|---|
| `story.json` | `style` | City towers (`pixel`), planets and meteors (`space`) or pulsing traces (`circuit`) | `pixel` |
| `story.json` | `characters` | The crew: `robots` (robot, fox, drone), `astronauts` (astronaut, rover, satellite) or `woodland` (bear, rabbit, owl) | `robots` |
| `story.json` | `speed` | `slow` (25% longer), `normal` or `fast` (25% shorter) | `normal` |
| `story.json` | `screen.type` | The product screen: `chat`, `call`, `browser`, `editor`, `terminal` or `api` | none, a scoreboard instead |
| both | `theme.preset` | Ready-made colours: `whatsapp`, `telegram`, `voice`, `web`, `code`, `terminal` or `api` | none |
| both | `theme.accent` | Highlight colour, as six-digit hex | `#ffb454` |
| `story.json` | `theme.background` | The dark base colour, as six-digit hex. Sky, buildings, ground and panels are mixed from it and the accent. A shade too light for the white title is refused | `#0f1222` |

```json
"theme": { "accent": "#6c8cff", "background": "#101820" }
```

A story has 2 to 6 levels and 2 to 6 final cards, or up to 4 cards beside a browser, editor, terminal or API screen. What each screen can show is described in [references/story.md](references/story.md). A command menu in the demo shows up to 5 commands. Rebuild the SVG after a change.

## How it works

1. **Plan pass.** The agent reads your repo and saves a plan in a temporary folder. It writes nothing in your repo.
2. **Your decision.** You approve the plan or ask for changes.
3. **Build pass.** The agent builds the SVGs, writes the README and runs the checks.

The levels in the hero are guards in the scripts:

| Level | Problem | What the script does | Limit |
|---|---|---|---|
| 1. Real output | A demo shows results nobody recorded | [build_terminal.py](scripts/build_terminal.py) refuses anything after a typed command unless `recorded_from` names the run | It cannot tell whether that run is genuine |
| 2. Live links | Links to missing files or headings | [check.py](scripts/check.py) reports them | External links are not checked |
| 3. Explain keys | The compose file needs a variable the README never mentions | [check.py](scripts/check.py) reports it | Covers only variables written as `${NAME:?...}` or `${NAME?...}`, and only checks that the name appears |
| 4. Find a browser | Playwright's own browser does not start | [common.py](scripts/common.py) tries cached Chromium builds, then Google Chrome | It does not install a browser |
| 5. Clear picture | Text overlaps, is cut off or is hard to read | [check.py](scripts/check.py) tests 48 moments of the loop, and the reduced-motion view | Requires a browser and does not judge the design |

The result is a README with a story hero that looks like your product, a centred header, a terminal demo if people type commands, setup and any verified deployment steps, checked local links and a closing thank-you.

## Update and uninstall

Update a personal Claude Code install:

```sh
git -C ~/.claude/skills/repo-readme pull
```

**Warning:** uninstalling deletes the skill's folder, including any changes you made in it. READMEs and images already in your repos stay.

```sh
rm -rf ~/.claude/skills/repo-readme
```

## Troubleshooting

| What you see | What to do |
|---|---|
| `git clone` says the destination already exists | The skill is already there. Update it instead |
| `git pull` says `not a git repository` | The skill was copied, not cloned. Move its folder out of `~/.claude/skills/`, then clone it again |
| `/repo-readme` is not in the menu | Check that `~/.claude/skills/repo-readme/SKILL.md` exists, then type `/reload-skills` |
| You approved, but got another plan | The build pass needs `approved` and the path to a plan file that still exists. Temporary folders can be cleared, so approve the new plan |
| `cannot create contact sheet` | Install Playwright and Chromium with the commands in step 2 of the Claude Code [quick start](#quick-start), or run the check without `--sheet` |
| `Static SVG checks only` | For visual checks, omit `--static` and ensure Playwright and Chromium or Chrome are available |
| `output needs screen.recorded_from` | Name the real run the output was copied from, or use `note` for your own words |
| `story.json problems` or `demo.json problems` | Fix the fields listed below the message |
| `remove 'found' once you have chosen what to show` | Delete the `found` list from `demo.json` |
| Lines starting with `PROBLEM` | Each line names one thing to fix. Run the check again afterwards |

## Project layout

| Path | What it is |
|---|---|
| [SKILL.md](SKILL.md) | The instructions the agent follows |
| [references/](references) | Guides for the README, the story and the terminal demo |
| [scripts/build_story.py](scripts/build_story.py) | Makes the hero from `story.json` |
| [scripts/screens.py](scripts/screens.py) | Colour themes and the product screens in the hero |
| [scripts/build_terminal.py](scripts/build_terminal.py) | Makes the terminal demo from `demo.json` |
| [scripts/check.py](scripts/check.py) | Checks SVGs and READMEs |
| [scripts/common.py](scripts/common.py) | Browser lookup, text check and contact sheet |
| [assets/readme/](assets/readme) | The visuals on this page, and their sources |

## Develop and test

There are no automated tests. After changing a script, rebuild this page's visuals from the repo root and check them:

```sh
python3 scripts/build_story.py assets/readme/story.json assets/readme/hero.svg
python3 scripts/build_terminal.py assets/readme/demo.json assets/readme/demo.svg
python3 scripts/check.py assets/readme/hero.svg --sheet /tmp/hero.png
python3 scripts/check.py assets/readme/demo.svg --sheet /tmp/demo.png
python3 scripts/check.py README.md
```

The build scripts use only Python's standard library.

## Contributing

Found a bug or have an idea? [Open an issue](https://github.com/kstomar/repo-readme/issues). For a fix, send a pull request, and run the checks in [Develop and test](#develop-and-test) first.

Thank you to everyone who takes the time to contribute.

## Licence

[MIT](LICENSE)

<div align="center">

**Thank you for visiting, and to everyone who contributes issues, ideas and pull requests.**

</div>
