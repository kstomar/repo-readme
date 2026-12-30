"""Shared helpers: browser lookup, text checks, contact sheets."""
import sys
from pathlib import Path


def launch(playwright):
    """Use Playwright's own browser, else any cached Chromium build, else installed Chrome."""
    attempts = [{}]
    for cache in (Path.home() / "Library/Caches/ms-playwright", Path.home() / ".cache/ms-playwright"):
        builds = [p for p in cache.glob("chromium_headless_shell-*/*/*headless*shell") if p.is_file()]
        builds.sort(key=lambda p: int(p.parts[-3].rsplit("-", 1)[1]), reverse=True)
        attempts += [{"executable_path": str(p)} for p in builds]
    attempts.append({"channel": "chrome"})
    for options in attempts:
        try:
            return playwright.chromium.launch(**options)
        except Exception as error:
            last = error
    sys.exit(f"No usable Chromium. Get the user's agreement before running 'playwright install chromium'.\n{last}")


# Returns text that is visible now and is clipped by the canvas or collides with other text.
TEXT_CHECK = """([width, height]) => {
  const shown = el => { let o = 1; for (let e = el; e && e.nodeType === 1; e = e.parentElement) o *= +getComputedStyle(e).opacity; return o > 0.5 };
  const items = [...document.querySelectorAll('text, [data-t]')].filter(shown)
    .map(el => ({ s: (el.dataset.t || el.textContent).trim(), r: el.getBoundingClientRect(), moves: el.closest('[data-moves]') }))
    .filter(i => i.s && !(i.moves && (i.r.right < 0 || i.r.left > width || i.r.bottom < 0))); // scenery scrolls in and out, so it may be cut off
  const out = [];
  items.forEach((a, i) => {
    if (!a.moves && (a.r.left < 4 || a.r.top < 2 || a.r.right > width - 4 || a.r.bottom > height - 2)) out.push('clipped: ' + a.s);
    items.slice(i + 1).forEach(b => {
      const x = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left), y = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
      if (x > 2 && y > 3) out.push(`overlap: ${a.s} / ${b.s}`);
    });
  });
  return out;
}"""


def contact_sheet(browser, frames, target, width, height):
    """Write a two-column PNG of labelled frames. frames: list of (label, png bytes)."""
    import base64
    cells = "".join(f"<figure><figcaption>{label}</figcaption><img src='data:image/png;base64,{base64.b64encode(png).decode()}'></figure>"
                    for label, png in frames)
    page = browser.new_page(viewport={"width": 1640, "height": 400})
    page.set_content("<style>body{margin:8px;background:#777;display:grid;grid-template-columns:1fr 1fr;gap:8px;font:14px sans-serif}"
                     f"figure{{margin:0}}img{{width:100%;aspect-ratio:{width}/{height}}}</style>{cells}")
    page.screenshot(path=str(target), full_page=True)
    page.close()
