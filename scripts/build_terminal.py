#!/usr/bin/env python3
"""Animated terminal demo for a plugin, skill or command-line tool.

Usage: build_terminal.py --scan <repo>              print a draft demo.json from the repo's real commands and skills
       build_terminal.py demo.json out.svg
"""
import argparse
import json
import re
import subprocess
import sys
import textwrap
from html import escape
from pathlib import Path

from build_story import ROBOT, LEGS, Timeline, sprite
from screens import palette

W, H, LINE, CHAR, LEFT, COLUMNS = 1040, 640, 22, 9, 30, 108
TOP, BOTTOM = 140, H - 104  # the part of the window where output appears
INK = {"text": "#e8eaf6", "dim": "#868dac", "name": "#8ec7ff", "good": "#5ad19a", "bad": "#ff6b7a", "line": "#4b5275"}


def scan(repo):
    """Commands and skills a user can type, with descriptions copied from their own files."""
    repo = Path(repo).resolve()
    listing = subprocess.run(["git", "-C", str(repo), "ls-files", "-z"], capture_output=True, text=True, check=True)
    files = listing.stdout.split("\0")[:-1]
    tracked = set(files)

    def field(text, name):
        found = re.search(rf"^{name}:[ \t]*(.*(?:\n[ \t]+\S.*)*)", text, re.M)
        value = re.sub(r"\s+", " ", found[1]).strip() if found else ""
        value = re.sub(r"^[>|][+-]? ", "", value)
        return value[1:-1] if len(value) > 1 and value[0] == value[-1] and value[0] in "'\"" else value

    def owner(path):
        for folder in path.parents:
            manifest = folder / ".claude-plugin/plugin.json"
            if manifest.relative_to(repo).as_posix() in tracked and manifest.is_file():
                return json.loads(manifest.read_text()).get("name", "") + ":"
            if folder == repo:
                return ""
        return ""

    entries = []
    for name in files:
        path = repo / name
        is_skill = path.name == "SKILL.md"
        if not (is_skill or path.suffix == ".md" and path.parent.name == "commands") or not path.is_file():
            continue
        head = re.match(r"---\n(.*?)\n---", path.read_text(errors="replace"), re.S)
        if not head:
            continue
        invocable = field(head[1], "user-invocable")
        if re.fullmatch(r"""(?:false|'false'|"false")(?:\s+#.*)?""", invocable, re.I):
            continue
        label = (field(head[1], "name") or path.parent.name if is_skill else path.stem)
        entries.append({"name": "/" + owner(path) + label, "arguments": field(head[1], "argument-hint"), "description": field(head[1], "description"), "source": name})
    return {"name": repo.name, "about": "", "folder": "~/my-project", "alt": "Animated terminal demo: ",
            "events": [{"table": {"columns": ["Command", "What it does"], "rows": [[e["name"], e["description"]] for e in entries]}},
                       {"type": "", "menu": [{"name": e["name"], "description": e["description"]} for e in entries[:5]]}],
            "found": entries}


def validate(demo):
    problems = [f"missing '{k}'" for k in ("name", "about", "folder", "alt", "events") if not demo.get(k)]
    if "found" in demo:
        problems.append("remove 'found' once you have chosen what to show")
    typed = False
    kinds = {"type", "say", "output", "table", "tree"}
    for n, event in enumerate(demo.get("events", []), 1):
        if len(kinds & set(event)) != 1:
            problems.append(f"event {n}: needs exactly one of {sorted(kinds)}")
        if "type" in event and not 1 <= len(event["type"]) <= 90:
            problems.append(f"event {n}: 'type' must be 1 to 90 characters")
        typed = typed or "type" in event
        if ("output" in event or typed and "type" not in event) and not event.get("recorded_from"):
            problems.append(f"event {n}: what follows a command must be copied from a real run; name that run in 'recorded_from'")
    if problems:
        sys.exit("demo.json problems:\n  " + "\n  ".join(problems))


def text(value, column, y, color="text", weight=400):
    # textLength pins every font to the same grid, so columns line up on all systems.
    value = value.rstrip()
    return (f'<text x="{LEFT + column * CHAR}" y="{y}" fill="{INK[color]}" font-weight="{weight}" textLength="{len(value) * CHAR}" '
            f'xml:space="preserve">{escape(value)}</text>') if value else ""


