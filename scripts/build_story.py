#!/usr/bin/env python3
"""Build an animated pixel-art side-scroller from story.json. Each level is a real problem the project solves.

Usage: build_story.py story.json out.svg
"""
import argparse
import json
import random
import sys
from html import escape
from pathlib import Path

from screens import SCREENS, WINDOW, draw_screen, palette, screen_problems, theme_problems

W, H, LEVEL, EDGE, SPOT = 1200, 460, 640, 120, 540  # EDGE: where a level's step up starts. SPOT: where its obstacle stands.
WALK, HOLD, START, FINALE, GROUND, RISE = 1.7, 3.1, 1.7, 6.5, 362, 14
ROBOT_X, FOX_X, DRONE_X = 318, 226, 150
SANS = "ui-sans-serif,-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
GOOD, BAD, GOLD = "#5ad19a", "#ff6b7a", "#ffc83d"

COLORS = {
    "W": "#f3f4ff", "S": "#a9b0d6", "K": "#12162e", "E": "#7df0ff", "O": "#ffb454", "F": "#ff8a4c", "f": "#b9501f", "C": "#ffe9d6",
    "T": "#38c9b8", "t": "#1f8a80", "P": "#9a6bff", "p": "#5a35b0", "Y": "#ffe14d", "M": "#ff6fa8", "m": "#ffc2da", "R": "#ff5964",
    "r": "#a3263a", "B": "#66709f", "b": "#454d78", "G": "#7a84b8", "g": "#4c5588",
}
ROBOT = """
......OO......
......SS......
..WWWWWWWWWW..
.WWWWWWWWWWWW.
.WKKKKKKKKKKW.
.WKKEEKKEEKKW.
.WKKEEKKEEKKW.
.WKKKKKKKKKKW.
.WKKKOOOOKKKW.
.WWWWWWWWWWWS.
...SSSSSSSS...
.SWWWWOOWWWWS.
.SWWWWOOWWWWS.
..WWWWWWWWWW.."""
FOX = """
............F...F.
............FF.FF.
CC..........FFFFF.
CFF........FFFKFF.
FFFF.......FFFFFFK
.FFFF.FFFFFFFFCCC.
..FFFFFFFFFFFFCC..
...FFFFFFFFFFFC...
....FFFFFFFFFF...."""
DRONE = """
.....t.....
..TTTTTTT..
.TTKKKKKTT.
.TTKEKEKTT.
.TTKKKKKTT.
..TTTTTTT..
...t...t..."""
LEGS = {
    "robot": ("..SSS....SSS..\n..SSS....SSSS.", "....SSS.SSS...\n...SSS...SS..."),
    "fox": ("...ff.ff...ff.ff..\n..ff...ff.ff...ff.", ".....fff...fff....\n......ff...ff....."),
    "drone": ("SSSSS.SSSSS", "..SSS.SSS.."),
}
# Each trio fills the same zap, stomp and scan roles, in that order.
CREWS = {
    "robots": (ROBOT, FOX, DRONE),
    "astronauts": ("""
....WWWWWW....
..WWWWWWWWWW..
.WWKKKKKKKKWW.
.WKKEOOOOOOKW.
.WKEOOOOOOOKW.
.WKOOOOOOOOKW.
.WKKKKKKKKKKW.
..WWWWWWWWWW..
.SSBBBBBBBBSS.
BWWWWWWWWWWWWB
BWWWTTRRWWWWWB
BWWWWWWWWWWWWB
.SWSSSSSSSSWS.
..WWWWWWWWWW..""", """
.....SSSS.......
....SKEEKS......
....SKKKKS......
.....SSSS.......
.WWWWWWWWWWWWW..
.SSOSSSSSSSSOS..
..BBBBBBBBBB....
..KKK....KKK....
..KSK....KSK....""", """
.....Y.....
.....S.....
TTT.WWW.TTT
TET.WKW.TET
TTTSWKWSTTT
TET.WWW.TET
TTT..S..TTT"""),
    "woodland": ("""
....ff....ff....
...fCCffffCCf...
...fFCCCCCCFf...
..fFCCFCCFCCFf..
..fCCKKCCKKCCf..
..fCCKKCCKKCCf..
..fFCCCKKCCCFf..
...ffCCCCCCff...
....TTTTTTTT....
...fFTTCCTTFf...
..fFFCCCCCCFFf..
..fffCCCCCCfff..
....fCCCCCCf....
....ffffffff....""", """
.........WW..WW...
.........Wm..Wm...
.........Wm..Wm...
.........WW..WW...
....WWWWWWWWWWWW..
.W.WWWWWWWWWWKWWM.
.WWWWWWWWWWWWWWW..
..WWWWWWWWWWWW....
...SSSWWWWWSSS....""", """
.F.......F.
.FFF...FFF.
.FWWFFFWWF.
FFWKWCWKWFF
.FWWWYWWWF.
.FFCCCCCFF.
...FFfFF..."""),
}
GAITS = {
    "robots": LEGS,
    "astronauts": {
        "robot": ("..SSS....SSS..\n.WWWW....WWWW.", "....SSS.SSS...\n...WWWW.WWWW.."),
        "fox": ("..KKK....KKK....\n...K......K.....", "..KSK....KSK....\n...K......K....."),
        "drone": (".....S.....", ".....S....."),
    },
    "woodland": {
        "robot": ("....fff..fff....\n...ffff..ffff...", ".....ffffff.....\n.....fff.fff...."),
        "fox": ("...WWW......WW....\n..WWWW......WWW...", ".....WWW..WW......\n......WW..WWW....."),
        "drone": ("FF.......FF", "..........."),
    },
}
STYLES = ("pixel", "space", "circuit")
SPEEDS = {"slow": 1.25, "normal": 1, "fast": .75}

