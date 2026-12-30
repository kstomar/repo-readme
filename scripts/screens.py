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
}
X, Y, WIDTH, HEIGHT = 936, 74, 236, 372  # the device
BEZEL, HEADER, INPUT = 7, 46, 36
LINE, WRAP, CHAR = 18, 22, 7.3  # chat text: line height, characters per line, average character width
SENDERS = {"customer", "agent", "system"}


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
    chosen = PRESETS.get(theme.get("preset"), {}) | {k: v for k, v in theme.items() if k != "preset"}
    if "background" not in chosen:
        return DEFAULT | chosen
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


def screen_problems(story):
    screen = story.get("screen")
    if not screen:
        return []
    problems = [] if screen.get("type") == "chat" else ["screen: type must be 'chat'"]
    if not 1 <= len(screen.get("title", "")) <= 16:
        problems.append("screen: title needs 1 to 16 characters")
    groups = [("screen.start", screen.get("start", []), 2)]
    for n, level in enumerate(story.get("levels", []), 1):
        steps = level.get("screen", {})
        groups += [(f"level {n}: screen.before", steps.get("before", []), 2), (f"level {n}: screen.after", steps.get("after", []), 3)]
    for where, events, most in groups:
        if len(events) > most:
            problems.append(f"{where}: use at most {most} events")
        for event in events:
            if event.get("typing") or event.get("read"):
                continue
            if event.get("from") not in SENDERS or not event.get("text"):
                problems.append(f"{where}: each event is a message with 'from' ({', '.join(sorted(SENDERS))}) and 'text', or 'typing', or 'read'")
            elif len(textwrap.wrap(event["text"], WRAP)) > (1 if event["from"] == "system" else 3) or max(map(len, event["text"].split())) > WRAP:
                problems.append(f"{where}: too long for the screen: {event['text']}")
    return problems


def box(x, y, w, h, fill, radius=0, extra=""):
    return f'<rect class="soft" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{radius}" fill="{fill}" {extra}/>'


