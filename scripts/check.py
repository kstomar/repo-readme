#!/usr/bin/env python3
"""Check README visuals.

Usage: check.py file.svg [--static | --sheet sheet.png]
       Always check XML and structure. Check layout when a browser is available.
       --static skips browser checks. --sheet requires a browser.
       check.py README.md                     local links, images and scripts exist, images have alt text,
                                              variables the compose file requires are mentioned
"""
import argparse
import math
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote

from common import TEXT_CHECK, contact_sheet, launch


def check_svg(path, sheet, static=False):
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as error:
        return {f"invalid SVG XML: {error}"}
    if root.tag not in {"svg", "{http://www.w3.org/2000/svg}svg"}:
        return {"expected an SVG root element"}
    problems = set()
    if any(node.tag.split("}")[-1] == "script" for node in root.iter()):
        problems.add("contains <script>, which never runs in a README")
    if "viewBox" in root.attrib:
        try:
            box = list(map(float, root.get("viewBox").replace(",", " ").split()))
            if len(box) != 4 or not all(map(math.isfinite, box)) or min(box[2:]) <= 0:
                raise ValueError
        except ValueError:
            problems.add("invalid SVG viewBox")
    try:
        width, height = int(root.get("width", "")), int(root.get("height", ""))
        if min(width, height) <= 0:
            raise ValueError
    except ValueError:
        problems.add("generated SVG needs positive integer width and height")
    if problems:
        return problems

    def skipped(reason):
        if sheet:
            return {f"cannot create contact sheet: {reason}"}
        print(f"Static SVG checks only. Skipped browser layout and reduced-motion checks ({reason}).", file=sys.stderr)
        return set()

    if static:
        return skipped("--static")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return skipped("Playwright is unavailable")
    with sync_playwright() as playwright:
        try:
            browser = launch(playwright)
        except SystemExit as error:
            if not str(error).startswith("No usable Chromium"):
                raise
            return skipped("no usable Chromium")
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(path.resolve().as_uri())
        total = page.evaluate("Math.max(0, ...document.getAnimations().map(a => a.effect.getTiming().duration))")
        shots = []
        for index in range(48):
            page.evaluate("t => document.getAnimations().forEach(a => { a.pause(); a.currentTime = t })", total * index / 48)
            problems.update(page.evaluate(TEXT_CHECK, [width, height]))
            if sheet and index % (7 if total < 26000 else 3) == 2:
                shots.append((f"{total * index / 48000:.1f}s", page.screenshot()))
        page.emulate_media(reduced_motion="reduce")
        page.reload()
        problems.update("reduced motion: " + p for p in page.evaluate(TEXT_CHECK, [width, height]))
        if sheet:
            shots.append(("reduced motion", page.screenshot()))
            contact_sheet(browser, shots, sheet, width, height)
        browser.close()
    return problems


FENCES = re.compile(r"^ {0,3}(`{3,}|~{3,})[ \t]*([^\n]*)\n(.*?)^ {0,3}\1[ \t]*$", re.M | re.S)


def uncomment(text):
    """Strip shell or Compose comments while preserving hashes in quoted values."""
    for line in text.splitlines():
        quote = None
        escaped = False
        for index, char in enumerate(line):
            if escaped:
                escaped = False
            elif char == "\\" and quote != "'":
                escaped = True
            elif quote:
                if char == quote:
                    quote = None
            elif char in "'\"":
                quote = char
            elif char == "#" and (not index or line[index - 1].isspace()):
                line = line[:index]
                break
        yield line


def markdown_anchors(text):
    anchors, counts = set(), {}
    for heading in re.findall(r"^ {0,3}#{1,6}[ \t]+(.+)$", text, re.M):
        base = re.sub(r"[^\w\- ]", "", re.sub(r"<[^>]+>", "", heading).lower()).strip().replace(" ", "-")
        slug = base
        while slug in anchors:
            counts[base] = counts.get(base, 0) + 1
            slug = f"{base}-{counts[base]}"
        anchors.add(slug)
    anchors.update(re.findall(r"""\b(?:id|name)=["']([^"']+)["']""", text))
    return anchors


class HtmlLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = set()
        self.problems = set()

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "img" and not (attributes.get("alt") or "").strip():
            self.problems.add(f"image without alt text: {self.get_starttag_text()}")
        for key in ("src", "href"):
            if attributes.get(key):
                self.targets.add(attributes[key])
        for candidate in (attributes.get("srcset") or "").split(","):
            if candidate.strip():
                self.targets.add(candidate.strip().split()[0])


def destination(value):
    # Strip an optional quoted title, keeping spaces and parentheses in paths.
    value = re.sub(r"""\s+(?:"[^"]*"|'[^']*')$""", "", value.strip())
    if value.startswith("<") and value.endswith(">"):
        value = value[1:-1]
    return re.sub(r"\\([()\\ ])", r"\1", value)