ENEMIES = {
    "impostor": (5, """
....pppp....
...pppppp...
.pppppppppp.
..PPPPPPPP..
.PKKKKKKKKP.
.PKYYKKYYKP.
.PKKYKKYKKP.
.PPPPPPPPPP.
PPPPPPPPPPPP
PPpPPPPPPpPP
PP.PPPPPP.PP
...pp..pp..."""),
    "slime": (5, """
....MMMMMM....
..MMMMMMMMMM..
.MmmMMMMMMMMM.
.MMKKMMMMKKMM.
MMMKKMMMMKKMMM
MMMMMMMMMMMMMM
MMMMKKKKKKMMMM
MMMMMMMMMMMMMM
.MMMMMMMMMMMM."""),
    "bug": (5, """
..r........r..
...r......r...
....rrrrrr....
..RRRRrrRRRR..
.RRYRRrrRRYRR.
.RRRRRrrRRRRR.
rRRKRRrrRRKRRr
.RRRRRrrRRRRR.
r.RRRRrrRRRR.r
..r..r..r..r.."""),
    "storm": (6, """
......BBBBBB........
....BBBBBBBBBB.BBB..
..BBBBBBBBBBBBBBBBB.
.BBBBBBBBBBBBBBBBBBB
BBBYYYBBBBBBYYYBBBBB
BBBBYYBBBBBBYYBBBBBB
BBBBBBBBBBBBBBBBBBB.
.bBBBKKKKKKKKBBBBb..
..bbBBBBBBBBBBbbb...
....bb..bb..bb......
....Y....Y..Y......."""),
}
ACTIONS = {"zap", "stomp", "scan"}
OBSTACLES = set(ENEMIES) | {"gap", "gate"}
FONT = {k: [int(v[i:i + 2], 16) for i in range(0, 10, 2)] for k, v in {
    "A": "0E111F1111", "B": "1E111E111E", "C": "0F1010100F", "D": "1E1111111E", "E": "1F101E101F", "F": "1F101E1010", "G": "0F1013110F",
    "H": "11111F1111", "I": "0E0404040E", "J": "070202120C", "K": "11121C1211", "L": "101010101F", "M": "111B151111", "N": "1119151311",
    "O": "0E1111110E", "P": "1E111E1010", "Q": "0E1115120D", "R": "1E111E1211", "S": "0F100E011E", "T": "1F04040404", "U": "111111110E",
    "V": "1111110A04", "W": "1111151B11", "X": "110A040A11", "Y": "110A040404", "Z": "1F0204081F", "0": "0E1315190E", "1": "040C04040E",
    "2": "1E010E101F", "3": "1E010E011E", "4": "12121F0202", "5": "1F101E011E", "6": "0E101E110E", "7": "1F01020404", "8": "0E110E110E",
    "9": "0E110F010E", "!": "0404040004", ".": "0000000004", "-": "00000E0000", "/": "0102040810", ":": "0004000400", "?": "0E11060004",
    "+": "00040E0400", "#": "0A1F0A1F0A", "'": "0404000000", ",": "0000000408", "&": "0C120C120D", "%": "1902040813",
}.items()}


def sprite(art, size):
    """Pixel art to one path per colour. Origin is bottom centre."""
    rows = art.strip("\n").split("\n")
    width, height, paths = max(map(len, rows)), len(rows), {}
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            end = x
            while end < len(row) and row[end] == row[x]:
                end += 1
            if row[x] != ".":
                paths.setdefault(row[x], []).append(f"M{(x - width / 2) * size:g} {(y - height) * size}h{(end - x) * size}v{size}h-{(end - x) * size}z")
            x = end
    return "".join(f'<path d="{"".join(d)}" fill="{COLORS[c]}"/>' for c, d in paths.items())


