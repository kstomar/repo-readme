# Writing the README

A reader arrives with one question at a time: what is this, can I try it, how do I use it, how do I run it for real, what do I do when it breaks. Answer in that order.

## Which sections

| Section | App or service | Library | Plugin, skill, CLI |
|---|---|---|---|
| Hero, name, pitch, links | yes | yes | yes |
| What it does | yes | yes | yes |
| See it in action (terminal demo) | - | - | yes |
| Quick start | yes | Install + first example | Install + first command |
| How to use | yes | yes | yes |
| Configuration | yes | if any | if any |
| How it works | yes | short | short |
| Deploy | if a production procedure is verified | - | - |
| Backup and update | if supported by documented procedures | - | Update |
| Develop and test | yes | yes | yes |
| Troubleshooting | yes | if known | yes |
| Project layout | yes | if large | if large |
| Contributing | if confirmed public and open source, or a tracked policy applies | same | same |
| Licence | if a tracked project licence applies | same | same |
| Thank you | yes | yes | yes |

Leave out a section with nothing true to say. If something readers clearly need is missing from the repo, such as deploy steps, say so in the plan instead of inventing it.

## What each section needs

**Header.** Name, pitch, section links and badges, centred under the hero in one `<div align="center">`. The markup is in `SKILL.md`, step 5. The rest of the README stays left-aligned, because centred paragraphs and lists are hard to read.

**Pitch.** One sentence: what it does, for whom, and what makes it different. No adjectives that need proof.

**What it does.** 3-6 bullets. Start each with the result for the user, not the technology.

**Quick start.** The shortest path to seeing it work.
- Requirements first, with versions taken from the Dockerfile, manifest or lock files.
- Numbered steps, one action each, commands ready to paste.
- After the last step, say what the reader should see: an address, a message, a screen. Without that they cannot tell success from failure.

**How to use.** Organised by what people want to do, not by menu or file.
- One line on the goal, then the steps or command, then the result.
- Cover the 3-6 most common tasks. Link to docs for the rest.
- Use realistic example values, never real customers, keys or domains. Use `example.com`.

**Configuration.** A table: name, what it does, default, required or not. Read it from the settings code, compose file and example environment file. Say what must be restarted after a change.

**Environment variables.** Part of Configuration, whenever the project has any. A reader who meets an empty `SECRET_KEY=` needs to know what to put there, so every required variable gets one of these:

| Kind | What to write | Example |
|---|---|---|
| Random secret | The command that makes it, in the format the code expects | `openssl rand -hex 32` |
| Key from a service | Where to get it, click by click, with the link, the permissions needed, and whether it costs money | "Google AI Studio > Get API key" |
| Address or id | Its format, and where to find it | `postgresql://USER:PASSWORD@HOST:5432/NAME` |
| Your choice | Allowed values and a sensible default | `LOG_LEVEL`: `DEBUG`, `INFO`, `WARNING` |

- Start with how to create the file: the repo's own generator script if it has one, otherwise copying the example file.
- Find the expected format in the code, such as a minimum length or a base64 key. A wrong format fails later with a confusing error. Frameworks often have their own command: `bin/rails secret`, `php artisan key:generate`, `npx auth secret`.
- Run each generating command once to confirm it works, and throw the result away. Never put a real or generated value in the README. Use `your-key-here`.
- Say what happens if a secret is changed or lost: people signed out, or stored data that can no longer be read.
- Say that the file must not be committed, and check that `.gitignore` covers it. If it does not, report that to the user.
- If a key is entered in a dashboard rather than the environment file, say so. People look for it in the wrong place.

**How it works.** The main flow in 4-7 numbered steps. Cover every level of the hero, since images cannot be searched or read aloud.

**Deploy.** Include this section only when a tracked workflow, production configuration or deployment guide identifies a supported route to production. Local Compose setup, a Dockerfile or a test workflow alone is insufficient. Check that the commands match the current entry point. Describe only verified steps for a first deployment.
1. What is needed: server size, domain, open ports, accounts.
2. Steps from an empty server to a working address, in order.
3. How to check it worked: a health address, a status command.
4. A short checklist before real users arrive: secrets changed, HTTPS on, backups running.

Find these in compose files, Dockerfiles, CI workflows, Procfile, Capfile, `fly.toml`, `render.yaml`, `vercel.json` or existing docs. Describe only the ways the repo supports.

**Backup and update.** The commands, how to restore, and what a backup does **not** contain. Mark anything that deletes or replaces data with a warning before the command, not after.

**Develop and test.** Run it locally, run the tests, and what the tests need.

**Troubleshooting.** A table: what you see, what to check. Take problems from the docs, error messages in the code and closed issues. Do not guess.

**Visibility and licence.** Confirm visibility through authorized host metadata or the owner. If unavailable, record unknown in the plan. Check the contents and scope of tracked licence files, including LICENCE, LICENSE and COPYING variants. Ignore licences for vendored packages. Link the actual project file. If it is missing, omit the licence section and badge. Never assume MIT. Flag conflicting terms in the plan and omit unverified claims.

**Contributing.** For confirmed public open-source projects, explain how to report a bug, suggest an idea or send a change. Thank people who contribute. Link to the contributing file if there is one, and to the real issues page if the project has one. Do not invent rules or a review process. For private, internal, proprietary or uncertain projects, include only instructions explicitly allowed by a tracked contribution policy. Omit the section when no such policy exists.

**Thank you.** The last thing on the page, after the licence, centred and without a heading. One or two sentences:

```markdown
<div align="center">

**Thank you for visiting, and to everyone who contributes issues, ideas and pull requests.**

</div>
```

- Unless public visibility and open-source terms are both confirmed, thank the reader only, and do not invite pull requests.
- Name a contributor or a project only if git history or a file in the repo proves the contribution. Never publish email addresses from git history.

## When docs already exist

The README gives the short version of each task and links to the full guide. Copying whole guides makes two versions that drift apart. Someone should still be able to install and use the project from the README, with deployment instructions where verified.

## Style

- Short sentences and everyday words. Many readers are not native English speakers.
- Say "you". Use the exact names shown on screen, in bold.
- Every command goes in a code block with its language, without a `$` in front.
- Say where a command runs if it is not the repo root.
- Under about 300 lines. Put long tables in `<details>`.
- No filler such as "blazing fast", "seamless" or "simply".

## Check every command

A wrong command costs more trust than a missing one. For each one, confirm the file, script, flag or service name exists in the repo. Run the safe ones in a temporary clone. List what you did not run in your final report.