def inline_target(text, start):
    # Angle brackets delimit the path even when its parentheses are unbalanced.
    enclosed = re.compile(r"[ \t]*<([^>\n]*)>[ \t]*(?=\)|[\"'])").match(text, start)
    if enclosed:
        return destination(enclosed[1])
    depth = 1
    escaped = False
    for index in range(start, len(text)):
        char = text[index]
        if char == "\n":
            break
        if escaped:
            escaped = False
        elif char == "\\":
            escaped = True
        elif char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if not depth:
                return destination(text[start:index])
    return ""


def reference_key(label):
    return " ".join(label.split()).casefold()


def markdown_links(text, problems):
    definitions = {}

    def collect(match):
        definitions.setdefault(reference_key(match[1]), destination(match[2]))
        return ""

    text = re.sub(r"^ {0,3}\[([^\]\n]+)\]:[ \t]*(?:\n[ \t]*)?(.+)$", collect, text, flags=re.M)
    # Match closing brackets independently so linked badges check both links.
    for match in re.finditer(r"(!\[\s*)?\]\(", text):
        target = inline_target(text, match.end())
        if match[1]:
            problems.add(f"image without alt text: {target}")
        if target:
            yield target

    # Keep the outer reference visible when a badge is also a link.
    for match in re.finditer(r"(?=(!?)\[((?:[^\[\]\n]|\[[^\[\]\n]*\])*)\](?!\()(?:\[([^\]\n]*)\])?)", text):
        image, label, reference = match.groups()
        if not image and match.start() and text[match.start() - 1] == "!":
            continue
        key = reference_key(reference or label)
        if key in definitions:
            target = definitions[key]
            if image and not label.strip():
                problems.add(f"image without alt text: {target}")
            yield target
        elif reference is not None:
            problems.add(f"missing link reference: {reference or label}")


def check_readme(path):
    text = re.sub(r"<!--.*?-->", "", path.read_text(), flags=re.S)
    required = {name for pattern in ("docker-compose*.y*ml", "compose*.y*ml") for file in path.parent.glob(pattern)
                for line in uncomment(file.read_text()) for name in re.findall(r"\$\{(\w+):?\?", line)}
    problems = {f"required variable is not explained: {name}" for name in required if not re.search(rf"\b{name}\b", text)}
    blocks = "\n".join(line for fence in FENCES.finditer(text)
                       if re.match(r"(?:sh|bash|zsh|shell|console)(?:\s|$)", fence[2], re.I)
                       for line in uncomment(fence[3]))
    text = FENCES.sub("", text)
    html = HtmlLinks()
    html.feed(text)
    html.close()
    problems.update(html.problems)
    targets = html.targets.union(markdown_links(text, problems))
    filename = r"[\w.-]+\.(?:sh|bash|zsh|py|rb|js|mjs|ts)\b"
    scripts = set(re.findall(rf"(?<![\w./:@~-])(?:\./)?((?:[\w-]+/)+{filename})", blocks))
    # Bare filenames are scripts only when passed to an interpreter or run directly.
    interpreter = r"(?:python(?:\d+(?:\.\d+)?)?|bash|zsh|sh|ruby|node|tsx|ts-node)"
    scripts.update(re.findall(
        rf"""(?:^|[;&|])[ \t]*(?:[$%][ \t]+)?(?:{interpreter}[ \t]+(?:-(?![mc]\b)[\w-]+[ \t]+)*["']?(?:\./)?|\./)({filename})""",
        blocks, re.M))
    for script in scripts:
        if not (path.parent / script).is_file():
            problems.add(f"command uses a missing script: {script}")
    anchors = {path: markdown_anchors(text)}
    for target in targets:
        if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", target) or target.startswith("//"):
            continue
        location, _, fragment = target.partition("#")
        linked = path.parent / unquote(location) if location else path
        if not linked.exists():
            problems.add(f"missing file: {target}")
        elif fragment and (not location or linked.suffix.lower() in {".md", ".markdown", ".mdx"}) and linked.is_file():
            if linked not in anchors:
                content = re.sub(r"<!--.*?-->", "", linked.read_text(errors="replace"), flags=re.S)
                anchors[linked] = markdown_anchors(FENCES.sub("", content))
            if unquote(fragment) not in anchors[linked]:
                problems.add(f"broken anchor: {target}")
    return problems


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--sheet")
    mode.add_argument("--static", action="store_true")
    args = parser.parse_args()
    found = check_svg(args.file, args.sheet, args.static) if args.file.suffix.lower() == ".svg" else check_readme(args.file)
    for problem in sorted(found):
        print("PROBLEM", problem)
    print(f"{args.file}: {len(found)} problem(s)")
    sys.exit(1 if found else 0)