def build(demo):
    validate(demo)
    accent = palette(demo.get("theme", {}))["accent"]
    lines, prompts, spins = [], [], []  # lines: (time, row, svg). prompts: (typing start, enter time, text, menu)
    now, row = .9, 0

    def put(svg, pause=.05, rows=1):
        nonlocal now, row
        lines.append((now, row, rows, svg))
        row += rows
        now += pause

    for event in demo["events"]:
        if "type" in event:
            begin, menu = now, event.get("menu", [])[:5]
            now += len(event["type"]) * .07 + (1.6 if menu else .5)
            prompts.append((begin, now, event["type"], menu))
            if menu:  # make room above the prompt, as a real terminal does
                lines.append((begin + .1, row, len(menu) + .8, ""))
            put(f'<rect x="{LEFT - 6}" y="-16" width="{(len(event["type"]) + 2) * CHAR + 12}" height="22" rx="4" fill="#ffffff" fill-opacity=".1"/>'
                + text("❯", 0, 0, "dim") + text(event["type"], 2, 0, "text", 700), .15)
            put("", 0)
            spins.append((now, now + 1.1))
            now += 1.2
        elif "say" in event:
            for k, part in enumerate(textwrap.wrap(event["say"], COLUMNS - 2)):
                put((f'<circle cx="{LEFT + 4}" cy="-5" r="4.5" fill="{INK["text"]}"/>' if k == 0 else "") + text(part, 2, 0), .12)
            put("", .35)
        elif "output" in event:
            for raw in event["output"]:
                for part in textwrap.wrap(raw, COLUMNS - 2, drop_whitespace=False, replace_whitespace=False) or [""]:
                    color = "good" if part.lstrip().startswith(("✓", "✔")) else "bad" if part.lstrip().startswith(("✗", "✘")) else "text"
                    put(text(part, 2, 0, color), .12)
            put("", .35)
        elif "tree" in event:
            tree = event["tree"]
            put(f'<circle cx="{LEFT + 4}" cy="-5" r="4.5" fill="{accent}"/>' + text(tree["title"], 2, 0, "text", 700), .3)
            for k, (name, about) in enumerate(tree["items"]):
                put(text("└" if k == len(tree["items"]) - 1 else "├", 3, 0, "dim") + text(name, 5, 0, "name", 700) + text(about[:COLUMNS - 8 - len(name)], 7 + len(name), 0, "dim"), .22)
            put("", .4)
        else:
            columns, rows = event["table"]["columns"], event["table"]["rows"]
            first = min(max(len(r[0]) for r in [columns, *rows]) + 2, 46)
            second = COLUMNS - first - 6
            x0, x1, x2 = LEFT + 12, LEFT + 12 + (first + 1) * CHAR, LEFT + COLUMNS * CHAR - 12
            for k, (left, right) in enumerate([columns, *rows]):
                cells = [textwrap.wrap(left, first - 1) or [""], textwrap.wrap(right, second) or [""]]
                tall = max(map(len, cells))
                height = tall * LINE + 10
                svg = "".join(text(part, 2.6, n * LINE + 4, "name" if k else "text", 600) for n, part in enumerate(cells[0]))
                svg += "".join(text(part, first + 3.6, n * LINE + 4, "text", 400 if k else 600) for n, part in enumerate(cells[1]))
                svg += f'<path d="M{x0} -18H{x2}V{height - 18}H{x0}zM{x1} -18V{height - 18}" fill="none" stroke="{INK["line"]}"/>'
                put(svg, .3, height / LINE)
            put("", .5, 1.4)

    total = now + 3.6
    time = Timeline(total, total - .5)
    room = (BOTTOM - TOP) / LINE

    # Output scrolls up in step with new lines once the window is full.
    scroll, offset = [(0, (0, 0))], 0
    for at, start, rows, _ in lines:
        need = max(start + rows + .6 - room, 0)
        if need > offset:
            scroll += [(at - .06, (0, -offset * LINE)), (at, (0, -need * LINE))]
            offset = need
    log = "".join(time.show(f'<g transform="translate(0 {TOP + 18 + start * LINE:g})">{svg}</g>', at, None, .05) for at, start, _, svg in lines if svg)
    log = time.wrap(log, "transform", scroll)

    base = H - 58
    rules = "".join(f'<rect x="{LEFT - 6}" y="{y}" width="{W - 2 * LEFT + 12}" height="1" fill="{INK["line"]}"/>' for y in (base - 24, base + 14))
    prompt, cursor = [text("❯", 0, base, "text", 700)], [(0, (0, 0))]
    for begin, enter, typed, menu in prompts:
        for k, char in enumerate(typed):
            at = begin + (k + 1) * .07
            prompt.append(time.show(text(char, 2 + k, base), at, enter, .01))
            cursor += [(at - .01, (k * CHAR, 0)), (at, ((k + 1) * CHAR, 0))]
        cursor += [(enter - .01, (len(typed) * CHAR, 0)), (enter, (0, 0))]
        if menu:
            top, wide = base - 40 - len(menu) * LINE, max(len(m["name"]) for m in menu) + 3
            items = f'<rect x="{LEFT - 6}" y="{top - 8}" width="{W - 2 * LEFT + 12}" height="{len(menu) * LINE + 16}" rx="6" fill="#1c2142" stroke="{INK["line"]}"/>'
            for k, item in enumerate(menu):
                y, chosen = top + 15 + k * LINE, item["name"] == typed.split()[0] or k == 0 and typed.split()[0] not in [m["name"] for m in menu]
                about = textwrap.shorten(item["description"], COLUMNS - wide - 2, placeholder="…")
                items += (text("❯", 0, y, "text") if chosen else "") + text(item["name"], 2, y, "name" if chosen else "dim", 700) + text(about, 1 + wide, y, "text" if chosen else "dim")
            prompt.append(time.show(items, begin + .1, enter, .05))
    prompt.append(f'{time.wrap(f"<rect class={chr(34)}blink{chr(34)} x={chr(34)}{LEFT + 2 * CHAR}{chr(34)} y={chr(34)}{base - 14}{chr(34)} width={chr(34)}9{chr(34)} height={chr(34)}18{chr(34)} fill={chr(34)}{accent}{chr(34)}/>", "transform", cursor)}')
    spinner = "".join(time.show(f'<rect class="spin" x="{LEFT}" y="{base - 48}" width="9" height="9" fill="{accent}"/>' + text("Working…", 2, base - 39, "dim"), a, b, .05) for a, b in spins)

    robot = f'<g transform="translate({LEFT + 28} 112)"><g class="bob"><g transform="translate(0 -6)">{sprite(ROBOT, 3)}</g>{sprite(LEGS["robot"][0], 3)}</g></g>'
    head = (robot + text(demo["name"], 8, 78, "text", 700) + text(demo["about"][:90], 8, 100, "dim") + text(demo["folder"], 8, 120, "dim"))
    head = time.wrap(head, "transform", scroll)  # scrolls away like any other line
    dots = "".join(f'<circle cx="{24 + k * 20}" cy="20" r="6" fill="{c}"/>' for k, c in enumerate(("#ff6b7a", "#ffc83d", "#5ad19a")))
    curtain = time.wrap(f'<rect y="41" width="{W}" height="{H}" fill="#12162e"/>', "opacity", [(0, 1), (.25, 0), (total - .3, 0), (total, 1)])
    alt = escape(demo["alt"], quote=True)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{alt}"><title>{alt}</title>