def pixel(text, x, y, size, color, anchor="start"):
    """Text in a 5x5 pixel font. y is the top."""
    text = text.upper()
    width = len(text) * 6 * size - size
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    d = "".join(f"M{x + (i * 6 + bit) * size:g} {y + row * size:g}h{size}v{size}h-{size}z"
                for i, char in enumerate(text) for row, bits in enumerate(FONT.get(char, [0] * 5)) for bit in range(5) if bits >> (4 - bit) & 1)
    return f'<path class="px" data-t="{escape(text, quote=True)}" d="{d}" fill="{color}"/>'


def words(text, x, y, size, color, weight=700, anchor="start", mono=False):
    return (f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}"'
            f'{" class=" + chr(34) + "mono" + chr(34) if mono else ""}>{escape(text)}</text>')


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" fill="{fill}" {extra}/>'


class Timeline:
    """Collects CSS keyframes. With animation off, every element rests as it looks at time `still`."""

    def __init__(self, total, still, duration_scale=1):
        self.duration = total * duration_scale
        self.total, self.still, self.css = total, still, []

    def wrap(self, content, prop, frames, ease="linear"):
        frames = sorted(frames, key=lambda f: f[0])
        name = f"k{len(self.css)}"
        value = lambda v: f"translate({v[0]:g}px,{v[1]:g}px)" if isinstance(v, tuple) else v
        steps = [(0, frames[0][1]), *frames, (self.total, frames[-1][1])]
        body = "".join(f"{min(max(t / self.total * 100, 0), 100):.3f}%{{{prop}:{value(v)}}}" for t, v in steps)
        rest = [v for t, v in steps if t <= self.still][-1]
        self.css.append(f"@keyframes {name}{{{body}}}.{name}{{{prop}:{value(rest)};animation:{name} {self.duration:g}s {ease} infinite}}")
        return f'<g class="{name}">{content}</g>'

    def show(self, content, start, end, fade=.12):
        """Visible from start to end. None means from the beginning or until the end."""
        frames = [(0, 1)] if start is None else [(start, 0), (start + fade, 1)]
        return self.wrap(content, "opacity", frames + ([] if end is None else [(end, 1), (end + fade, 0)]))

    def pop(self, content, x, y, start, end=None):
        """Pop in with a small overshoot, scaling around (x, y)."""
        frames = [(start, "scale(0)"), (start + .16, "scale(1.15)"), (start + .26, "scale(1)")]
        if end is not None:
            frames += [(end, "scale(1)"), (end + .14, "scale(0)")]
        return f'<g transform="translate({x:g} {y:g})">{self.wrap(f"<g transform={chr(34)}translate({-x:g} {-y:g}){chr(34)}>{content}</g>", "transform", frames)}</g>'


def validate(story):
    needs = ("name", "hint", "obstacle", "problem", "move", "fix", "source", "status") + (() if story.get("screen") else ("panel",))
    problems = theme_problems(story.get("theme", {})) + screen_problems(story)
    for key, choices in (("style", STYLES), ("characters", CREWS), ("speed", SPEEDS)):
        if key in story and (not isinstance(story[key], str) or story[key] not in choices):
            problems.append(f"{key}: choose one of {', '.join(choices)}")
    problems += [f"missing '{k}'" for k in ("title", "tagline", "alt", "score", "levels", "finale") if not story.get(k)]
    problems += [f"score: missing '{k}'" for k in ("label", "start") if not story.get("score", {}).get(k)]
    if not 2 <= len(story.get("levels", [])) <= 6:
        problems.append("use 2 to 6 levels")
    for n, level in enumerate(story.get("levels", []), 1):
        problems += [f"level {n}: missing '{k}'" for k in needs if not level.get(k)]
        if level.get("obstacle") not in OBSTACLES:
            problems.append(f"level {n}: obstacle must be one of {sorted(OBSTACLES)}")
        if level.get("obstacle") in ENEMIES and level.get("action") not in ACTIONS:
            problems.append(f"level {n}: action must be one of {sorted(ACTIONS)}")
        problems += [f"level {n}: panel needs '{k}'" for k in ("title", "before", "after") if "panel" in needs and not level.get("panel", {}).get(k)]
    if not 2 <= len(story.get("finale", {}).get("cards", [])) <= 6:
        problems.append("finale: use 2 to 6 cards")
    if problems:
        sys.exit("story.json problems:\n  " + "\n  ".join(problems))