def chat(story, holds, time, theme, words):
    """A phone seen by the customer: their messages on the right, the agent's on the left."""
    screen, accent = story["screen"], theme["accent"]
    left, wide, top = X + BEZEL, WIDTH - 2 * BEZEL, Y + BEZEL + HEADER
    room = HEIGHT - 2 * BEZEL - HEADER - INPUT
    header, paper, mine = mix(accent, "#000000", .62), mix("#f1ece4", accent, .05), mix("#ffffff", accent, .22)

    events = [(None, event) for event in screen.get("start", [])]
    for level, hold in zip(story["levels"], holds):
        steps = level.get("screen", {})
        events += [(hold + .1 + k * .5, event) for k, event in enumerate(steps.get("before", []))]
        events += [(hold + 1.9 + k * .85, event) for k, event in enumerate(steps.get("after", []))]

    # First pass: where each message sits in the conversation, and how far the list has scrolled at each moment.
    bottom, scrolls, placed = 8, [(0, 0)], []
    for index, (start, event) in enumerate(events):
        if event.get("read"):
            continue
        lines = [] if event.get("typing") else textwrap.wrap(event["text"], WRAP)
        tall = 24 if event.get("from") == "system" else max(len(lines), 1) * LINE + 14
        placed.append((index, start, event, lines, bottom, tall))
        scroll = max(bottom + tall + 8 - room, scrolls[-1][1])
        if scroll > scrolls[-1][1]:
            scrolls.append((start or 0, scroll))
        if not event.get("typing"):
            bottom += tall + 7

    reads = [start or 0 for start, event in events if event.get("read")]
    items = []
    for index, start, event, lines, offset, tall in placed:
        y = top + offset
        gone = next((when for when, scroll in scrolls if scroll > offset), None)  # hidden once its top passes under the header
        if event.get("typing"):
            gone = events[index + 1][0] if index + 1 < len(events) else gone
            dots = "".join(f'<circle class="dot" style="animation-delay:{k * .18:.2f}s" cx="{left + 26 + k * 12}" cy="{y + tall / 2}" r="3.5" fill="#7b8590"/>' for k in range(3))
            content = box(left + 8, y, 60, tall, "#ffffff", 10) + dots
        elif event["from"] == "system":
            ink = {"bad": "#b3263a", "good": "#0f7a4a"}.get(event.get("tone"), "#4d5661")
            size = len(event["text"]) * 6.6 + 22
            content = box(left + (wide - size) / 2, y, size, tall, "#ffffff", 12, f'stroke="{ink}" stroke-opacity=".45"') + words(event["text"], left + wide / 2, y + 16.5, 12, ink, 700, "middle")
        else:
            own = event["from"] == "customer"
            size = max(map(len, lines)) * CHAR + 20 + (22 if own else 0)
            size = min(size, wide - 26)
            x = left + wide - 8 - size if own else left + 8
            content = box(x, y, size, tall, mine if own else "#ffffff", 10)
            content += "".join(words(line, x + 10, y + 20 + k * LINE, 14, "#14201c", 500) for k, line in enumerate(lines))
            if own:
                tick = lambda color: "".join(f'<path class="soft" d="M{x + size - 23 + d} {y + tall - 11}l3 3 6-7" fill="none" stroke="{color}" stroke-width="1.6"/>' for d in (0, 5))
                seen = next((when for when in reads if when >= (start or 0)), None)
                content += time.show(tick("#7d8a86"), None, seen) + (time.show(tick("#1e9be0"), seen, None) if seen is not None else "")
        items.append(content if start is None and gone is None else time.show(content, start, gone, .1))
    moves = [(0, (0, 0))] + [f for (_, old), (when, new) in zip(scrolls, scrolls[1:]) for f in ((when, (0, -old)), (when + .18, (0, -new)))]
    messages = time.wrap("".join(items), "transform", moves)

    name, base = screen["title"], Y + HEIGHT - BEZEL - INPUT
    rim = f'stroke="{mix(accent, "#ffffff", .25)}" stroke-width="2"'
    return (
        '<style>.soft{shape-rendering:geometricPrecision}.dot{animation:dot .9s ease-in-out infinite}@keyframes dot{50%{transform:translateY(-4px)}}</style>'
        f'<clipPath id="device"><rect x="{left}" y="{Y + BEZEL}" width="{wide}" height="{HEIGHT - 2 * BEZEL}" rx="19"/></clipPath>'
        f'<clipPath id="messages"><rect x="{left}" y="{top}" width="{wide}" height="{room}"/></clipPath>'
        f'<g data-cover="1">{box(X, Y, WIDTH, HEIGHT, "#050807", 26, rim)}'
        f'<g clip-path="url(#device)">{box(left, Y, wide, HEIGHT, paper)}{box(left, Y, wide, BEZEL + HEADER, header)}'
        f'<circle cx="{left + 28}" cy="{Y + 30}" r="15" fill="{accent}"/>{words(name[0].upper(), left + 28, Y + 35.5, 16, theme["on_accent"], 800, "middle")}'
        f'{words(name, left + 52, Y + 28, 15, "#ffffff", 700)}{words("Example chat", left + 52, Y + 44, 12, mix("#ffffff", header, .18), 500)}'
        f'<g clip-path="url(#messages)">{messages}</g>'
        f'{box(left, base, wide, INPUT, paper)}{box(left + 8, base + 3, wide - 50, 27, "#ffffff", 13)}{words("Message", left + 22, base + 21, 13, "#66716d", 500)}'
        f'<circle cx="{left + wide - 22}" cy="{base + 16.5}" r="14" fill="{accent}"/><path class="soft" d="M{left + wide - 27} {base + 10}l13 6.5-13 6.5 2.5-6.5z" fill="{theme["on_accent"]}"/></g></g>')
