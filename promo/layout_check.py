"""Layout check for a composed pilot: fails when any text sticks out of its box.

    promo/.venv/bin/python promo/layout_check.py promo/pilots/19-jan2027      # exit 1 on overflow

Opens <pilot>/hf/index.html in Chromium (fonts loaded) and, for every text box in the list below, compares
the bounding rect of its text (a Range over its contents) with the box's own rect. Text cut at the top or
bottom, or running past the left/right edge, is reported with the element id/class and its text.
finish.py runs this right after compose and stops before rendering if anything overflows.
Minimum font size (48 px) is checked separately in compose.py.
"""
import pathlib, sys
from playwright.sync_api import sync_playwright

BOXES = [".fact", ".label span", ".pic-tag", ".phbadge span", ".cta-btn", ".cta-handle", ".wk-tag", ".wk-pill",
         ".big-tag", ".chip", ".cap-in", ".bub", ".price", ".stamp"]   # boxes with a background; free lines (.sub, .cta-line, notes) have none

JS = """(sels) => {
  const out = [];
  for (const sel of sels) for (const el of document.querySelectorAll(sel)) {
    if (!el.textContent.trim()) continue;
    const box = el.getBoundingClientRect(); if (box.width === 0 || box.height === 0) continue;
    // union of the text nodes only (decorations such as the tag's pointer are not text)
    const tw = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); let n, t = null;
    while ((n = tw.nextNode())) { if (!n.textContent.trim()) continue; const r = document.createRange(); r.selectNodeContents(n);
      for (const q of r.getClientRects()) { if (!q.width) continue;
        t = t ? { top: Math.min(t.top, q.top), bottom: Math.max(t.bottom, q.bottom), left: Math.min(t.left, q.left), right: Math.max(t.right, q.right) } : { top: q.top, bottom: q.bottom, left: q.left, right: q.right }; } }
    if (!t) continue;
    const tol = 2, cs = getComputedStyle(el);
    const over = { top: box.top - t.top, bottom: t.bottom - box.bottom, left: box.left - t.left, right: t.right - box.right };
    const bad = Object.entries(over).filter(([k, v]) => v > tol).map(([k, v]) => k + ' ' + Math.round(v) + 'px');
    if (el.scrollHeight > el.clientHeight + tol && cs.overflow !== 'visible') bad.push('scroll ' + (el.scrollHeight - el.clientHeight) + 'px');
    if (bad.length) out.push({ sel, id: el.id || (el.parentElement && el.parentElement.id) || '', text: el.textContent.trim().slice(0, 70), bad });
  }
  return out;
}"""


def check(d):
    page_path = pathlib.Path(d).resolve() / "hf" / "index.html"
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto(page_path.as_uri()); pg.wait_for_timeout(800)
        pg.evaluate("document.fonts.ready.then(()=>1)"); pg.wait_for_timeout(400)
        res = pg.evaluate(JS, BOXES)
        br.close()
    return res


if __name__ == "__main__":
    res = check(sys.argv[1])
    for x in res: print("OVERFLOW", x["sel"], x["id"], "|", x["text"], "|", ", ".join(x["bad"]))
    print(f"{pathlib.Path(sys.argv[1]).name}: {len(res)} overflow(s)")
    sys.exit(1 if res else 0)
