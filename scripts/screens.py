"""Colour themes, and the product screen that stays on the right of the hero while the game plays."""
import re
import textwrap

DEFAULT = {
    "background": "#0f1222", "accent": "#ffb454", "sky": "#262c66", "building": "#1c2250", "window": "#36408a", "ground": "#e9ecfb",
    "edge": "#c3c9ea", "pit_edge": "#9aa3cf", "code": ("#6c8cff", "#9aa3cf", "#9aa3cf", "#c98bdb", "#5fbf9b"), "tag": "#1b2046", "panel": "#0c1024",
    "panel_shadow": "#05070f", "panel_line": "#3a437c", "muted": "#8f98cc", "hint": "#a3a9cc", "soft": "#c5cbee", "star": "#aeb8ff",
    "empty": "#262d5c", "on_accent": "#2a1a05", "accent_dark": "#8a5a1c",
}
PRESETS = {
    "whatsapp": {"background": "#08201b", "accent": "#25d366"},
    "telegram": {"background": "#0b1c2c", "accent": "#37aee2"},
    "voice": {"background": "#170f2e", "accent": "#a78bfa"},
    "web": {"background": "#0b1733", "accent": "#5b9dff"},
    "code": {"background": "#241022", "accent": "#ff7eb6"},
    "terminal": {"background": "#1c130a", "accent": "#f2a65a"},
    "api": {"background": "#07201f", "accent": "#2dd4bf"},
}
PHONE, WINDOW = (936, 74, 236, 372), (812, 88, 360, 358)  # x, y, width, height
SCREENS = {"chat": PHONE, "call": PHONE, "browser": WINDOW, "editor": WINDOW, "terminal": WINDOW, "api": WINDOW}
LINE, WRAP, CHAR = 18, 22, 7.3  # chat text: line height, characters per line, average character width
COLUMNS, MONO = 40, 7.83  # window text: characters per line, character width at 13px
GOOD, BAD = "#5ad19a", "#ff6b7a"
INK = {"bad": "#b3263a", "good": "#0f7a4a", None: "#4d5661"}  # tones on a light surface