<defs><clipPath id="window"><rect width="{W}" height="{H}" rx="12"/></clipPath><clipPath id="view"><rect y="41" width="{W}" height="{BOTTOM - 41}"/></clipPath><style>
text{{font:15px ui-monospace,SFMono-Regular,Menlo,Consolas,"DejaVu Sans Mono",monospace}}
.blink{{animation:blink 1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}
.spin{{transform-box:fill-box;transform-origin:center;animation:spin .8s steps(4) infinite}}@keyframes spin{{to{{transform:rotate(180deg)}}}}
.bob{{animation:bob 1s steps(2) infinite}}@keyframes bob{{50%{{transform:translateY(-3px)}}}}
{"".join(time.css)}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style></defs>
<g clip-path="url(#window)"><rect width="{W}" height="{H}" fill="#12162e"/>
<g clip-path="url(#view)" data-moves="1">{head}{log}</g>
{rules}{spinner}{"".join(prompt)}{curtain}
<rect width="{W}" height="40" fill="#1c2142"/>{dots}</g></svg>
""", total


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("demo", nargs="?")
    parser.add_argument("out", nargs="?")
    parser.add_argument("--scan", metavar="REPO")
    args = parser.parse_args()
    if args.scan:
        print(json.dumps(scan(args.scan), indent=2, ensure_ascii=False))
        sys.exit()
    if not args.out:
        parser.error("give demo.json and out.svg, or --scan REPO")
    svg, seconds = build(json.loads(Path(args.demo).read_text()))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg)
    print(f"{out} ({out.stat().st_size / 1024:.0f} KB, {seconds:.0f}s loop)")