def backdrop(style, theme, dice, width, time):
    accent, trace = theme["accent"], theme["window"]
    if style == "space":
        planets = []
        for i, x in enumerate(range(180, int(width), 360)):
            y, radius = (179, 34) if i % 2 == 0 else (212, 55)
            ring = f'<ellipse rx="{radius * 1.55}" ry="{radius * .25}" fill="none" stroke="{accent}" stroke-width="3"/>'
            planet = (f'<circle r="{radius}" fill="{trace}"/>'
                      f'<circle cx="{-radius * .2}" cy="{-radius * .2}" r="{radius * .72}" fill="{theme["building"]}"/>')
            planets.append(f'<g transform="translate({x} {y}) rotate(-22)" opacity=".65">{planet}{ring}</g>')
        for i in range(8):
            start = i * time.total / 8
            x = dice.randrange(250, int(width))
            trail = f'<path d="M0 0l86 -35 -83 39Z" fill="{theme["star"]}"/>'
            planets.append(time.wrap(trail, "transform", [(start, (x, -10)), (start + 1.5, (x - 1200, 490))]))
        return "".join(planets)
    if style == "circuit":
        tracks = []
        for x in range(-24, int(width), 192):
            for row in range(4):
                y = 152 + row * 46
                bend = 1 if row % 2 else -1
                points = [(x, y), (x + 52, y), (x + 92, y + 20 * bend), (x + 160, y + 20 * bend)]
                path = " ".join(f"{a},{b}" for a, b in points)
                tracks.append(f'<polyline points="{path}" stroke="{trace}" stroke-width="3" fill="none"/>')
                for a, b in (points[0], points[-1]):
                    tracks.append(f'<circle cx="{a}" cy="{b}" r="5" stroke="{trace}" stroke-width="3" fill="{theme["background"]}"/>')
                if row == (x // 192) % 4:
                    pulse = rect(-3, -3, 6, 6, accent)
                    frames = [(time.total * (cycle + j / 3) / 8, point)
                              for cycle in range(8) for j, point in enumerate(points if cycle % 2 == 0 else points[::-1])]
                    tracks.append(time.wrap(pulse, "transform", frames))
        return "".join(tracks)

    towers, x = [], -20
    while x < width:
        wide, high = dice.choice((54, 70, 92)), dice.randint(60, 170)
        towers.append(rect(x, GROUND - high, wide, H, theme["building"]))
        towers += [rect(wx, wy, 6, 6, dice.choice((theme["window"], theme["window"], GOLD)), 'fill-opacity=".55"') for wx in range(x + 10, x + wide - 10, 16)
                   for wy in range(GROUND - high + 12, GROUND, 20) if dice.random() < .42]
        x += wide + dice.choice((6, 18, 40))

    return "".join(towers)


def build(story):
    validate(story)
    theme, screen = palette(story.get("theme", {})), story.get("screen")
    accent, levels, n = theme["accent"], story["levels"], len(story["levels"])
    place = SCREENS[screen["type"]] if screen else None  # where the device stands
    behind = place[0] + place[2] / 2 if screen else 0
    dice = random.Random(story["title"])
    holds = [START + i * (WALK + HOLD) for i in range(n)]
    last_walk = WALK * (LEVEL + 180) / LEVEL
    done = holds[-1] + HOLD + last_walk  # everyone is on the podium
    total = done + FINALE
    style = story.get("style", "pixel")
    characters = story.get("characters", "robots")
    time = Timeline(total, done + 3.4, SPEEDS[story.get("speed", "normal")])
    ground = [GROUND - i * RISE for i in range(n + 1)]
    walks = [(0, START - .1)] + [(h + HOLD, h + HOLD + WALK) for h in holds[:-1]] + [(holds[-1] + HOLD, done)]
    podium = n * LEVEL + 330

    def passes(world_x, screen_x):
        """When something at world_x reaches screen_x, while walking."""
        cam = world_x - screen_x
        i = min(max(int(cam // LEVEL), 0), n - 1)
        return holds[i] + HOLD + (cam - i * LEVEL) / LEVEL * WALK

    world, hud = [], []

    # Ground: code lines on a raised block per level, tagged with the file that solves the problem.
    for i in range(n + 1):
        left, right = (-60 if i == 0 else i * LEVEL + EDGE), ((i + 1) * LEVEL + EDGE if i < n else (n + 2) * LEVEL + 400)
        top = ground[i]
        world.append(rect(left, top, right - left, H - top, theme["ground"]) + rect(left, top, right - left, 5, "#ffffff") + rect(left, top, 4, H - top, theme["edge"]))
        for row in range((H - top - 34) // 19):
            y, x = top + 40 + row * 19, left + 22
            while x < right - 40:
                indent, bars = dice.choice((0, 14, 28)), x + 24
                world.append(rect(x, y, 10, 5, theme["edge"]))
                for _ in range(dice.randint(1, 3)):
                    length = dice.choice((22, 34, 48, 62))
                    if bars + indent + length < min(x + 196, right - 14):
                        world.append(rect(bars + indent, y, length, 5, dice.choice(theme["code"])))
                    bars += length + 7
                x += 204
        if i < n:
            tag = f"{i + 1}  {levels[i]['source']}"
            world.append(rect(left + (76 if i == 0 else 14), top + 12, len(tag) * 7.9 + 20, 20, theme["tag"])
                         + words(tag, left + (86 if i == 0 else 24), top + 26, 13, "#f3f4ff", 600, mono=True))

    for i, level in enumerate(levels):
        base, top, h, kind = i * LEVEL, ground[i], holds[i], level["obstacle"]
        hits = [h + .95, h + 1.35, h + 1.75]
        win, x = hits[-1], base + SPOT

        # Panel in the background that turns from broken to fixed.
        px, py, panel = base + 652, 146, level.get("panel")
        def card(color, line, border):
            return (rect(px, py, 244, 78, theme["panel"], f'stroke="{border}" stroke-width="2"') + words(panel["title"], px + 14, py + 24, 13, theme["muted"], 500, mono=True)
                    + words(line, px + 14, py + 54, 15, color, 600, mono=True))
        if not screen:
            world.append(time.show(card(BAD, panel["before"], "#6b2f48"), None, win) + time.show(card(GOOD, panel["after"], GOOD), win, h + HOLD + WALK * .72))  # gone before the drone flies over it

        mark = len(world)
        label = pixel(level["problem"], x, 0, 2, BAD, "middle")
        health = "".join(time.show(rect(x - 34 + k * 24, -14, 20, 6, BAD), None, hits[k], .05) for k in range(3))
        if kind in ENEMIES:
            size, art = ENEMIES[kind]
            tall = len(art.strip("\n").split("\n")) * size + (34 if kind == "storm" else 0)
            body = sprite(art, size)
            twins = [(-38, 0), (38, .3)] if level.get("count", 1) == 2 else [(0, 0)]
            foes = "".join(f'<g transform="translate({dx} 0)"><g class="idle" style="animation-delay:-{delay}s">{body}</g></g>' for dx, delay in twins)
            shake = [(0, (0, 0))] + [f for hit in hits for f in ((hit, (0, 0)), (hit + .05, (9, 0)), (hit + .12, (-6, 0)), (hit + .2, (0, 0)))]
            flash = [(0, "brightness(1)")] + [f for hit in hits for f in ((hit - .01, "brightness(1)"), (hit + .03, "brightness(2.4)"), (hit + .16, "brightness(1)"))]
            foes = time.wrap(time.wrap(foes, "transform", shake), "filter", flash)
            lift = 34 if kind == "storm" else 0
            world.append(time.show(f'<g transform="translate({x} {top - lift})">{foes}</g><g transform="translate(0 {top - tall - 20})">{label}{health}</g>', None, win, .08))
            colors = {"impostor": "PpY", "slime": "MmM", "bug": "RrY", "storm": "BbY"}[kind]
            for k in range(14):
                dx, dy = dice.randint(-95, 95), dice.randint(-85, 25)
                bit = rect(x - 5, top - 38 - lift, 10, 10, COLORS[colors[k % 3]])
                world.append(time.show(time.wrap(bit, "transform", [(win, (0, 0)), (win + .55, (dx, dy))], "ease-out"), win, win + .4, .1))
        elif kind == "gap":
            pit = base + 470
            world.append(rect(pit, top, 125, H - top, "#070915") + rect(pit, top, 5, H - top, theme["pit_edge"]))
            for k in range(5):
                land = h + .75 + k * .25
                tile = rect(pit + k * 25, top, 25, 18, accent, f'stroke="{theme["accent_dark"]}" stroke-width="2"') + rect(pit + 9 + k * 25, top + 6, 7, 6, "#fff3d6")
                world.append(time.show(time.wrap(tile, "transform", [(0, (0, -150)), (land - .28, (0, -150)), (land, (0, 0)), (land + .07, (0, -6)), (land + .13, (0, 0))]), land - .28, None, .05))
            world.append(time.show(f'<g transform="translate(0 {top - 54})">{label}</g>', None, win))
        else:
            bars = "".join(rect(x - 27 + k * 14, top - 92, 7, 92, "#aab2e0") for k in range(4)) + rect(x - 32, top - 56, 60, 7, "#7c86bb")
            frame = rect(x - 44, top - 112, 12, 112, COLORS["G"]) + rect(x + 28, top - 112, 12, 112, COLORS["G"]) + rect(x - 44, top - 122, 84, 14, COLORS["g"])
            lamp = lambda c: rect(x - 9, top - 120, 14, 10, c)
            world.append(f'<g clip-path="url(#gate{i})">{time.wrap(bars, "transform", [(0, (0, 0)), (win, (0, 0)), (win + .45, (0, -96))])}</g>'
                         f'<clipPath id="gate{i}"><rect x="{x - 60}" y="{top - 112}" width="120" height="112"/></clipPath>{frame}')
            world.append(time.show(lamp(BAD), None, win) + time.show(lamp(GOOD), win, None) + time.show(f'<g transform="translate(0 {top - 142})">{label}</g>', None, win))

        if screen and i:  # appears while hidden behind the device, so no cut-off piece shows beside it
            world[mark:] = [time.show("".join(world[mark:]), passes(x, behind), None)]

        # Attack effects
        action = level.get("action")
        if kind in ENEMIES and action == "zap":
            aim = top - (72 if kind == "storm" else 34)
            for hit in hits:
                bolt = rect(-16, -4, 26, 8, accent) + rect(4, -7, 12, 14, "#fff3d6")
                world.append(time.show(time.wrap(bolt, "transform", [(hit - .3, (base + ROBOT_X + 36, top - 30)), (hit, (x - 24, aim))]), hit - .3, hit, .03))
        if kind in ENEMIES and action == "scan" or kind == "gate":
            beam = f'<path d="M{x - 8} {top - 134}h16l44 134h-104z" fill="{COLORS["E"]}" fill-opacity=".32"/>'
            world.append(time.show(f'<g class="flicker">{beam}</g>', h + .8, win, .08))

        tw = max(len(level["fix"]) * 8.6, len(level["source"]) * 7.4) + 48
        toast = (rect(x - tw / 2, top - 74, tw, 50, theme["panel"], f'stroke="{GOOD}" stroke-width="2"') + rect(x - tw / 2 + 12, top - 55, 11, 11, GOOD)
                 + words(level["fix"], x - tw / 2 + 32, top - 53, 15, "#ffffff") + words(level["source"], x - tw / 2 + 32, top - 35, 12, theme["muted"], 500, mono=True))
        world.append(time.pop(toast, x, top - 40, win + .3, h + HOLD + .25))

        for k in range(3):  # collectable data
            cx, cy = base + 700 + k * 46, top - 58 - (12 if k == 1 else 0)
            got = passes(cx, ROBOT_X + 22)
            coin = f'<g class="idle" style="animation-delay:-{k * .2}s">{rect(cx - 7, cy - 9, 14, 18, GOLD)}{rect(cx - 3, cy - 5, 5, 10, "#a86f00")}</g>'
            world.append(time.show(time.wrap(coin, "transform", [(got, (0, 0)), (got + .2, (0, -34))]), None, got, .2))

        # Heads-up display for this level
        banner = (rect(506, 22, 392, 56, theme["panel"], f'stroke="{accent}" stroke-width="2"') + pixel(f"LEVEL {i + 1}", 522, 32, 2, accent)
                  + words(level["name"], 522, 66, 20, "#ffffff", 800) + words(level["hint"], 884, 65, 13, theme["hint"], 500, "end"))
        hud.append(time.wrap(banner, "transform", [(0, (0, -100)), (h - .55, (0, -100)), (h - .3, (0, 6)), (h - .2, (0, 0)), (h + 1.9, (0, 0)), (h + 2.15, (0, -100))]))
        move = level["move"]
        mw = len(move) * 12 + 24
        hud.append(time.pop(rect(ROBOT_X - mw / 2, top - 122, mw, 26, accent) + pixel(move, ROBOT_X, top - 114, 2, theme["on_accent"], "middle"), ROBOT_X, top - 96, h + .35, h + 1.6))

    # Podium, flag, confetti and what the user ends up with
    top = ground[n]
    world.append(rect(podium, top - 24, 380, 24, GOLD) + rect(podium, top - 24, 380, 5, "#ffe49a") + rect(podium, top - 5, 380, 5, "#c98f12"))
    sign = pixel(story["finale"].get("label", "Done"), podium + 190, top - 17, 2, "#5b3d00", "middle")
    world.append(time.show(sign, passes(podium + 190, behind), None) if screen else sign)
    pole = podium + 330
    world.append(rect(pole, top - 134, 5, 110, "#dfe3ff"))
    world.append(time.wrap(f'<g class="flag">{rect(pole + 5, top - 132, 44, 28, GOOD)}{rect(pole + 5, top - 111, 44, 7, "#3aa677")}</g>', "transform",
                           [(0, (0, 78)), (done, (0, 78)), (done + .7, (0, 0))]))
    for k in range(34):
        x, delay = podium + dice.randint(-60, 400), dice.uniform(0, 3.2)
        bit = rect(x, top - 168, 7, 7, dice.choice((GOLD, GOOD, "#6c8cff", "#ff6fa8", COLORS["E"])))
        world.append("<g class='confetti'>" + time.show(time.wrap(bit, "transform", [(done + .3 + delay, (0, 0)), (done + 2.2 + delay, (dice.randint(-40, 40), 144))]), done + .3 + delay, done + 2.0 + delay) + "</g>")
    cards = story["finale"]["cards"]
    for k, item in enumerate(cards):
        cx, cy = (592, 92 + k * 52) if place == WINDOW else (538 + k % 2 * 196, 118 + k // 2 * 56) if screen else (580 + k % 3 * 200, (142 if len(cards) > 3 else 170) + k // 3 * 58)
        content = (rect(cx, cy, 188, 48, "#ffffff") + rect(cx, cy, 5, 48, (GOOD, "#6c8cff", accent, "#ff6fa8", "#38c9b8", "#9a6bff")[k])
                   + words(item["title"], cx + 18, cy + 21, 14, "#12162e", 800) + words(item["sub"], cx + 18, cy + 38, 12, "#5a628f", 500))
        hud.append(time.pop(content, cx + 94, cy + 24, done + .9 + k * .28))

    # Crew. Each member hops up every step it reaches, and one of them does the work on each level.
    def member(name, art, size, screen_x, hover=0):
        offset = 2 * size if name != "drone" else 0
        feet = [sprite(legs, size) for legs in GAITS[characters][name]]
        shift = f"translate(0 {-len(art.strip(chr(10)).split(chr(10))) * size})"
        legs = f'<g transform="{shift}">{{}}</g>' if name == "drone" else "{}"
        running = f'<g class="f1">{legs.format(feet[0])}</g><g class="f2">{legs.format(feet[1])}</g>'
        stand = running if name == "drone" else feet[0]
        stops = [(0, 1)] + [f for a, b in walks for f in ((a, 1), (b, 1), (b + .01, 0))] + [(a - .01, 0) for a, _ in walks[1:]]
        figure = time.wrap(running, "opacity", stops) + time.wrap(stand, "opacity", [(t, 1 - v) for t, v in stops]) if name != "drone" else running
        figure += f'<g transform="translate(0 {-offset})">{sprite(art, size)}</g>'
        figure = f'<g class="{"hover" if hover else "bounce"}">{figure}</g>'

        acts = [(0, (0, 0))]
        for level, h in zip(levels, holds):
            hits, enemy = [h + .95, h + 1.35, h + 1.75], level["obstacle"] in ENEMIES
            reach = SPOT - screen_x
            if name == "fox" and enemy and level.get("action") == "stomp":
                acts += [(h + .5, (0, 0)), (h + .74, (reach * .5, -128)), (hits[0], (reach, -44)), (hits[0] + .2, (reach, -104)), (hits[1], (reach, -44)),
                         (hits[1] + .2, (reach, -104)), (hits[2], (reach, -30)), (hits[2] + .12, (reach, -70)), (h + 2.2, (reach * .5, -128)), (h + 2.5, (0, 0))]
            elif name == "drone" and (level["obstacle"] == "gate" or enemy and level.get("action") == "scan"):
                acts += [(h + .3, (0, 0)), (h + .8, (reach, -38)), (hits[2], (reach, -38)), (h + 2.4, (0, 0))]
            elif name == "robot" and enemy and level.get("action") == "zap":
                acts += [f for hit in hits for f in ((hit - .36, (0, 0)), (hit - .28, (-9, 0)), (hit - .12, (0, 0)))]
            if name != "drone":
                cheer = h + 2.55 + (0 if name == "robot" else .06)
                acts += [(cheer, (0, 0)), (cheer + .14, (0, -20)), (cheer + .3, (0, 0))]
        for k in range(7):
            acts += [(done + .5 + k * .75 + screen_x / 900, (0, 0)), (done + .7 + k * .75 + screen_x / 900, (0, -26)), (done + .9 + k * .75 + screen_x / 900, (0, 0))]
        figure = time.wrap(figure, "transform", acts)

        steps = [(0, (0, 0))]
        edges = [(k * LEVEL + EDGE, ground[k - 1], ground[k]) for k in range(1, n + 1)] + [(podium, ground[n], ground[n] - 24)]
        for edge, old, new in edges:
            t = passes(edge, screen_x + 22)
            steps += [(t - .2, (0, old - GROUND)), (t - .04, (0, new - GROUND - 26)), (t + .13, (0, new - GROUND))]
        figure = time.wrap(figure, "transform", steps)
        return f'<g transform="translate({screen_x} {GROUND - hover})">{figure}</g>'

    lead, runner, flyer = CREWS[characters]
    crew = member("drone", flyer, 4, DRONE_X, 96) + member("fox", runner, 4, FOX_X) + member("robot", lead, 4, ROBOT_X)
    crew = time.wrap(crew, "transform", [(0, (-400, 0)), (START - .1, (0, 0))])

    camera = [(0, (0, 0))] + [f for i in range(n) for f in ((holds[i], (-i * LEVEL, 0)), (holds[i] + HOLD, (-i * LEVEL, 0)))] + [(done, (-(n * LEVEL + 180), 0))]
    far = [(t, (x * .22, 0)) for t, (x, _) in camera]
    sky = "".join(f'<rect class="star" style="animation-delay:-{dice.uniform(0, 4):.1f}s" x="{dice.randint(0, W)}" y="{dice.randint(0, 270)}" width="{s}" height="{s}" fill="{theme["star"]}"/>'
                  for s in (dice.choice((2, 2, 3)) for _ in range(60)))
    scenery = backdrop(style, theme, dice, W + (n + 1) * LEVEL * .22 + 60, time)
    if style == "circuit":
        sky = ""

    # Scoreboard
    score = story["score"]
    states = [(None, score["start"], BAD)] + [(holds[i] + 1.75, level["status"], GOOD if i == n - 1 else "#ffffff") for i, level in enumerate(levels)]
    if screen:  # a slim strip above the device
        frame, label_y, status_y, status_size, bar_x, bar_y, bar_w, bar_gap = (936, 14, 236, 50), 23, 54, 16, 1078, 44, 82, 4
    else:
        frame, label_y, status_y, status_size, bar_x, bar_y, bar_w, bar_gap = (930, 22, 242, 100), 35, 82, 28, 946, 98, 210, 6
        hud.append(rect(934, 26, 242, 100, theme["panel_shadow"]))
    hud.append(rect(*frame, theme["panel"], f'stroke="{theme["panel_line"]}" stroke-width="2"') + pixel(score["label"], frame[0] + 16, label_y, 2, theme["muted"]))
    for k, (start, text, color) in enumerate(states):
        end = states[k + 1][0] if k + 1 < len(states) else None
        hud.append(time.show(words(text, frame[0] + 16, status_y, status_size, color, 800), start, end, .06))
    gap = (bar_w - bar_gap * (n - 1)) / n
    for i in range(n):
        bar = bar_x + i * (gap + bar_gap)
        hud.append(rect(bar, bar_y, gap, 10, theme["empty"]) + time.show(rect(bar, bar_y, gap, 10, GOOD), holds[i] + 1.75, None))
    device = draw_screen(story, holds, time, theme, words) if screen else ""

    title = (pixel(story.get("eyebrow", ""), 42, 34, 2, accent) + words(story["title"], 40, 86, 42, "#ffffff", 800)
             + words(story["tagline"], 42, 114, 17, theme["soft"], 600))
    curtain = time.wrap(rect(0, 0, W, H, theme["background"]), "opacity", [(0, 1), (.35, 0), (total - .4, 0), (total, 1)])
    # Every animation has to exist before the stylesheet is written below.
    scenery, world = time.wrap(scenery, "transform", far), time.wrap("".join(world), "transform", camera)
    alt = escape(story["alt"], quote=True)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{alt}"><title>{alt}</title>
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{theme["background"]}"/><stop offset="1" stop-color="{theme["sky"]}"/></linearGradient>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="14"/></clipPath><style>
rect,path{{shape-rendering:crispEdges}}text{{font-family:{SANS}}}.mono{{font-family:{MONO}}}
.star{{animation:twinkle 4s ease-in-out infinite}}@keyframes twinkle{{50%{{opacity:.25}}}}
.idle{{animation:idle .9s steps(2) infinite}}@keyframes idle{{50%{{transform:translateY(-6px)}}}}
.hover{{animation:hover 1.4s ease-in-out infinite}}@keyframes hover{{50%{{transform:translateY(-9px)}}}}
.bounce{{animation:bounce .32s steps(2) infinite}}@keyframes bounce{{50%{{transform:translateY(-3px)}}}}
.f1{{animation:f1 .32s steps(1) infinite}}@keyframes f1{{50%{{opacity:0}}}}
.f2{{opacity:0;animation:f2 .32s steps(1) infinite}}@keyframes f2{{50%{{opacity:1}}}}
.flag{{animation:flag .8s steps(2) infinite}}@keyframes flag{{50%{{transform:translateY(3px)}}}}
.flicker{{animation:flicker .16s steps(2) infinite}}@keyframes flicker{{50%{{opacity:.55}}}}
{"".join(time.css)}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.confetti{{display:none}}}}</style></defs>
<g clip-path="url(#frame)"><rect width="{W}" height="{H}" fill="url(#sky)"/>{sky}
{scenery}
<g data-moves="1">{world}</g>
{crew}
{device}{title}<g data-moves="1">{"".join(hud)}</g>{curtain}</g></svg>
""", time.duration


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("story")
    parser.add_argument("out")
    args = parser.parse_args()
    svg, seconds = build(json.loads(Path(args.story).read_text()))
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg)
    print(f"{out} ({out.stat().st_size / 1024:.0f} KB, {seconds:.0f}s loop)")
