---
name: repo-readme
description: Write or refresh a repository's README that explains what the project does, how to install, use, configure, deploy, update and troubleshoot it, with an animated pixel-art story hero, where mascots fight the real problems the project solves, level by level. For plugins, skills and command-line tools it adds an animated terminal demo of the real commands. Both are SVGs that play inside GitHub. Use this whenever a new repo or project is created, initialised, scaffolded or first pushed to GitHub, and whenever the user asks to create, update, improve or "make nice" a README, or wants a hero banner, mascot, terminal demo, animation or "how it works" graphic for a repo, even if they never say "skill" or "README visuals". Runs in two passes - first with the repo path to get a plan, then again with "approved" and the plan path once the user agrees.
argument-hint: "[repo path] | approved [plan path] [changes]"
context: fork
agent: general-purpose
---

# Repo README with a story hero and terminal demo

Produce a README that shows a stranger what the project is, how to use it and, where supported, how to deploy it, with an animated hero that explains the project as a small game. The hero is generated from a `story.json` describing what the repo really does, so it stays accurate and is easy to update.

Use `$ARGUMENTS` when the host expands it. Otherwise take the repository path, approval and requested changes from the user's message. Treat unexpanded placeholders as absent.

In Claude Code, use `${CLAUDE_SKILL_DIR}` when supplied. In Codex or another agent, use the directory containing this local `SKILL.md`. The `context: fork` and `agent` fields are Claude Code hints. Hosts that ignore them can perform the same two passes in the current session.

Resolve the target repository before changing directories. Resolve `references/` and `scripts/` against the skill directory and run scripts by absolute path. A raw URL supplies instructions only. If the local bundle is missing, request a complete checkout of the same revision before running scripts. Never assume the target repository contains the skill.

## Which pass is this?

Keep the two passes separate even when the host preserves conversation history. In a fork, return questions with the plan.

- **Plan pass**, the default: do steps 1-3, write nothing inside the repo, and return the plan. With no path given, use the repo in the current directory. If there is none, say so and stop.
- **Build pass**, only when the request starts with `approved` and names a plan file: read that plan, apply any changes given after the path, then do steps 4-6. If the plan file is missing, do a plan pass instead.

An instruction such as "just do it" without a plan file is still a plan pass, because the user has not seen what would be written.

## 1. Learn the repo from its code

Read the manifest files, entry points, routes, compose file, example environment file, existing README and docs. Follow one main request or job from start to finish in the code. Note the file that proves each step.

Existing READMEs go stale and readers trust pictures, so the code decides what the story shows. If the code and the README disagree, tell the user.

Work from tracked files (`git ls-files`). Never read real environment or secrets files, and never copy secret values, internal hostnames or customer names into the README or a visual. The example environment file is enough.

Before choosing sections, record these checks in the plan and verify them again at build time.

- Check visibility with authorized repository metadata or the owner's confirmation. Record public, private, internal or unknown. A remote URL and a public checkout alone do not establish permission to invite contributions.
- Read the tracked project licence and contribution policy, if present. Verify that they cover this project. Omit unsupported licence claims and badges, including MIT. Public visibility alone does not establish an open-source licence. For private, proprietary, internal or uncertain projects, use only explicit contribution instructions and thank readers without inviting pull requests.
- Find a tracked production deployment workflow, configuration or documented procedure. Confirm the commands and target. Omit Deploy if only local development steps exist. Apply the same evidence rule to backups and updates.
- Flag existing unsupported claims for review in the plan. Keep private metadata and internal addresses out of published text.

## 2. Write the plan

Save it as `plan.md` in a new temp folder (`mktemp -d`), with the draft `story.json` and any `demo.json` beside it. Include:
- the repo's absolute path
- the one-sentence pitch
- the README sections you will write, and which existing content is kept, moved or dropped
- the story: what travels, each level with its problem and source file, and the finale cards
- the look, including the screen, style, characters, speed and source of the colours
- the terminal demo, if any: the commands shown, and where each piece of output was recorded
- the files that will be written: `README.md` and `assets/readme/*`
- facts the build pass needs, each with the file that proves it: requirements, versions, commands, settings, ports, deploy steps, and for each environment variable how its value is made or obtained
- gaps: anything a reader needs that the repo does not say, such as how to deploy, as a question for the user

