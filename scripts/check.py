#!/usr/bin/env python3
"""Check README visuals.

Usage: check.py file.svg --sheet sheet.png    text overlap, clipping and contrast through the whole loop, plus a contact sheet
       check.py README.md                     local links, images and scripts exist, images have alt text,
                                              variables the compose file requires are mentioned
"""
import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from common import TEXT_CHECK, contact_sheet, launch


def check_svg(path, sheet):
    from playwright.sync_api import sync_playwright
    root = ET.parse(path).getroot()  # GitHub shows nothing at all for malformed XML
    width, height = int(root.get("width")), int(root.get("height"))
    problems = set()
    if "<script" in path.read_text():
        problems.add("contains <script>, which never runs in a README")
    with sync_playwright() as playwright:
        browser = launch(playwright)
        page = browser.new_page(viewport={"width": width, "height": height})
        page.goto(path.resolve().as_uri())
        total = page.evaluate("Math.max(0, ...document.getAnimations().map(a => a.effect.getTiming().duration))")
        shots = []
        for index in range(48):
            page.evaluate("t => document.getAnimations().forEach(a => { a.pause(); a.currentTime = t })", total * index / 48)
            problems.update(page.evaluate(TEXT_CHECK, [width, height]))
            if index % (7 if total < 26000 else 3) == 2:
                shots.append((f"{total * index / 48000:.1f}s", page.screenshot()))
        page.emulate_media(reduced_motion="reduce")
        page.reload()
        problems.update("reduced motion: " + p for p in page.evaluate(TEXT_CHECK, [width, height]))
        shots.append(("reduced motion", page.screenshot()))
        if sheet:
            contact_sheet(browser, shots, sheet, width, height)
        browser.close()
    return problems


def check_readme(path):
    text = path.read_text()
    required = {name for pattern in ("docker-compose*.y*ml", "compose*.y*ml") for file in path.parent.glob(pattern)
                for name in re.findall(r"\$\{(\w+):?\?", file.read_text())}
    unexplained = {f"required variable is not explained: {name}" for name in required if not re.search(rf"\b{name}\b", text)}
    blocks = "\n".join(re.findall(r"```(?:sh|bash|shell|console)\n(.*?)```", text, re.S))
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    problems = unexplained | {f"image without alt text: {tag}" for tag in re.findall(r"<img[^>]*>", text) if not re.search(r'alt="[^"]+"', tag)}
    problems |= {f"image without alt text: {target}" for target in re.findall(r"!\[\s*\]\(([^)]+)\)", text)}
    for script in re.findall(r"(?<![\w./:@~-])(?:\./)?((?:[\w-]+/)+[\w.-]+\.(?:sh|py|rb|js|mjs|ts))\b", blocks):
        if not (path.parent / script).exists():
            problems.add(f"command uses a missing script: {script}")
    headings = re.findall(r"^#+\s+(.+)$", text, re.M)
    anchors = {re.sub(r"[^\w\- ]", "", re.sub(r"<[^>]+>", "", h).lower()).strip().replace(" ", "-") for h in headings}
    anchors |= set(re.findall(r'(?:id|name)="([^"]+)"', text))
    for target in re.findall(r"\]\(([^)\s]+)", text) + re.findall(r'(?:src|srcset|href)="([^"\s]+)', text):
        if target.startswith("#"):
            if target[1:] not in anchors:
                problems.add(f"broken anchor: {target}")
        elif not re.match(r"[a-z]+:", target) and not (path.parent / target.split("#")[0]).exists():
            problems.add(f"missing file: {target}")
    return problems


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file", type=Path)
    parser.add_argument("--sheet")
    args = parser.parse_args()
    found = check_svg(args.file, args.sheet) if args.file.suffix == ".svg" else check_readme(args.file)
    for problem in sorted(found):
        print("PROBLEM", problem)
    print(f"{args.file}: {len(found)} problem(s)")
    sys.exit(1 if found else 0)
