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


# Returns text that is visible now and is clipped by the canvas, collides with other text or is hard to read on the box behind it.
# Scenery that passes behind the device ([data-cover]) is hidden there, so only the part beside it counts.
TEXT_CHECK = """([width, height]) => {
  const shown = el => { let o = 1; for (let e = el; e && e.nodeType === 1; e = e.parentElement) o *= +getComputedStyle(e).opacity; return o > 0.5 };
  const items = [...document.querySelectorAll('text, [data-t]')].filter(shown)
    .map(el => ({ el, s: (el.dataset.t || el.textContent).trim(), r: el.getBoundingClientRect(), moves: el.closest('[data-moves]') }))
    .filter(i => i.s && !(i.moves && (i.r.right < 0 || i.r.left > width || i.r.bottom < 0))); // scenery scrolls in and out, so it may be cut off
  const cover = document.querySelector('[data-cover]')?.getBoundingClientRect();
  if (cover) for (let k = items.length - 1; k >= 0; k--) {
    const r = items[k].r;
    if (!items[k].moves || r.right <= cover.left || r.bottom <= cover.top || r.top >= cover.bottom || r.left >= cover.right) continue;
    if (r.left >= cover.left) items.splice(k, 1); else items[k].r = new DOMRect(r.left, r.top, cover.left - r.left, r.height);
  }
  const light = c => c.match(/[0-9.]+/g).slice(0, 3).map(v => v / 255).map(v => v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4).reduce((s, v, i) => s + v * [.2126, .7152, .0722][i], 0);
  const out = [];
  items.filter(i => i.el.tagName === 'text' && i.r.height > 8 && i.r.left >= 0 && i.r.right <= width).forEach(i => {
    const back = document.elementsFromPoint((i.r.left + i.r.right) / 2, (i.r.top + i.r.bottom) / 2)
      .find(el => ['rect', 'circle', 'path'].includes(el.tagName) && !el.dataset.t && getComputedStyle(el).fillOpacity === '1' && shown(el) && i.el.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_PRECEDING);
    if (!back || !getComputedStyle(back).fill.startsWith('rgb(')) return;
    const [low, high] = [light(getComputedStyle(back).fill), light(getComputedStyle(i.el).fill)].sort((a, b) => a - b);
    if ((high + .05) / (low + .05) < 3) out.push('low contrast: ' + i.s);
  });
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