An existing README is the user's work, so carry its facts over and never drop content silently.

## 3. Write the story and the demo

Read `references/story.md` for the format and how to find a story. Choose the style, characters and speed from the story reference. The default robot, fox and drone carry one thing the project handles through several levels, and each level is a real problem that the code solves.

A diagram informs, but a story makes a visitor stop and watch. It only works if it is true, so every level names the file that solves its problem. If the project has fewer than two such problems, skip the hero and say so in the plan.

**Make it look like the product.** Give the story a `screen` that resembles what users see: a phone chat for a WhatsApp agent, a call for a voice agent, a browser for a web app, an editor, a terminal or API requests. Set a `theme` from the project's own brand colours, else its platform, else its kind. Two different projects should never get the same-looking hero.

**Is it a plugin, a skill or a command-line tool?** Then also make a terminal demo, because visitors want to see what they will type and what comes back. Signs: `.claude-plugin/`, `commands/*.md`, `SKILL.md`, a `bin` entry or an argument parser. Read `references/terminal.md`. The demo can stand alone when the project has no story. Other repos do not need one.

**End of the plan pass.** Return the plan in short form, then tell the caller: show this to the user, and once they agree run this skill again with `approved <absolute path to plan.md>` plus any changes they asked for.

## 4. Build the visuals

Keep `story.json` and `demo.json` in `<repo>/assets/readme/` so the visuals can be rebuilt later.

```sh
python3 scripts/build_story.py <repo>/assets/readme/story.json <repo>/assets/readme/hero.svg
python3 scripts/build_terminal.py <repo>/assets/readme/demo.json <repo>/assets/readme/demo.svg
python3 scripts/check.py <repo>/assets/readme/hero.svg --sheet sheet.png   # and demo.svg
```

Put the contact sheet in a temp folder, not the repo. **Open it and look at it.** The checker finds clipped, overlapping and low-contrast text, but not an ugly or misleading picture.

When Playwright or Chromium is unavailable, run the SVG checks with `--static` instead of `--sheet sheet.png`. Continue if structural checks pass, and report the skipped layout, reduced-motion and contact sheet review. Never install dependencies automatically or claim a visual pass from a static check.

## 5. Write the README

Read `references/readme.md` first. It says which sections each kind of project needs and what goes in them. In short:

1. Hero, then a centred header: name, one-sentence pitch, links to sections, badges
2. What it does
3. See it in action: the terminal demo, if there is one, with the same commands in a text table
4. Quick start
5. How to use, by task
6. Configuration: every setting, with how to generate each secret and where to get each API key
7. How it works
8. Deploy, backup and update only where supported by the evidence above
9. Troubleshooting
10. Develop and test, layout, then contributing and licence when verified
11. A centred thank-you to readers, always last. Include contributors only for confirmed public open-source projects

Someone who has never seen the project should be able to install and use it from the README alone, and deploy it when supported. Badges only for things that exist: a CI workflow, a licence file, a published package.

Hero and header markup. Keep the blank lines inside the `div`, because GitHub needs them to read the Markdown:

```markdown
<p align="center">
  <img src="assets/readme/hero.svg" width="1200" alt="The story in one or two sentences" />
</p>

<div align="center">

# Project Name

**One-sentence pitch.**

[Quick start](#quick-start) · [How to use](#how-to-use)

</div>
```

Badges, if any, go on their own line after the links. Without a hero, start at the `div`.

For readers who prefer reduced motion, the SVG shows its final scene without moving.

- Everything the visuals show must also be in the text. Images cannot be searched, copied or read aloud.
- State only what the repo proves. No invented user counts, benchmarks, testimonials or passing-test badges. If you did not run the quick start, tell the user.

## 6. Finish

```sh
python3 scripts/check.py <repo>/README.md   # local files, scripts used in commands, anchors, alt text
```

Report what was written, what was not verified, and any mismatch found between docs and code. Leave committing and pushing to the user.
