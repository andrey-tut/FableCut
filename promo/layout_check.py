"""Layout check for a composed pilot: fails when any text sticks out of its box.

    promo/.venv/bin/python promo/layout_check.py promo/pilots/19-jan2027      # exit 1 on overflow

Opens <pilot>/hf/index.html in Chromium (fonts loaded) and, for every text box in the list below, compares
the bounding rect of its text (a Range over its contents) with the box's own rect. Text cut at the top or
bottom, or running past the left/right edge, is reported with the element id/class and its text.
finish.py runs this right after compose and stops before rendering if anything overflows.
It also fails when blocks of one scene overlap (headline, sub line, badge, fact pills; > 30 px, to allow
headline leading). Minimum font size (48 px) is checked separately in compose.py.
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


# Blocks of one scene that must not overlap each other (headline, sub line, badge, fact pills).
PARTS = [".hl", ".sub", ".pic-sub", ".ilbadge span", ".fact"]

OVERLAP_JS = """(sels) => {
  const out = [];
  for (const sc of document.querySelectorAll('.scene')) {
    const els = sels.flatMap(sel => [...sc.querySelectorAll(sel)].map(el => ({ sel, el })));
    const rect = el => { const r = document.createRange(); r.selectNodeContents(el); return r.getBoundingClientRect(); };
    for (let i = 0; i < els.length; i++) for (let j = i + 1; j < els.length; j++) {
      const a = els[i], b = els[j];
      if (a.el.contains(b.el) || b.el.contains(a.el)) continue;
      if (a.sel === '.fact' && b.sel === '.fact') continue;   // pills are stacked by design and checked by their own box; dy > 30: headline line boxes include ~25 px of leading (21 frame 3 measures 27 px and looks clean)
      const p = rect(a.el), q = rect(b.el);
      if (!p.width || !q.width) continue;
      const dx = Math.min(p.right, q.right) - Math.max(p.left, q.left), dy = Math.min(p.bottom, q.bottom) - Math.max(p.top, q.top);
      if (dx > 2 && dy > 30) out.push({ sel: a.sel + ' × ' + b.sel, id: sc.id, text: (a.el.textContent.trim().slice(0, 30) + ' | ' + b.el.textContent.trim().slice(0, 30)), bad: ['overlap ' + Math.round(dy) + 'px'] });
    }
  }
  return out;
}"""


# Apple's calendar emoji draw a date of their own (📅 📆 «JUL 17», 🗓 «JUL»): never next to a different date.
CAL_JS = """() => [...document.querySelectorAll('.fact, .label span, .phbadge span, .wk-pill, .pic-tag, .cta-btn, .card-note')]
  .filter(el => /[📅📆🗓]/u.test(el.textContent) && /\\d/.test(el.textContent.replace(/[📅📆🗓]/gu, '')))
  .map(el => ({ sel: 'calendar emoji', id: el.id || '', text: el.textContent.trim().slice(0, 60), bad: ['calendar emoji beside a date: use ⏳'] }))"""


def check(d):
    page_path = pathlib.Path(d).resolve() / "hf" / "index.html"
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto(page_path.as_uri()); pg.wait_for_timeout(800)
        pg.evaluate("document.fonts.ready.then(()=>1)"); pg.wait_for_timeout(400)
        res = pg.evaluate(JS, BOXES) + pg.evaluate(OVERLAP_JS, PARTS) + pg.evaluate(CAL_JS)
        br.close()
    return res


if __name__ == "__main__":
    res = check(sys.argv[1])
    for x in res: print("OVERFLOW", x["sel"], x["id"], "|", x["text"], "|", ", ".join(x["bad"]))
    print(f"{pathlib.Path(sys.argv[1]).name}: {len(res)} overflow(s)")
    sys.exit(1 if res else 0)