def mix(first, second, amount):
    """Blend two hex colours. amount is the share of the second."""
    pairs = zip(*([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (first, second)))
    return "#" + "".join(f"{round(a + (b - a) * amount):02x}" for a, b in pairs)


def contrast(first, second):
    """WCAG contrast ratio, 1 to 21."""
    def light(color):
        parts = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        return sum(w * (p / 12.92 if p <= .03928 else ((p + .055) / 1.055) ** 2.4) for w, p in zip((.2126, .7152, .0722), parts))
    high, low = sorted((light(first), light(second)), reverse=True)
    return (high + .05) / (low + .05)


def palette(theme):
    """Every scenery colour, worked out from the accent and background. Without either, the original night city."""
    chosen = PRESETS.get(theme.get("preset"), {}).copy()
    chosen.update({k: v for k, v in theme.items() if k != "preset"})
    if "background" not in chosen:
        return {**DEFAULT, **chosen}
    back, accent = chosen["background"], chosen.get("accent", DEFAULT["accent"])
    dark = mix(back, "#000000", .5)
    grey = mix("#a3a8b4", accent, .25)
    return {
        "background": back, "accent": accent, "sky": mix(back, accent, .32), "building": mix(back, accent, .13), "window": mix(back, accent, .42),
        "ground": mix("#ffffff", accent, .1), "edge": mix("#d5d8e0", accent, .25), "pit_edge": grey,
        "code": (accent, grey, grey, mix(accent, "#ffffff", .4), mix(accent, back, .45)), "tag": mix(back, accent, .08), "panel": mix(back, "#000000", .35),
        "panel_shadow": dark, "panel_line": mix(back, accent, .45), "muted": mix("#ffffff", back, .38), "hint": mix("#ffffff", back, .3),
        "soft": mix("#ffffff", back, .18), "star": mix("#ffffff", accent, .35), "empty": mix(back, accent, .22),
        "on_accent": dark if contrast(dark, accent) >= 4.5 else "#ffffff", "accent_dark": mix(accent, "#000000", .5),
    }


def theme_problems(theme):
    problems = []
    if theme.get("preset") and theme["preset"] not in PRESETS:
        problems.append(f"theme: preset must be one of {sorted(PRESETS)}")
    for key in ("accent", "background"):
        if key in theme and not re.fullmatch(r"#[0-9a-fA-F]{6}", str(theme[key])):
            problems.append(f"theme: {key} must be six-digit hex")
    if not problems and contrast("#ffffff", palette(theme)["background"]) < 10:
        problems.append("theme: background is too light for the white title, choose a darker shade")
    return problems


def wrapped(text):
    return textwrap.wrap(text, COLUMNS - 2, break_on_hyphens=False)


def event_problem(kind, event, screen):
    """What is wrong with one event, or None."""
    text = event.get("text", "")
    if event.get("tone") not in (None, "good", "bad"):
        return "tone must be 'good' or 'bad'"
    if kind in ("chat", "call"):
        if event.get("typing") or kind == "chat" and event.get("read"):
            return None
        senders = ("customer" if kind == "chat" else "caller", "agent", "system")
        if event.get("from") not in senders or not text:
            return f"needs 'from' ({', '.join(senders)}) and 'text', or 'typing'" + (", or 'read'" if kind == "chat" else "")
        if len(textwrap.wrap(text, WRAP)) > (1 if event["from"] == "system" else 3) or max(map(len, text.split())) > WRAP:
            return f"too long for the screen: {text}"
    elif kind == "browser":
        if not event.get("row") or not event.get("status"):
            return "needs 'row' and 'status'"
        if len(event["row"]) > 22 or len(event["status"]) > 14:
            return f"row takes 22 characters and status 14: {event['row']} / {event['status']}"
    elif kind == "editor":
        if event.get("status"):
            return "status takes 36 characters" if len(event["status"]) > 36 else None
        if not isinstance(event.get("line"), int) or not 1 <= event["line"] <= len(screen.get("lines", [])) or not text:
            return "needs 'line' (a number from 'lines') and 'text', or 'status'"
        if len(text) > 36:
            return f"code takes 36 characters: {text}"
    elif kind == "terminal":
        line = event.get("command") or event.get("output") or event.get("note")
        if not line:
            return "needs 'command', 'output' or 'note'"
        if event.get("output") and not screen.get("recorded_from"):
            return "output needs screen.recorded_from, naming the run it was copied from. Use 'note' for your own words"
        if len(wrapped(line)) > 2:
            return f"takes more than two lines of {COLUMNS - 2} characters: {line}"
    elif kind == "api":
        if not event.get("request") and not event.get("response"):
            return "needs 'request' or 'response'"
        if event.get("request") and not re.fullmatch(r"[A-Z]{3,7} \S{1,30}", event["request"]):
            return f"request looks like 'POST /path', with a path of up to 30 characters: {event['request']}"
        if event.get("response") and (not re.fullmatch(r"\d{3}", str(event["response"])) or len(text) > 30):
            return "response is a three-digit status, with 'text' of up to 30 characters"
    return None


def screen_problems(story):
    screen = story.get("screen")
    if not screen:
        return []
    kind = screen.get("type")
    if kind not in SCREENS:
        return [f"screen: type must be one of {sorted(SCREENS)}"]
    problems = []
    most = 16 if SCREENS[kind] == PHONE else 24
    if not 1 <= len(screen.get("title", "")) <= most:
        problems.append(f"screen: title needs 1 to {most} characters")
    if kind == "browser" and not 1 <= len(screen.get("url", "")) <= 34:
        problems.append("screen: url needs 1 to 34 characters, such as example.com/orders")
    if kind == "editor" and (not 3 <= len(screen.get("lines", [])) <= 12 or max(map(len, screen["lines"])) > 36):
        problems.append("screen: lines needs 3 to 12 lines of code, each up to 36 characters")
    if SCREENS[kind] == WINDOW and len(story.get("finale", {}).get("cards", [])) > 4:
        problems.append("finale: use at most 4 cards beside a window screen")
    groups = [("screen.start", screen.get("start", []), 2)]
    for n, level in enumerate(story.get("levels", []), 1):
        steps = level.get("screen", {})
        groups += [(f"level {n}: screen.before", steps.get("before", []), 2), (f"level {n}: screen.after", steps.get("after", []), 3)]
    for where, events, limit in groups:
        if len(events) > limit:
            problems.append(f"{where}: use at most {limit} events")
        problems += [f"{where}: {wrong}" for wrong in (event_problem(kind, event, screen) for event in events) if wrong]
    if not any(events for _, events, _ in groups):
        problems.append("screen: add events, or nothing on it will change")
    if kind == "browser" and len({event.get("row") for _, events, _ in groups for event in events}) > 6:
        problems.append("screen: the page has room for 6 different rows")
    return problems


def box(x, y, w, h, fill, radius=0, extra=""):
    return f'<rect class="soft" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{radius}" fill="{fill}" {extra}/>'


def timed_events(story, holds):
    """Every screen event with its start. None means it is there from the beginning."""
    events = [(None, event) for event in story["screen"].get("start", [])]
    for level, hold in zip(story["levels"], holds):
        steps = level.get("screen", {})
        events += [(hold + .1 + k * .5, event) for k, event in enumerate(steps.get("before", []))]
        events += [(hold + 1.9 + k * .85, event) for k, event in enumerate(steps.get("after", []))]
    return events


def feed(entries, top, room, time):
    """A list that grows downwards and scrolls. entries: (start, end, height, gap, draw). One with an end gives its place to the next."""
    bottom, scrolls, placed = 8, [(0, 0)], []
    for start, end, tall, gap, draw in entries:
        placed.append((start, end, bottom, draw))
        scroll = max(bottom + tall + 8 - room, scrolls[-1][1])
        if scroll > scrolls[-1][1]:
            scrolls.append((start or 0, scroll))
        if end is None:
            bottom += tall + gap
    items = []
    for start, end, offset, draw in placed:
        if end is None:
            end = next((when for when, scroll in scrolls if scroll > offset), None)  # hidden once its top passes under the header
        content = draw(top + offset)
        items.append(content if start is None and end is None else time.show(content, start, end, .1))
    moves = [(0, (0, 0))] + [f for (_, old), (when, new) in zip(scrolls, scrolls[1:]) for f in ((when, (0, -old)), (when + .18, (0, -new)))]
    return time.wrap("".join(items), "transform", moves)


def versions(changes, draw, time):
    """One place on the screen whose content is replaced. changes: (start, value), in order."""
    out = []
    for k, (start, value) in enumerate(changes):
        end = changes[k + 1][0] if k + 1 < len(changes) else None
        content = draw(value)
        out.append(content if start is None and end is None else time.show(content, start, end, .06))
    return "".join(out)


def device(place, radius, bezel, accent, content):
    x, y, w, h = place
    rim = f'stroke="{mix(accent, "#ffffff", .25)}" stroke-width="2"'
    return ('<style>.soft{shape-rendering:geometricPrecision}.dot{animation:dot .9s ease-in-out infinite}@keyframes dot{50%{transform:translateY(-4px)}}'
            '.wave{transform-box:fill-box;transform-origin:center;animation:wave .7s ease-in-out infinite}@keyframes wave{50%{transform:scaleY(.3)}}</style>'
            f'<clipPath id="device"><rect x="{x + bezel}" y="{y + bezel}" width="{w - 2 * bezel}" height="{h - 2 * bezel}" rx="{radius - bezel}"/></clipPath>'
            f'<g data-cover="1">{box(x, y, w, h, "#050807", radius, rim)}<g clip-path="url(#device)">{content}</g></g>')


def clipped(x, y, w, h, content):
    return f'<clipPath id="feed"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#feed)">{content}</g>'


def phone(story, holds, time, theme, words):
    """chat: a messenger as the customer sees it. call: a voice call with a live transcript. The user is on the right, the agent on the left."""
    screen, accent, call = story["screen"], theme["accent"], story["screen"]["type"] == "call"
    x, y, w, h = PHONE
    bezel, head, foot = 7, 100 if call else 46, 44 if call else 36
    left, wide, top, room = x + bezel, w - 2 * bezel, y + bezel + head, h - 2 * bezel - head - foot
    header = mix(accent, "#000000", .72 if call else .62)
    paper = mix(theme["background"], "#000000", .25) if call else mix("#f1ece4", accent, .05)
    mine, events = mix("#ffffff", accent, .22), timed_events(story, holds)
    reads = [start or 0 for start, event in events if event.get("read")]

    def bubble(start, event, lines, tall):
        own = event["from"] != "agent"
        ticks = own and not call
        size = min(max(map(len, lines)) * CHAR + 20 + (22 if ticks else 0), wide - 26)
        bx = left + wide - 8 - size if own else left + 8

        def draw(top_y):
            content = box(bx, top_y, size, tall, mine if own else "#ffffff", 10)
            content += "".join(words(line, bx + 10, top_y + 20 + k * LINE, 14, "#14201c", 500) for k, line in enumerate(lines))
            if ticks:
                tick = lambda color: "".join(f'<path class="soft" d="M{bx + size - 23 + d} {top_y + tall - 11}l3 3 6-7" fill="none" stroke="{color}" stroke-width="1.6"/>' for d in (0, 5))
                seen = next((when for when in reads if when >= (start or 0)), None)
                content += time.show(tick("#7d8a86"), None, seen) + (time.show(tick("#1e9be0"), seen, None) if seen is not None else "")
            return content
        return draw

    def chip(event):
        ink, size = INK[event.get("tone")], len(event["text"]) * 6.6 + 22
        return lambda top_y: (box(left + (wide - size) / 2, top_y, size, 24, "#ffffff", 12, f'stroke="{ink}" stroke-opacity=".45"')
                              + words(event["text"], left + wide / 2, top_y + 16.5, 12, ink, 700, "middle"))

    def dots(top_y):
        return box(left + 8, top_y, 60, 32, "#ffffff", 10) + "".join(
            f'<circle class="dot" style="animation-delay:{k * .18:.2f}s" cx="{left + 26 + k * 12}" cy="{top_y + 16}" r="3.5" fill="#7b8590"/>' for k in range(3))

    entries = []
    for index, (start, event) in enumerate(events):
        if event.get("typing"):
            entries.append((start, events[index + 1][0] if index + 1 < len(events) else None, 32, 7, dots))
        elif event.get("from") == "system":
            entries.append((start, None, 24, 7, chip(event)))
        elif event.get("from"):
            lines = textwrap.wrap(event["text"], WRAP)
            entries.append((start, None, len(lines) * LINE + 14, 7, bubble(start, event, lines, len(lines) * LINE + 14)))

    name, base = screen["title"], y + h - bezel - foot
    note = "Example call" if call else "Example chat"
    content = (box(left, y, wide, h, paper) + box(left, y, wide, bezel + head, header) + f'<circle cx="{left + 28}" cy="{y + 30}" r="15" fill="{accent}"/>'
               + words(name[0].upper(), left + 28, y + 35.5, 16, theme["on_accent"], 800, "middle") + words(name, left + 52, y + 28, 15, "#ffffff", 700)
               + words(note, left + 52, y + 44, 12, mix("#ffffff", header, .18), 500) + clipped(left, top, wide, room, feed(entries, top, room, time)) + box(left, base, wide, foot + bezel, paper))
    if call:
        for second in range(int(time.total) + 1):
            content += time.show(words(f"{second // 60}:{second % 60:02d}", left + wide - 14, y + 84, 14, "#ffffff", 700, "end"), second or None, second + 1 if second < int(time.total) else None, .01)
        content += "".join(f'<rect class="soft wave" style="animation-delay:-{k * .37 % .7:.2f}s" x="{left + 16 + k * 8}" y="{y + 79 - size / 2}" width="4" height="{size}" rx="2" fill="{accent}"/>'
                           for k, size in enumerate((8, 16, 26, 14, 30, 22, 12, 28, 18, 32, 20, 10, 26, 16, 24, 12, 18, 8)))
        content += (f'<circle cx="{left + wide / 2}" cy="{base + 21}" r="17" fill="#d93a4a"/>'
                    f'<path class="soft" d="M{left + wide / 2 - 9} {base + 24}q9-8 18 0" fill="none" stroke="#ffffff" stroke-width="5" stroke-linecap="round"/>')
    else:
        content += (box(left + 8, base + 3, wide - 50, 27, "#ffffff", 13) + words("Message", left + 22, base + 21, 13, "#66716d", 500)
                    + f'<circle cx="{left + wide - 22}" cy="{base + 16.5}" r="14" fill="{accent}"/>'
                    f'<path class="soft" d="M{left + wide - 27} {base + 10}l13 6.5-13 6.5 2.5-6.5z" fill="{theme["on_accent"]}"/>')
    return device(PHONE, 26, bezel, accent, content)


def window(story, theme, words, content, note="Example"):
    """A desktop window around the content, with a title bar that says it is an example."""
    x, y, w, h = WINDOW
    bar = mix(theme["background"], theme["accent"], .2)
    lights = "".join(f'<circle cx="{x + 18 + k * 15}" cy="{y + 16}" r="4.5" fill="{color}"/>' for k, color in enumerate(("#ff6b61", "#f6be4f", "#61c554")))
    return device(WINDOW, 12, 2, theme["accent"], box(x, y, w, h, theme["panel"]) + content + box(x, y, w, 32, bar) + lights
                  + words(story["screen"]["title"], x + 68, y + 21, 13, "#ffffff", 700) + words(note, x + w - 14, y + 21, 12, mix("#ffffff", bar, .15), 500, "end"))


def badge(text, x, y, tone, words, anchor="end"):
    """A status pill on a light surface."""
    size = len(text) * 7 + 20
    left = x - size if anchor == "end" else x
    return box(left, y, size, 22, mix("#ffffff", INK[tone], .12), 11) + words(text, left + size / 2, y + 15.5, 12, INK[tone], 700, "middle")


def browser(story, holds, time, theme, words):
    """A page with a list. An event with a known row changes its status, a new one adds a row."""
    x, y, w, h = WINDOW
    rows = {}
    for start, event in timed_events(story, holds):
        rows.setdefault(event["row"], []).append((start, event))
    content = (box(x, y + 32, w, h, "#ffffff") + box(x, y + 32, w, 36, "#e9ebf0") + box(x + 12, y + 38, w - 24, 24, "#ffffff", 12) + words(story["screen"]["url"], x + 26, y + 54.5, 13, "#4d5661", 500)
               + box(x, y + 68, 6, h, theme["accent"]))
    for k, (name, changes) in enumerate(rows.items()):
        top = y + 82 + k * 44
        line = box(x + 20, top, w - 34, 36, mix("#ffffff", theme["accent"], .07), 7) + words(name, x + 34, top + 23, 14, "#1a2230", 600)
        line += versions([(start, event) for start, event in changes], lambda event: badge(event["status"], x + w - 24, top + 7, event.get("tone"), words), time)
        first = changes[0][0]
        content += line if first is None else time.show(line, first, None)
    return window(story, theme, words, content)


def editor(story, holds, time, theme, words):
    """Code whose lines are replaced, and a status bar."""
    x, y, w, h = WINDOW
    lines = {n: [(None, {"text": text})] for n, text in enumerate(story["screen"]["lines"], 1)}
    status = [(None, {"status": "Ready"})]
    for start, event in timed_events(story, holds):
        (status if event.get("status") else lines[event["line"]]).append((start, event))
    colors = {"good": GOOD, "bad": BAD, None: "#f3f4ff"}
    content = ""
    for n, changes in lines.items():
        top = y + 42 + (n - 1) * 23
        def draw(event):
            tone = event.get("tone")
            back = box(x, top, w, 23, mix(theme["panel"], colors[tone], .18)) + box(x, top, 4, 23, colors[tone]) if tone else ""
            return back + words(event["text"].replace(" ", "\u00a0"), x + 46, top + 16, 13, colors[tone], 500, mono=True)
        changes = [change for k, change in enumerate(changes) if k + 1 == len(changes) or changes[k + 1][0] is not None]
        content += versions(changes, draw, time) + words(str(n), x + 34, top + 16, 12, theme["muted"], 500, "end", mono=True)
    bar = lambda event: (box(x, y + h - 30, w, 30, mix(theme["panel"], colors[event.get("tone")], .16))
                         + words(event["status"], x + 16, y + h - 10, 13, colors[event.get("tone")], 700))
    status = [change for k, change in enumerate(status) if k + 1 == len(status) or status[k + 1][0] is not None]
    return window(story, theme, words, content + versions(status, bar, time))


def terminal(story, holds, time, theme, words):
    """Typed commands, output copied from a real run, and notes shown as comments."""
    x, y, w, h = WINDOW
    top, room, entries = y + 34, h - 38, []
    for start, event in timed_events(story, holds):
        command = event.get("command")
        text = command or event.get("output") or "# " + event["note"]
        tone = {"good": GOOD, "bad": BAD}.get(event.get("tone"), "#f3f4ff" if command else theme["muted"] if event.get("note") else theme["soft"])
        parts = wrapped(text)
        def draw(top_y, command=command, parts=parts, tone=tone, start=start):
            line, typing = "", start
            for k, part in enumerate(parts):
                line += words(part, x + (32 if command else 16), top_y + 16 + k * LINE, 13, tone, 600 if command else 500, mono=True)
                if command and start is not None:  # typed: a cover slides off each line
                    done = typing + len(part) * .015
                    line += time.wrap(box(x + 31, top_y + k * LINE, w, LINE + 3, theme["panel"]), "transform", [(typing, (0, 0)), (done, (len(part) * MONO + 2, 0))])
                    typing = done
            return line + (words("\u203a", x + 16, top_y + 16, 15, theme["accent"], 800, mono=True) if command else "")
        entries.append((start, None, len(parts) * LINE + 4, 3, draw))
    return window(story, theme, words, clipped(x, top, w, room, feed(entries, top, room, time)), "Recorded" if story["screen"].get("recorded_from") else "Example")


def api(story, holds, time, theme, words):
    """Requests, each followed by its response."""
    x, y, w, h = WINDOW
    top, room, entries = y + 34, h - 38, []
    for start, event in timed_events(story, holds):
        def draw(top_y, event=event):
            if event.get("request"):
                method, path = event["request"].split(" ", 1)
                size = len(method) * MONO + 14
                return (box(x + 14, top_y, size, 22, theme["accent"], 5) + words(method, x + 14 + size / 2, top_y + 15.5, 13, theme["on_accent"], 700, "middle", mono=True)
                        + words(path, x + 24 + size, top_y + 15.5, 13, "#f3f4ff", 600, mono=True))
            code = str(event["response"])
            tone = event.get("tone") or ("good" if code < "400" else "bad")
            return (words("\u21b3", x + 24, top_y + 16, 14, theme["muted"], 500) + badge(code, x + 44, top_y, tone, words, "start")
                    + words(event.get("text", ""), x + 96, top_y + 15.5, 13, theme["soft"], 500, mono=True))
        entries.append((start, None, 22, 6 if event.get("request") else 14, draw))
    return window(story, theme, words, clipped(x, top, w, room, feed(entries, top, room, time)))


def draw_screen(story, holds, time, theme, words):
    kinds = {"chat": phone, "call": phone, "browser": browser, "editor": editor, "terminal": terminal, "api": api}
    return kinds[story["screen"]["type"]](story, holds, time, theme, words)
