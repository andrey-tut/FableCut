"""Build a HyperFrames project for one pilot from script.json + words.json + scenes.json.

The voice is the clock: every scene starts on an anchor word of the real VO (words.json from vo.py).
Video only — the audio (VO + ducked music + SFX) is mixed by mix.py and muxed after the render.

  promo/.venv/bin/python promo/compose.py promo/pilots/01-jobs      → <pilot>/hf/index.html (+ assets), <pilot>/timeline.json

scenes.json: {"lead": 0.3, "tail": 2.2, "scenes": [ {type, from, ...}, ... ], "sfx": [...]}
  from: an anchor — "0" (start), a caption word ("Відкриваєш"), or "w:12" (word index); searched forward from the
        previous scene's anchor. A scene lasts until the next scene starts (the last one until the end).
  types: illus {img, headline, sub?}, wall {headline, items}, chats {headline, items, stamp}, tabs {headline, tabs},
         phone {shots:[{src, at, poster?, media_start?}], taps:[{at,x,y}] (+ capture.py sidecar taps/drags → tap rings / finger dot), zooms:[{at,scale,x,y,dur?}], labels:[{at,text}], fade_below?, badge?},
         chips {img, headline, chips:[...]}, cta {line?, line_size?, button?},
         split {blocks:[{icon, kicker, text, size?}, {…}], mark?} — two equal cards (white over yellow) fully drawn on
           frame 0 (no entrance: the still is the post's cover), key text inside the central square y 430–1490;
           icons pulse once after 0.6 s. Use it as the first scene; set nocap_before to the hook's word count.
         card {headline, items:[{at,icon,text}], people?:{count,lit,at,top?,label?} (person icons from frame 0, `lit` light up at `at`), big?:{at,value,unit,tag,old?,old_at?,also?:{at,text}}, stamp?:{at,text}, items_top?, items_gap?, large?: true|"xl", preview? (all items dimmed from frame 0, lit when spoken), note?:{at,text,top?}},
         illus badge? {text, t, top}: a pill fading in t s after the scene start
         week {pill?, headline, big, unit, segments:[{label,h,color}], legend_lead?, steps:[{at,icon,text}], miss?:{at,day,tag}},
         pic {img, headline, sub?, items?, tags?:[{at,x,y,label,value}], note?}
           — animated fact cards (stand-in for, or companion to, real screen recordings)
  phone scene "fit": true — the phone frame is scaled to end inside the picture (default: it runs off the bottom)
  any scene: "cap": "mid" (captions stay mid-screen in phone/card/week/pic) · "cap_dy": px (move its captions down)
  scenes.json "nocap_before": N — no captions for groups entirely before word N (hook headline = same words).
  headline: HTML, <em>…</em> = yellow accent.
"""
import html, json, os, pathlib, re, shutil, sys

W, H = 1080, 1920
NAVY, YELLOW, BLUE, PAPER, RED = "#0b1b3a", "#ffd500", "#0057b7", "#f6f1e7", "#c8102e"
PHONE_W = 700                       # phone screen width on the canvas (css px of a 390-wide viewport × 1.795)
PHONE_SCALE = PHONE_W / 390
PHONE_TOP = 560


def esc(s):
    return html.escape(s, quote=True)


class Clock:
    def __init__(self, words, lead):
        self.w, self.lead, self.cur = words, lead, 0

    def at(self, a, move=True):
        if a in (0, "0", None):
            return 0.0
        if isinstance(a, (int, float)):
            return float(a)
        if a.startswith("w:"):
            i = int(a[2:])
        elif a.startswith("t:"):
            return float(a[2:])
        else:
            key = a.lower().strip("«»,.?!—:;")
            i = next((k for k in range(self.cur, len(self.w))
                      if self.w[k]["w"].lower().strip("«»,.?!—:;… ") == key), None)
            if i is None:
                raise SystemExit(f"anchor not found after word {self.cur}: {a!r}")
        if move:
            self.cur = i
        return round(self.lead + self.w[i]["s"], 3)


def headline_html(h, cls="hl"):
    lines = h.split("\n")
    return "".join(f'<div class="{cls}-line"><span>{ln}</span></div>' for ln in lines)


TOTAL_CAP = [1e9]

# The app's own icons (Lucide + au-design drawings, same set as the mini app): write {i:key} in label / item text.
ICONS = json.loads((pathlib.Path(__file__).resolve().parent / "lucide_icons.json").read_text())


def icons(text):
    def svg(m):
        d = ICONS.get(m.group(1))
        if not d:
            raise SystemExit(f"unknown icon {m.group(1)!r} (see promo/lucide_icons.json)")
        return ('<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.25" '
                f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>')
    return re.sub(r"\{i:([a-z0-9-]+)\}", svg, text)


MIN_FONT = 48   # px on the 1080-wide frame = 16.7 px at 375 px phone width (coordinator, 23.12); .tab = decorative mock tab bar, exempt


def check_min_font(page):
    small = sorted({int(x) for x in re.findall(r"font-size:\s*(\d+)px", re.sub(r"\.tab \{[^}]*\}", "", page)) if int(x) < MIN_FONT})
    if small:
        print(f"WARNING: font sizes under {MIN_FONT}px in the page: {small}", flush=True)


def build(d):
    d = pathlib.Path(d)
    words = json.loads((d / "words.json").read_text())
    spec = json.loads((d / "scenes.json").read_text())
    lead, tail = spec.get("lead", 0.3), spec.get("tail", 2.2)
    W_ = words["words"]
    total = round(lead + W_[-1]["e"] + tail, 2)
    clk = Clock(W_, lead)
    scenes = spec["scenes"]
    for s in scenes:
        s["t0"] = clk.at(s["from"]) if s["from"] not in (0, "0") else 0.0
        if s["t0"] > 0:
            s["t0"] = round(s["t0"] - spec.get("pre", 0.12), 3)     # picture lands a beat before the word
    for i, s in enumerate(scenes):
        s["t1"] = scenes[i + 1]["t0"] if i + 1 < len(scenes) else total
    # inner anchors (searched from each scene's own anchor)
    for s in scenes:
        for sh in s.get("shots", []):   # recorded taps (capture.py sidecar) → tap rings at the recorded spot and time
            side = d / "assets" / "screens" / (pathlib.Path(sh["src"]).stem + ".json")
            if sh["src"].endswith(".mp4") and side.exists():
                rec = json.loads(side.read_text())
                sh["_rec"], sh["_drags"] = rec.get("taps", []), rec.get("drags", [])
    for s in scenes:
        c2 = Clock(W_, lead); c2.cur = clk.cur = 0
        if s["from"] not in (0, "0"):
            c2.at(s["from"])
        for k in ("shots", "taps", "zooms", "labels", "chips_at", "items", "tags", "steps"):
            for it in s.get(k, []):
                it["t"] = c2.at(it["at"], move=False) if "at" in it else s["t0"]
        for k in ("big", "stamp", "note", "miss", "people"):
            if isinstance(s.get(k), dict):
                s[k]["t"] = c2.at(s[k]["at"], move=False) if "at" in s[k] else s["t0"]
                if "old_at" in s[k]:
                    s[k]["t_old"] = c2.at(s[k]["old_at"], move=False)
                if isinstance(s[k].get("also"), dict) and "at" in s[k]["also"]:
                    s[k]["also"]["t"] = c2.at(s[k]["also"]["at"], move=False)
        for sh in s.get("shots", []):
            for tp in sh.get("_rec", []):
                if tp["t"] < sh.get("media_start", 0):   # tapped before the part of the clip that is shown
                    continue
                s.setdefault("taps", []).append({"t": round(sh["t"] + tp["t"] - sh.get("media_start", 0) + 0.18, 3),
                                                 "x": tp["x"], "y": tp["y"], "rec": True})
            for dg in sh.get("_drags", []):   # recorded finger drags → a finger dot that follows the card
                if dg["t"] < sh.get("media_start", 0):
                    continue
                t = round(sh["t"] + dg["t"] - sh.get("media_start", 0) + 0.18, 3)
                if t >= sh["t"]:
                    s.setdefault("drags", []).append({**dg, "t": t})

    out = d / "hf"; (out / "assets").mkdir(parents=True, exist_ok=True)
    root = pathlib.Path(__file__).resolve().parent
    for sub, src in (("fonts", root / "media" / "fonts"), ("img", d / "assets" / "img"), ("screens", d / "assets" / "screens")):
        if src.exists():
            shutil.copytree(src, out / "assets" / sub, dirs_exist_ok=True)

    body, js = [], []
    TOTAL_CAP[0] = total
    z = 1
    for n, s in enumerate(scenes):
        sid = f"s{n}"; t0, t1 = s["t0"], s["t1"]; dur = round(t1 - t0, 3)
        typ = s["type"]
        s["_hold"] = 0.4 if n + 1 < len(scenes) and scenes[n + 1]["type"] != "phone" else 0
        inner, tw = SCENES[typ](sid, s, t0, dur)
        if typ == "phone" and any(sh["src"].endswith((".mp4", ".webm", ".mov")) for sh in s.get("shots", [])):
            # a <video> takes no timing from a timed wrapper: this scene's wrapper stays untimed, GSAP shows/hides it
            body.append(f'<div id="{sid}" class="scene scene-{typ} untimed" style="z-index:{z};opacity:0">{inner}</div>')
            off = round(min(t1 + s["_hold"], total), 3)
            js.append(f'tl.set("#{sid}", {{opacity:1}}, {t0}); tl.set("#{sid}", {{opacity:0}}, {off});')
        else:
            # hold this scene under the next one while it fades in (no dark frame between scenes)
            hold = 0.4 if n + 1 < len(scenes) and scenes[n + 1]["type"] != "phone" else 0
            vis = round(min(dur + hold, total - t0), 3)
            body.append(f'<div id="{sid}" class="clip scene scene-{typ}" data-start="{t0}" data-duration="{vis}" '
                        f'data-track-index="1" style="z-index:{z}">{inner}</div>')
        js += tw
        # scene entrance: a quick push (except the first)
        if n > 0 and typ != "phone":
            js.append(f'tl.fromTo("#{sid}-in", {{scale:1.06, opacity:0}}, {{scale:1, opacity:1, duration:0.35, ease:"power3.out"}}, {t0});')
        z += 1

    # captions
    cap_html, cap_js = captions(W_, words["groups"], lead, total, [(x["t0"], x["t1"]) for x in scenes if x["type"] in ("phone", "card", "week", "pic") and x.get("cap") != "mid"],
                               spec.get("nocap_before", 0), [(x["t0"], x["t1"], x["cap_dy"]) for x in scenes if x.get("cap_dy")])
    body.append(cap_html); js += cap_js

    page = TEMPLATE.replace("{{TOTAL}}", str(total)).replace("{{BODY}}", "\n".join(body)).replace("{{JS}}", "\n".join(js))
    check_min_font(page)
    (out / "index.html").write_text(page)
    tl = {"total": total, "lead": lead, "scenes": [{k: s[k] for k in ("type", "from", "t0", "t1")} for s in scenes],
          "sfx": []}
    # sfx timeline: explicit ones + automatic whoosh on scene changes, click on taps, pop on labels
    wh = ["whoosh1", "whoosh2", "whoosh3"]; k = 0
    for s in scenes[1:]:
        if s["type"] in ("cta",):
            tl["sfx"].append({"t": s["t0"], "name": "whoosh2", "gain": -10}); continue
        tl["sfx"].append({"t": s["t0"], "name": wh[k % 3], "gain": -12}); k += 1
        for tp in [t for t in s.get("taps", []) if not t.get("rec")]:
            tl["sfx"].append({"t": tp["t"] + 0.02, "name": "click1" if k % 2 else "click2", "gain": -8})
        for sh in s.get("shots", []):   # taps recorded by capture.py (sidecar <shot>.json)
            side = d / "assets" / "screens" / (pathlib.Path(sh["src"]).stem + ".json")
            if sh["src"].endswith(".mp4") and side.exists():
                for tp in json.loads(side.read_text()).get("taps", []):
                    tl["sfx"].append({"t": round(sh["t"] + tp["t"] - sh.get("media_start", 0) + 0.18, 3), "name": "click1", "gain": -8})
        for it in s.get("items", []):
            tl["sfx"].append({"t": it["t"] + 0.02, "name": "pop2" if k % 2 else "pop1", "gain": -14})
        if isinstance(s.get("stamp"), dict):
            tl["sfx"].append({"t": s["stamp"]["t"] + 0.22, "name": "click2", "gain": -4})
        for lb in s.get("labels", []):
            tl["sfx"].append({"t": lb["t"] + 0.02, "name": "pop1" if k % 2 else "pop2", "gain": -12})
    for e in spec.get("sfx", []):
        e2 = dict(e); e2["t"] = Clock(W_, lead).at(e["at"], move=False) if "at" in e else e["t"]; tl["sfx"].append(e2)
    (d / "timeline.json").write_text(json.dumps(tl, ensure_ascii=False, indent=1))
    print(d.name, "total", total, "scenes", [(s["type"], s["t0"]) for s in scenes])


# ---------------------------------------------------------------- scenes
def hl_tweens(sel, t0):
    return [f'tl.fromTo("{sel} .hl-line span", {{yPercent:110, opacity:0}}, '
            f'{{yPercent:0, opacity:1, duration:0.5, ease:"power4.out", stagger:0.09}}, {t0 + 0.05});']


def sc_illus(sid, s, t0, dur):
    first = t0 == 0
    inner = (f'<div id="{sid}-in" class="fill"><img class="bg" id="{sid}-img" src="assets/img/{s["img"]}.jpg">'
             f'<div class="shade"></div>'
             f'<div class="hl" id="{sid}-hl">{headline_html(s["headline"])}</div>'
             + (f'<div class="sub" id="{sid}-sub"' + (f' style="top:{s["sub_top"]}px"' if s.get("sub_top") else "") + f'>{s["sub"]}</div>' if s.get("sub") else "")
             # badge {"text", "t" (seconds after scene start), "top"}: a pill that appears early, so frame 1 changes before 1.5 s
             + (f'<div class="phbadge ilbadge" id="{sid}-bd" style="top:{s["badge"].get("top", 660)}px"><span>{s["badge"]["text"]}</span></div>' if s.get("badge") else "")
             + '</div>')
    tw = [f'tl.fromTo("#{sid}-img", {{scale:1.0, yPercent:0}}, {{scale:1.12, yPercent:-2, duration:{dur}, ease:"none"}}, {t0});']
    if first:   # frame 0 is the thumbnail: the hook is already readable
        tw.append(f'tl.fromTo("#{sid}-hl .hl-line span", {{scale:1.0}}, {{scale:1.04, duration:0.5, yoyo:true, repeat:1, ease:"sine.inOut"}}, 0.2);')
    else:
        tw += hl_tweens(f"#{sid}-hl", t0)
    if s.get("sub") and not first:   # on frame 0 the sub line is part of the claim: visible from the first frame
        tw.append(f'tl.fromTo("#{sid}-sub", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:0.4, ease:"power3.out"}}, {t0 + 0.5});')
    if s.get("badge"):
        tw.append(f'tl.fromTo("#{sid}-bd", {{opacity:0, y:24, scale:0.9}}, {{opacity:1, y:0, scale:1, duration:0.35, ease:"back.out(2)"}}, {t0 + s["badge"].get("t", 1.3)});')
    if s.get("counter"):
        c = s["counter"]
        tw.append(f'(function(){{const o={{v:{c["from"]}}}; const el=document.querySelector("#{sid}-hl em"); '
                  f'tl.fromTo(o,{{v:{c["from"]}}},{{v:{c["to"]},duration:{c.get("dur", 1.4)},ease:"power2.out",'
                  f'onUpdate:()=>{{el.textContent=Math.round(o.v).toLocaleString("uk-UA")+" kr"}}}},{t0 + 0.1});}})();')
    return inner, tw


def sc_wall(sid, s, t0, dur):
    items = s["items"]
    rows = []
    for r in range(9):
        seq = (items[r % len(items):] + items[:r % len(items)]) * 3
        rows.append(f'<div class="wall-row" id="{sid}-r{r}">' + "".join(f'<span>{esc(x)}</span>' for x in seq) + '</div>')
    inner = (f'<div id="{sid}-in" class="fill paper"><div class="wall" id="{sid}-wall" data-layout-ignore>{"".join(rows)}</div>'
             f'<div class="hl dark" id="{sid}-hl">{headline_html(s["headline"])}</div></div>')
    tw = []
    for r in range(9):
        a, b = (-200, -900) if r % 2 else (-900, -200)
        tw.append(f'tl.fromTo("#{sid}-r{r}", {{x:{a}}}, {{x:{b}, duration:{dur}, ease:"none"}}, {t0});')
    tw.append(f'tl.fromTo("#{sid}-wall", {{filter:"blur(0px)", opacity:1}}, {{filter:"blur(3px)", opacity:0.55, duration:{min(2.5, dur)}, ease:"power1.in"}}, {t0 + 0.8});')
    tw += hl_tweens(f"#{sid}-hl", t0 + 0.4)
    return inner, tw


def sc_chats(sid, s, t0, dur):
    pos = [(70, 640, -4), (420, 760, 3), (120, 900, 2), (470, 1020, -3), (60, 1180, -2), (380, 1300, 4), (150, 1430, -3), (500, 1540, 2)]
    bub = []
    for i, txt in enumerate(s["items"]):
        x, y, r = pos[i % len(pos)]
        cls = "bub poster" if txt.startswith("📌") else "bub"
        bub.append(f'<div class="{cls}" id="{sid}-b{i}" style="left:{x}px;top:{y}px;--r:{r}deg">{esc(txt)}</div>')
    inner = (f'<div id="{sid}-in" class="fill navy">{"".join(bub)}'
             f'<div class="stamp" id="{sid}-st">{esc(s["stamp"])}</div>'
             f'<div class="hl" id="{sid}-hl">{headline_html(s["headline"])}</div></div>')
    tw = hl_tweens(f"#{sid}-hl", t0)
    step = min(0.32, (dur - 1.4) / max(1, len(s["items"])))
    for i in range(len(s["items"])):
        tw.append(f'tl.fromTo("#{sid}-b{i}", {{scale:0.3, opacity:0, rotation:0}}, {{scale:1, opacity:1, rotation:"var(--r)", duration:0.35, ease:"back.out(2)"}}, {t0 + 0.2 + i * step});')
    tw.append(f'tl.fromTo("#{sid}-st", {{scale:2.2, opacity:0, rotation:-14}}, {{scale:1, opacity:1, rotation:-10, duration:0.3, ease:"power4.in"}}, {t0 + dur - 1.1});')
    return inner, tw


def sc_tabs(sid, s, t0, dur):
    tabs = s["tabs"]
    th = "".join(f'<div class="tab" id="{sid}-t{i}">{esc(t)}</div>' for i, t in enumerate(tabs))
    prices = ["1 240 kr", "889 kr", "2 115 kr", "730 kr", "1 560 kr", "649 kr", "1 980 kr", "945 kr"]
    pr = "".join(f'<div class="price" id="{sid}-p{i}" style="left:{90 + (i % 2) * 470}px;top:{900 + (i // 2) * 150}px">{p}</div>'
                 for i, p in enumerate(prices))
    inner = (f'<div id="{sid}-in" class="fill paper"><div class="browser"><div class="tabs">{th}</div>'
             f'<div class="page" data-layout-allow-overflow>{pr}</div></div>'
             f'<div class="hl dark" id="{sid}-hl">{headline_html(s["headline"])}</div></div>')
    tw = hl_tweens(f"#{sid}-hl", t0)
    step = min(0.28, (dur - 1.0) / len(tabs))
    for i in range(len(tabs)):
        tw.append(f'tl.fromTo("#{sid}-t{i}", {{width:0, opacity:0}}, {{width:"var(--tw)", opacity:1, duration:0.18, ease:"power2.out"}}, {t0 + 0.15 + i * step});')
    for i in range(len(prices)):
        tw.append(f'tl.fromTo("#{sid}-p{i}", {{opacity:0, scale:0.6}}, {{opacity:1, scale:1, duration:0.2, ease:"back.out(2)"}}, {t0 + 0.4 + i * 0.22});')
        tw.append(f'tl.to("#{sid}-p{i}", {{opacity:0.25, duration:0.15}}, {t0 + 0.9 + i * 0.22});')
    return inner, tw


def sc_chips(sid, s, t0, dur):
    chips = "".join(f'<div class="chip" id="{sid}-c{i}">{esc(c)}</div>' for i, c in enumerate(s["chips"]))
    inner = (f'<div id="{sid}-in" class="fill"><img class="bg" id="{sid}-img" src="assets/img/{s["img"]}.jpg"><div class="shade"></div>'
             f'<div class="hl" id="{sid}-hl">{headline_html(s["headline"])}</div><div class="chips">{chips}</div></div>')
    tw = [f'tl.fromTo("#{sid}-img", {{scale:1.0}}, {{scale:1.1, duration:{dur}, ease:"none"}}, {t0});'] + hl_tweens(f"#{sid}-hl", t0)
    for i in range(len(s["chips"])):
        tw.append(f'tl.fromTo("#{sid}-c{i}", {{y:40, opacity:0}}, {{y:0, opacity:1, duration:0.35, ease:"back.out(1.8)"}}, {t0 + 0.35 + i * 0.22});')
    return inner, tw


def sc_phone(sid, s, t0, dur):
    shots = s["shots"]
    media = []
    for i, sh in enumerate(shots):
        st = sh["t"]; en = shots[i + 1]["t"] if i + 1 < len(shots) else min(t0 + dur + s.get("_hold", 0), TOTAL_CAP[0])
        src = sh["src"]
        ms = sh.get("media_start", 0)
        if i == 0:                           # 28.12: the phone flies in at t0 — the first screen must already be drawn, never a blank white phone;
            lead = max(0.0, st - max(0.0, t0 - 0.3))   # start the video 0.3 s before the fly-in so its first frame is decoded
            ms = round(max(0, ms - lead), 3); st = round(st - lead, 3)
        if src.endswith((".mp4", ".webm", ".mov")):
            media.append(f'<video id="{sid}-v{i}" class="clip scr" src="assets/screens/{src}" muted playsinline '
                         f'data-start="{st}" data-duration="{round(en - st, 3)}" data-media-start="{ms}" '
                         f'data-track-index="2"></video>')
        else:
            media.append(f'<div id="{sid}-v{i}" class="clip scrimg" data-start="{st}" data-duration="{round(en - st, 3)}" '
                         f'data-track-index="2"><img id="{sid}-i{i}" src="assets/screens/{src}"></div>')
    taps = "".join(f'<div class="tap" id="{sid}-tap{i}" style="left:{tp["x"] * PHONE_SCALE - 60}px;top:{tp["y"] * PHONE_SCALE - 60}px"></div>'
                   for i, tp in enumerate(s.get("taps", [])))
    taps += "".join(f'<div class="finger" id="{sid}-fg{i}" style="left:{dg["x0"] * PHONE_SCALE - 38}px;top:{dg["y0"] * PHONE_SCALE - 38}px"></div>'
                    for i, dg in enumerate(s.get("drags", [])))
    labels = "".join(f'<div class="label" id="{sid}-lb{i}"><span>{icons(lb["text"])}</span></div>' for i, lb in enumerate(s.get("labels", [])))
    # fade_below: hide the screen below this viewport y (css px) — keeps chosen page lines out of frame
    fade = (f'<div class="phfade" style="top:{round(18 + s["fade_below"] * PHONE_SCALE)}px"></div>' if s.get("fade_below") else "")
    # fit: scale the whole phone from its top edge so the frame ends inside the 1920 picture (not with zooms)
    fit = ""
    if s.get("fit") and not s.get("zooms"):
        k = round((H - 30 - (PHONE_TOP - 18)) / (PH_H + 36), 4)
        fit = f' style="transform:scale({k});transform-origin:{W // 2}px {PHONE_TOP - 18}px"'
    inner = (f'<div class="fill navy grad"></div>'
             f'<div class="phone-cam" id="{sid}-cam"{fit}><div class="phone" id="{sid}-ph" data-layout-allow-overflow><div class="screen">{"".join(media)}{taps}</div>{fade}</div></div>'
             f'<div class="labels">{labels}</div>'
             + (f'<div class="phbadge" id="{sid}-bd"><span>{s["badge"]}</span></div>' if s.get("badge") else ""))
    tw = [f'tl.fromTo("#{sid}-ph", {{y:900, rotation:6}}, {{y:0, rotation:0, duration:0.6, ease:"power4.out"}}, {t0});']
    # badge: a small dated pill above the labels for the whole phone scene (e.g. «Ціни станом на 23.12.2026»)
    if s.get("badge"):
        tw.append(f'tl.fromTo("#{sid}-bd", {{opacity:0, y:-12}}, {{opacity:1, y:0, duration:0.35, ease:"power2.out"}}, {round(t0 + 0.3, 3)});')
    for i, sh in enumerate(shots):
        if not sh["src"].endswith((".mp4", ".webm", ".mov")) and sh.get("scroll"):
            en = shots[i + 1]["t"] if i + 1 < len(shots) else t0 + dur
            tw.append(f'tl.fromTo("#{sid}-i{i}", {{y:0}}, {{y:{-sh["scroll"] * PHONE_SCALE}, duration:{round(en - sh["t"] - 0.6, 2)}, ease:"power1.inOut"}}, {sh["t"] + 0.4});')
    for i, tp in enumerate(s.get("taps", [])):
        tw.append(f'tl.fromTo("#{sid}-tap{i}", {{scale:0.2, opacity:0.95}}, {{scale:1.4, opacity:0, duration:0.5, ease:"power2.out", immediateRender:false}}, {tp["t"]});')
    for i, dg in enumerate(s.get("drags", [])):   # mouse down at +0.37 s, eased move for dur, up, fade
        t, d = dg["t"], dg["dur"]
        dx, dy = round((dg["x1"] - dg["x0"]) * PHONE_SCALE), round((dg["y1"] - dg["y0"]) * PHONE_SCALE)
        tw.append(f'tl.fromTo("#{sid}-fg{i}", {{opacity:0, scale:1.4, x:0, y:0}}, {{opacity:1, scale:1, duration:0.2, ease:"power2.out", immediateRender:false}}, {round(t + 0.17, 3)});')
        tw.append(f'tl.to("#{sid}-fg{i}", {{x:{dx}, y:{dy}, duration:{d}, ease:"power1.inOut"}}, {round(t + 0.37, 3)});')
        tw.append(f'tl.to("#{sid}-fg{i}", {{opacity:0, scale:0.7, duration:0.25}}, {round(t + 0.37 + d + 0.1, 3)});')
    for i, zm in enumerate(s.get("zooms", [])):
        ox, oy = zm["x"] * PHONE_SCALE, zm["y"] * PHONE_SCALE
        fx, fy = (W - PHONE_W) / 2 + ox, PHONE_TOP + oy
        sc = zm["scale"]; tx, ty = (W / 2 - fx * sc, zm.get("ty", 880) - fy * sc) if sc != 1 else (0, 0)
        tw.append(f'tl.to("#{sid}-cam", {{scale:{sc}, x:{round(tx)}, y:{round(ty)}, transformOrigin:"0px 0px", '
                  f'duration:{zm.get("dur", 0.5)}, ease:"power3.inOut"}}, {zm["t"]});')
    lbs = s.get("labels", [])
    for i, lb in enumerate(lbs):
        end = lbs[i + 1]["t"] if i + 1 < len(lbs) else t0 + dur
        tw.append(f'tl.fromTo("#{sid}-lb{i}", {{y:-30, opacity:0, scale:0.9}}, {{y:0, opacity:1, scale:1, duration:0.35, ease:"back.out(2)"}}, {lb["t"]});')
        tw.append(f'tl.to("#{sid}-lb{i}", {{opacity:0, duration:0.15}}, {round(end - 0.2, 3)});')
    return inner, tw


def sc_card(sid, s, t0, dur):
    big, st = s.get("big"), s.get("stamp")
    top = s.get("items_top", 640)
    parts = [f'<div class="hl" id="{sid}-hl">{headline_html(s["headline"])}</div>']
    if big:
        parts.append(f'<div class="big" id="{sid}-big"' + (f' style="top:{s["big_top"]}px"' if s.get("big_top") else "") + '>'
                     + (f'<div class="big-old" id="{sid}-old"><span>{big["old"]}</span><i id="{sid}-strike"></i></div>' if big.get("old") else "")
                     + f'<div class="big-v" id="{sid}-bv">{big["value"]}<small>{big.get("unit", "")}</small></div>'
                     + (f'<div class="big-tag" id="{sid}-tag">{big["tag"]}</div>' if big.get("tag") else "")
                     + (f'<div class="big-also" id="{sid}-also">{big["also"]["text"]}</div>' if big.get("also") else "") + '</div>')
    pp = s.get("people")                     # a row of person icons from frame 0; `lit` of them light up at `at`
    if pp:
        n, lit = pp.get("count", 10), pp.get("lit", 0)
        figs = "".join(f'<i id="{sid}-p{i}">{icons("{i:user}")}</i>' for i in range(n))
        parts.append(f'<div class="ppl" id="{sid}-ppl" style="top:{pp.get("top", 560)}px">{figs}</div>'
                     + (f'<div class="ppl-lab" id="{sid}-pl" style="top:{pp.get("top", 560) + 2 * 190 - 20}px">{pp["label"]}</div>' if pp.get("label") else ""))
    if st:
        parts.append(f'<div class="stamp card-stamp" id="{sid}-st"' + (f' style="top:{st["top"]}px"' if st.get("top") else "") + f'>{st["text"]}</div>')
    fcls = {"xl": "fact xl", True: "fact lg"}.get(s.get("large"), "fact")
    for i, it in enumerate(s.get("items", [])):
        parts.append(f'<div class="{fcls}" id="{sid}-f{i}" style="top:{top + i * s.get("items_gap", 158)}px"><b>{icons(it.get("icon", ""))}</b><span>{icons(it["text"])}</span></div>')
    nt = s.get("note")                       # a small line under the items (e.g. «для родин, які мають на неї право · skat.dk»)
    if nt:
        parts.append(f'<div class="card-note" id="{sid}-nt" style="top:{nt.get("top", top + len(s.get("items", [])) * s.get("items_gap", 158) + 10)}px">{nt["text"]}</div>')
    inner = f'<div id="{sid}-in" class="fill navy grad">{"".join(parts)}</div>'
    tw = hl_tweens(f"#{sid}-hl", t0)
    if pp:
        for i in range(n):                   # all figures pop in from the first frames (grey), then light up one by one
            tw.append(f'tl.fromTo("#{sid}-p{i}", {{scale:0.3, opacity:0}}, {{scale:1, opacity:1, duration:0.35, ease:"back.out(2)"}}, {t0 + 0.05 + i * 0.07});')
        for i in range(lit):
            tw.append(f'tl.to("#{sid}-p{i}", {{color:"{YELLOW}", scale:1.12, duration:0.18, ease:"power2.out"}}, {pp["t"] + i * 0.11});')
            tw.append(f'tl.to("#{sid}-p{i}", {{scale:1, duration:0.2}}, {pp["t"] + i * 0.11 + 0.18});')
        if pp.get("label"):
            tw.append(f'tl.fromTo("#{sid}-pl", {{opacity:0}}, {{opacity:1, duration:0.35}}, {pp["t"] + lit * 0.11 + 0.1});')
    if nt:
        tw.append(f'tl.fromTo("#{sid}-nt", {{opacity:0}}, {{opacity:1, duration:0.4}}, {nt["t"]});')
    if big:
        tw.append(f'tl.fromTo("#{sid}-bv", {{scale:0.4, opacity:0}}, {{scale:1, opacity:1, duration:0.45, ease:"back.out(2.2)"}}, {big["t"]});')
        if big.get("tag"):
            tw.append(f'tl.fromTo("#{sid}-tag", {{y:30, opacity:0}}, {{y:0, opacity:1, duration:0.35, ease:"power3.out"}}, {big["t"] + 0.35});')
        if big.get("also"):                  # a second, smaller grey figure shown next to the big one, never struck out
            tw.append(f'tl.fromTo("#{sid}-also", {{y:24, opacity:0}}, {{y:0, opacity:1, duration:0.35, ease:"power3.out"}}, {big["also"].get("t", big["t"] + 1.0)});')
        if big.get("old"):
            to = big.get("t_old", big["t"] + 1.0)
            tw.append(f'tl.fromTo("#{sid}-old", {{y:-30, opacity:0}}, {{y:0, opacity:1, duration:0.3, ease:"power3.out"}}, {to});')
            tw.append(f'tl.fromTo("#{sid}-strike", {{scaleX:0}}, {{scaleX:1, duration:0.35, ease:"power2.inOut"}}, {to + 0.45});')
    if st:
        tw.append(f'tl.fromTo("#{sid}-st", {{scale:2.4, opacity:0, rotation:-16}}, {{scale:{st.get("scale", 1)}, opacity:1, rotation:-8, duration:0.28, ease:"power4.in"}}, {st["t"]});')
    for i, it in enumerate(s.get("items", [])):
        if s.get("preview") and it["t"] > t0 + 0.2 + i * 0.1 + 0.5:   # every later item shows dimmed from the first frames, lights up when the voice names it
            tw.append(f'tl.fromTo("#{sid}-f{i}", {{x:-80, opacity:0}}, {{x:0, opacity:0.3, duration:0.4, ease:"power3.out"}}, {round(t0 + 0.2 + i * 0.1, 3)});')
            tw.append(f'tl.to("#{sid}-f{i}", {{opacity:1, scale:1.04, duration:0.25, ease:"power2.out"}}, {it["t"]});')
            tw.append(f'tl.to("#{sid}-f{i}", {{scale:1, duration:0.2}}, {round(it["t"] + 0.25, 3)});')
        else:
            tw.append(f'tl.fromTo("#{sid}-f{i}", {{x:-80, opacity:0}}, {{x:0, opacity:1, duration:0.4, ease:"back.out(1.8)"}}, {it["t"]});')
    return inner, tw


def sc_week(sid, s, t0, dur):
    """A work week filling up to N hours: stacked bars Mon–Fri (segments = kinds of activity), a big number, a legend,
    then fact pills (steps) one after another; a step may strike out one day (missed day)."""
    segs = s["segments"]                       # [{"label","h","color"}] hours per day per kind
    days = s.get("days", ["Пн", "Вт", "Ср", "Чт", "Пт"])
    per_day = sum(g["h"] for g in segs)
    base, maxh = s.get("base", 1300), s.get("max_h", 470)
    pxh = maxh / per_day
    colw, gap = 128, 50
    x0 = (W - (len(days) * colw + (len(days) - 1) * gap)) / 2
    parts = [f'<div class="wk-pill" id="{sid}-pill">{s.get("pill", "")}</div>' if s.get("pill") else "",
             f'<div class="hl wk-hl" id="{sid}-hl">{headline_html(s["headline"])}</div>',
             f'<div class="wk-big" id="{sid}-big"><span class="wk-n">{s["big"]}</span><span class="wk-u">{s.get("unit", "")}</span></div>',
             '<div class="wk-leg" id="' + sid + '-leg">' + s.get("legend_lead", "") + "".join(
                 f'<span><i style="background:{g["color"]}"></i>{g["label"]}</span>' for g in segs) + '</div>']
    for di, dname in enumerate(days):
        x = x0 + di * (colw + gap); y = base
        for gi, g in enumerate(segs):
            h = g["h"] * pxh
            parts.append(f'<div class="wk-seg wk-d{di}" id="{sid}-d{di}g{gi}" style="left:{x}px;top:{y - h}px;width:{colw}px;height:{h - 6}px;background:{g["color"]}"></div>')
            y -= h
        parts.append(f'<div class="wk-day" style="left:{x}px;top:{base + 8}px;width:{colw}px">{dname}</div>')
    miss = s.get("miss")                       # {"at", "day": index, "tag": "−kr"}
    if miss:
        mx = x0 + miss["day"] * (colw + gap)
        parts.append(f'<div class="wk-x" id="{sid}-x" style="left:{mx - 20}px;top:{base - maxh - 10}px;width:{colw + 40}px;height:{maxh + 20}px">✕</div>')
        if miss.get("tag"):
            parts.append(f'<div class="wk-tag" id="{sid}-xt" style="left:{mx - 40}px;top:{base - 120}px;width:{colw + 80}px">{miss["tag"]}</div>')
    top = s.get("steps_top", 1390)
    for i, st in enumerate(s.get("steps", [])):
        hh = f';height:{st["h"]}px' if st.get("h") else ""   # a three-line step needs a taller box (layout_check.py)
        parts.append(f'<div class="fact" id="{sid}-f{i}" style="top:{top}px{hh}"><b>{st.get("icon", "")}</b><span>{st["text"]}</span></div>')
    inner = f'<div id="{sid}-in" class="fill navy grad">{"".join(parts)}</div>'
    first = t0 == 0
    tw = [] if first else hl_tweens(f"#{sid}-hl", t0)
    # frame 0 already shows who and how much; movement = the big number breathes, the week fills day by day
    tw.append(f'tl.fromTo("#{sid}-big", {{scale:0.92}}, {{scale:1.05, duration:0.6, yoyo:true, repeat:3, ease:"sine.inOut"}}, {t0});')
    for di in range(len(days)):
        for gi in range(len(segs)):
            tw.append(f'tl.fromTo("#{sid}-d{di}g{gi}", {{scaleY:0, transformOrigin:"50% 100%"}}, {{scaleY:1, duration:0.28, ease:"power2.out"}}, {round(t0 + 0.05 + di * 0.42 + gi * 0.13, 3)});')
    tw.append(f'tl.fromTo("#{sid}-leg", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:0.4}}, {t0 + s.get("legend_delay", 0.6)});')
    steps = s.get("steps", [])
    for i, st in enumerate(steps):
        tw.append(f'tl.fromTo("#{sid}-f{i}", {{x:-80, opacity:0}}, {{x:0, opacity:1, duration:0.4, ease:"back.out(1.8)"}}, {st["t"]});')
        if i + 1 < len(steps):
            tw.append(f'tl.to("#{sid}-f{i}", {{opacity:0, x:80, duration:0.25}}, {round(steps[i + 1]["t"] - 0.25, 3)});')
    if miss:
        mt = miss["t"]
        tw.append(f'tl.to(".wk-d{miss["day"]}", {{opacity:0.22, duration:0.3}}, {mt});')
        tw.append(f'tl.fromTo("#{sid}-x", {{scale:2.2, opacity:0}}, {{scale:1, opacity:1, duration:0.28, ease:"power4.in"}}, {mt + 0.1});')
        if miss.get("tag"):
            tw.append(f'tl.fromTo("#{sid}-xt", {{y:20, opacity:0}}, {{y:0, opacity:1, duration:0.3, ease:"back.out(2)"}}, {mt + 0.35});')
    return inner, tw


def sc_pic(sid, s, t0, dur):
    """An illustration as the background (top kept calm for the headline), fact pills and/or tags pinned to the picture."""
    parts = [f'<img class="bg" id="{sid}-img" src="assets/img/{s["img"]}.jpg">',
             f'<div class="hl" id="{sid}-hl"' + (f' style="top:{s["hl_top"]}px"' if s.get("hl_top") else "") + f'>{headline_html(s["headline"])}</div>']
    if s.get("sub"):
        parts.append(f'<div class="pic-sub" id="{sid}-sub"' + (f' style="top:{s["sub_top"]}px"' if s.get("sub_top") else "") + f'>{s["sub"]}</div>')
    top = s.get("items_top", 640)
    for i, it in enumerate(s.get("items", [])):
        parts.append(f'<div class="fact" id="{sid}-f{i}" style="top:{top + i * s.get("items_gap", 158)}px"><b>{icons(it.get("icon", ""))}</b><span>{icons(it["text"])}</span></div>')
    for i, tg in enumerate(s.get("tags", [])):     # {"at","x","y","label","value"}: a price tag pointing down at (x, y)
        parts.append(f'<div class="pic-tag" id="{sid}-t{i}" style="left:{tg["x"] - 170}px;top:{tg["y"]}px">'
                     f'<small>{tg["label"]}</small><b>{tg["value"]}</b><i></i></div>')
    nt = s.get("note")
    if nt:
        parts.append(f'<div class="card-note pic-note" id="{sid}-nt" style="top:{nt.get("top", 1420)}px' + (";right:540px;text-align:left;font-size:48px" if nt.get("left") else "") + f'">{nt["text"]}</div>')
    inner = f'<div id="{sid}-in" class="fill paper">{"".join(parts)}</div>'
    tw = [f'tl.fromTo("#{sid}-img", {{scale:1.0}}, {{scale:1.04, duration:{dur}, ease:"none"}}, {t0});']
    tw += hl_tweens(f"#{sid}-hl", t0)
    if s.get("sub"):
        tw.append(f'tl.fromTo("#{sid}-sub", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:0.4}}, {t0 + 0.35});')
    for i, it in enumerate(s.get("items", [])):
        tw.append(f'tl.fromTo("#{sid}-f{i}", {{x:-80, opacity:0}}, {{x:0, opacity:1, duration:0.4, ease:"back.out(1.8)"}}, {it["t"]});')
    for i, tg in enumerate(s.get("tags", [])):
        tw.append(f'tl.fromTo("#{sid}-t{i}", {{y:-40, opacity:0, scale:0.8}}, {{y:0, opacity:1, scale:1, duration:0.4, ease:"back.out(2.2)"}}, {tg["t"]});')
    if nt:
        tw.append(f'tl.fromTo("#{sid}-nt", {{opacity:0}}, {{opacity:1, duration:0.4}}, {nt["t"]});')
    return inner, tw


def sc_cta(sid, s, t0, dur):
    inner = (f'<div id="{sid}-in" class="fill navy cta">'
             f'<div class="cta-mark" id="{sid}-mk">Активні Українці <span class="flags">🇺🇦🇩🇰</span></div>'
             f'<div class="cta-line" id="{sid}-l1"' + (f' style="font-size:{s["line_size"]}px"' if s.get("line_size") else "") + f'>{s.get("line", "Відкрий застосунок у")}</div>'
             f'<div class="cta-handle" id="{sid}-hd">@ActiveUkrainians_bot</div>'
             f'<div class="cta-btn{" long" if len(s.get("button", "")) > 24 else ""}" id="{sid}-bt">{s.get("button", "Відкрити застосунок")}</div>'
             f'<div class="tap" id="{sid}-tap" style="left:{W / 2 - 60}px;top:{860 - 60}px"></div>'
             f'<div class="stripe"><i></i><b></b></div></div>')
    tw = [f'tl.fromTo("#{sid}-mk", {{opacity:0, y:-20}}, {{opacity:1, y:0, duration:0.4}}, {t0 + 0.1});',
          f'tl.fromTo("#{sid}-l1", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:0.4, ease:"power3.out"}}, {t0 + 0.15});',
          f'tl.fromTo("#{sid}-hd", {{opacity:0, scale:0.8}}, {{opacity:1, scale:1, duration:0.5, ease:"back.out(2)"}}, {t0 + 0.35});',
          f'tl.fromTo("#{sid}-bt", {{opacity:0, y:40}}, {{opacity:1, y:0, duration:0.45, ease:"power3.out"}}, {t0 + 0.6});',
          f'tl.fromTo("#{sid}-tap", {{scale:0.2, opacity:0.9}}, {{scale:1.5, opacity:0, duration:0.6}}, {t0 + 1.6});',
          f'tl.fromTo("#{sid}-bt", {{scale:1}}, {{scale:0.95, duration:0.1, yoyo:true, repeat:1}}, {t0 + 1.6});',
          f'tl.fromTo("#{sid}-in .stripe", {{scaleX:0}}, {{scaleX:1, duration:0.8, ease:"power3.out"}}, {t0});']
    return inner, tw


def sc_split(sid, s, t0, dur):
    parts = []
    if s.get("mark", True):
        parts.append(f'<div class="sp-mark" id="{sid}-mk">Активні Українці</div>')
    for i, b in enumerate(s["blocks"][:2]):
        lines = "".join(f"<span>{ln}</span>" for ln in b["text"].split("\n"))
        parts.append(f'<div class="sp-blk sp-{i}" id="{sid}-b{i}"><i id="{sid}-i{i}">{icons(b["icon"])}</i>'
                     + (f'<div class="sp-k">{b["kicker"]}</div>' if b.get("kicker") else "")
                     + f'<div class="sp-t" style="font-size:{b.get("size", 104)}px">{lines}</div></div>')
    inner = f'<div id="{sid}-in" class="fill navy grad">{"".join(parts)}</div>'
    tw = [f'tl.fromTo("#{sid}-i{i}", {{scale:1}}, {{scale:1.14, duration:0.22, yoyo:true, repeat:1, ease:"power2.out"}}, {t0 + 0.6 + 0.25 * i});'
          for i in range(min(2, len(s["blocks"])))]
    return inner, tw


SCENES = {"split": sc_split, "card": sc_card, "illus": sc_illus, "wall": sc_wall, "chats": sc_chats, "tabs": sc_tabs, "chips": sc_chips, "phone": sc_phone, "cta": sc_cta, "week": sc_week, "pic": sc_pic}


# ---------------------------------------------------------------- captions
def captions(words, groups, lead, total, low=(), nocap_before=0, shift=()):
    """low: (t0, t1) windows (phone scenes) where captions sit low, off the app content.
    shift: (t0, t1, dy) windows — a scene's "cap_dy" moves its captions dy px down (e.g. off a face in the picture).
    nocap_before: word index — caption groups made only of earlier words are left out (the hook headline already says them)."""
    out, tw = [], []
    for gi, g in enumerate(groups):
        if max(g) < nocap_before:
            continue
        ws = [words[i] for i in g]
        s = round(lead + ws[0]["s"] - 0.08, 3)
        nxt = round(lead + words[groups[gi + 1][0]]["s"] - 0.08, 3) if gi + 1 < len(groups) else round(lead + ws[-1]["e"] + 0.6, 3)
        e = min(nxt, total)
        spans = " ".join(f'<span class="w" id="w{i}">{esc(words[i]["w"])}</span>' for i in g)
        lo = " low" if any(t0 <= s + 0.1 < t1 for t0, t1 in low) else ""
        dy = next((d for t0, t1, d in shift if t0 <= s + 0.1 < t1), 0)
        st = f' style="top:{(1500 if lo else 1030) + dy}px"' if dy else ""
        out.append(f'<div class="cap clip{lo}"{st} id="g{gi}" data-start="{max(0.05, s)}" data-duration="{round(e - max(0.05, s), 3)}" '
                   f'data-track-index="3"><div class="cap-in" id="g{gi}-in">{spans}</div></div>')
        tw.append(f'tl.fromTo("#g{gi}-in", {{y:24, scale:0.94}}, {{y:0, scale:1, duration:0.16, ease:"back.out(2)"}}, {max(0.05, s)});')
        for i in g:
            ws_, we_ = round(lead + words[i]["s"], 3), round(lead + words[i]["e"], 3)
            tw.append(f'tl.fromTo("#w{i}", {{color:"#ffffff", opacity:0.62, scale:1}}, {{color:"{YELLOW}", opacity:1, scale:1.1, duration:0.06}}, {ws_});')
            tw.append(f'tl.to("#w{i}", {{color:"#ffffff", opacity:1, scale:1, duration:0.08}}, {we_});')
    return f'<div id="captions" class="captions" data-track-kind="captions">{"".join(out)}</div>', tw


TEMPLATE = """<!doctype html>
<html lang="uk">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
@font-face { font-family: "Manrope"; src: url("assets/fonts/Manrope-ExtraBold.ttf"); font-weight: 800; }
@font-face { font-family: "Manrope"; src: url("assets/fonts/Manrope-SemiBold.ttf"); font-weight: 600; }
* { margin:0; padding:0; box-sizing:border-box; }
html, body { width:1080px; height:1920px; overflow:hidden; background:#0b1b3a; }
#root { position:relative; width:1080px; height:1920px; overflow:hidden; font-family:"Manrope", sans-serif; color:#fff; }
.scene { position:absolute; inset:0; overflow:hidden; }
.fill { position:absolute; inset:0; }
.navy { background:#0b1b3a; } .paper { background:#f6f1e7; }
.grad { background: radial-gradient(120% 70% at 50% 30%, #17336b 0%, #0b1b3a 70%); }
.bg { position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; }
.shade { position:absolute; inset:0; background: linear-gradient(180deg, rgba(11,27,58,0.0) 0%, rgba(11,27,58,0.0) 45%, rgba(11,27,58,0.55) 100%); }
.hl { position:absolute; left:150px; right:150px; top:300px; text-align:center; }
.hl-line { overflow:hidden; padding:6px 0; }
.hl-line span { display:inline-block; font-weight:800; font-size:86px; line-height:1.05; letter-spacing:-0.02em; color:#0b1b3a; }
.scene-illus .hl-line span, .scene-chips .hl-line span, .scene-chats .hl-line span { color:#0b1b3a; }
.scene-chats .hl-line span { color:#fff; }
.hl em { font-style:normal; color:#0057b7; }
.scene-chats .hl em { color:#ffd500; }
.sub { position:absolute; left:100px; right:100px; top:560px; text-align:center; font-weight:700; font-size:54px; line-height:1.15; color:#0b1b3a; }
.wall { position:absolute; left:-200px; right:-200px; top:560px; transform:rotate(-8deg); }
.wall-row { white-space:nowrap; margin:18px 0; }
.wall-row span { display:inline-block; font-weight:800; font-size:58px; color:#0b1b3a; background:#fff; border:3px solid #0b1b3a;
  border-radius:16px; padding:10px 26px; margin-right:22px; }
.wall-row:nth-child(3n) span { background:#ffd500; } .wall-row:nth-child(3n+1) span { background:#e9eef8; }
.bub { position:absolute; max-width:600px; font-weight:600; font-size:48px; line-height:1.2; color:#0b1b3a; background:#fff;
  border-radius:34px 34px 34px 8px; padding:22px 30px; box-shadow:0 12px 30px rgba(0,0,0,.25); }
.bub.poster { background:#ffd500; border-radius:18px; font-weight:800; }
.stamp { position:absolute; left:250px; top:700px; font-weight:800; font-size:150px; color:#c8102e; border:12px solid #c8102e;
  border-radius:24px; padding:6px 40px; letter-spacing:0.06em; background:rgba(246,241,231,0.85); }
.browser { position:absolute; left:60px; right:60px; top:620px; height:1180px; background:#fff; border-radius:28px;
  box-shadow:0 30px 60px rgba(11,27,58,.25); overflow:hidden; border:4px solid #0b1b3a; }
.tabs { display:flex; background:#dfe5f0; padding:14px 10px 0; height:96px; overflow:hidden; }
.tab { --tw:150px; flex:none; width:var(--tw); overflow:hidden; white-space:nowrap; font-weight:600; font-size:28px; color:#0b1b3a;
  background:#fff; border-radius:16px 16px 0 0; margin-right:6px; padding:22px 14px; }
.page { position:relative; height:100%; }
.price { position:absolute; font-weight:800; font-size:64px; color:#0b1b3a; background:#ffd500; border-radius:20px; padding:12px 28px; }
.chips { position:absolute; left:80px; right:80px; top:600px; display:flex; flex-wrap:wrap; gap:22px; justify-content:center; }
.scene-chips .bg { top:140px; }
.chip { font-weight:800; font-size:50px; color:#0b1b3a; background:#fff; border-radius:999px; padding:18px 38px; box-shadow:0 10px 24px rgba(0,0,0,.2); }
.phone-cam { position:absolute; inset:0; }
.phone { position:absolute; left:{{PHL}}px; top:{{PHT}}px; width:{{PHW}}px; height:{{PHH}}px; border-radius:76px; background:#05070d;
  padding:18px; box-shadow:0 40px 90px rgba(0,0,0,.55), 0 0 0 3px #2a3550; }
.screen { position:relative; width:100%; height:100%; border-radius:60px; overflow:hidden; background:#fff; }
.scr { position:absolute; left:0; top:0; width:100%; height:auto; }
.phfade { position:absolute; left:-120px; right:-120px; height:2400px; background:linear-gradient(rgba(9,26,56,0), #091a38 40px); }
.scrimg { position:absolute; inset:0; } .scrimg img { position:absolute; left:0; top:0; width:100%; height:auto; }
.finger { position:absolute; width:76px; height:76px; border-radius:50%; background:rgba(255,213,0,.45); border:5px solid #ffd500; box-shadow:0 4px 14px rgba(0,0,0,.25); opacity:0; }
.tap { position:absolute; width:120px; height:120px; border-radius:50%; background:rgba(255,213,0,.55); border:6px solid #ffd500; opacity:0; }
.labels { position:absolute; left:0; right:0; top:330px; text-align:center; }
.phbadge { position:absolute; left:0; right:0; top:215px; text-align:center; }
.phbadge span { display:inline-block; padding:12px 30px; border-radius:40px; background:rgba(255,255,255,0.14); color:#fff; font-size:48px; font-weight:600; letter-spacing:0.5px; }
.ilbadge span { background:#0b1b3a; color:#fff; line-height:1.2; box-shadow:0 8px 24px rgba(11,27,58,.25); }
.label { position:absolute; left:0; right:0; text-align:center; opacity:0; }
.label span { display:inline-block; font-weight:800; font-size:70px; line-height:1.08; color:#fff; background:#0b1b3a; border-radius:26px; padding:16px 34px; box-shadow:0 14px 34px rgba(0,0,0,.45); max-width:780px; }
.label em { font-style:normal; color:#ffd500; }
.ico { width:0.9em; height:0.9em; vertical-align:-0.1em; margin-right:0.22em; }
.scene-week .hl-line span { color:#fff; font-size:72px; } .scene-week .hl em { color:#ffd500; }
.scene-pic .hl { top:150px; left:60px; right:60px; } .scene-pic .hl-line span { font-size:78px; }
.scene-card .hl { top:250px; } .scene-card .hl-line span { color:#fff; font-size:80px; } .scene-card .hl em { color:#ffd500; }
.fact { position:absolute; left:90px; right:90px; height:134px; display:flex; align-items:center; gap:26px; background:#fff; border-radius:30px;
  padding:0 36px; box-shadow:0 14px 34px rgba(0,0,0,.35); }
.fact b { font-size:58px; line-height:1; } .fact span { font-weight:800; font-size:48px; line-height:1.1; color:#0b1b3a; }
.fact em { font-style:normal; color:#0057b7; }
.fact.lg { left:60px; right:60px; height:180px; border-radius:36px; gap:30px; padding:0 40px; }
.fact.lg b { font-size:76px; } .fact.lg span { font-size:60px; line-height:1.08; }
.fact.xl { left:50px; right:50px; height:230px; border-radius:40px; gap:34px; padding:0 44px; }
.fact.xl b { font-size:90px; } .fact.xl span { font-size:66px; line-height:1.06; }
.big { position:absolute; left:0; right:0; top:560px; text-align:center; }
.big-old { position:relative; display:inline-block; font-weight:800; font-size:84px; color:rgba(255,255,255,.55); margin-bottom:10px; }
.big-old i { position:absolute; left:-12px; right:-12px; top:52%; height:12px; background:#c8102e; border-radius:6px; transform-origin:left; }
.big-v { font-weight:800; font-size:170px; line-height:1; color:#ffd500; letter-spacing:-0.03em; }
.big-v small { font-size:70px; color:#fff; margin-left:16px; letter-spacing:0; }
.big-also { margin-top:30px; font-weight:700; font-size:52px; line-height:1.25; color:rgba(255,255,255,.72); }
.big-tag { display:inline-block; margin-top:28px; font-weight:800; font-size:48px; color:#0b1b3a; background:#fff; border-radius:999px; padding:12px 34px; }
.ppl { position:absolute; left:120px; right:120px; display:flex; flex-wrap:wrap; justify-content:center; gap:30px 30px; }
.ppl i { display:block; width:140px; height:160px; color:rgba(255,255,255,.34); }
.ppl i svg { width:140px; height:160px; stroke-width:2.2; }
.ppl-lab { position:absolute; left:0; right:0; text-align:center; font-weight:700; font-size:48px; color:rgba(255,255,255,.75); }
.card-note { position:absolute; left:90px; right:90px; text-align:center; font-weight:600; font-size:48px; line-height:1.2; color:rgba(255,255,255,.9); }
.wk-pill { position:absolute; left:0; right:0; margin:0 auto; width:max-content; top:150px; font-weight:800; font-size:48px; color:#0b1b3a; background:#ffd500; border-radius:999px; padding:10px 34px; }
.wk-hl { top:250px; left:60px; right:60px; }
.wk-big { position:absolute; left:0; right:0; top:390px; text-align:center; white-space:nowrap; }
.wk-n { font-weight:800; font-size:230px; line-height:1; color:#ffd500; letter-spacing:-0.04em; }
.wk-u { font-weight:800; font-size:64px; color:#fff; margin-left:18px; }
.wk-leg { position:absolute; left:40px; right:40px; top:690px; display:flex; justify-content:center; flex-wrap:wrap; gap:10px 26px; font-weight:700; font-size:48px; color:#fff; }
.wk-leg span { display:flex; align-items:center; gap:10px; } .wk-leg i { width:34px; height:34px; border-radius:8px; display:inline-block; }
.wk-seg { position:absolute; border-radius:14px; }
.wk-day { position:absolute; text-align:center; font-weight:800; font-size:48px; color:rgba(255,255,255,.85); }
.wk-x { position:absolute; display:flex; align-items:center; justify-content:center; font-size:230px; font-weight:800; color:#ff4d5e; }
.wk-tag { position:absolute; text-align:center; font-weight:800; font-size:48px; color:#fff; background:#c8102e; border-radius:999px; padding:8px 0; }
.pic-sub { position:absolute; left:80px; right:80px; top:520px; text-align:center; font-weight:800; font-size:48px; color:#0b1b3a; }
.pic-tag { position:absolute; width:340px; display:flex; flex-direction:column; align-items:center; background:#fff; border-radius:28px; padding:14px 0 16px; box-shadow:0 10px 30px rgba(11,27,58,.25); }
.pic-tag small { font-weight:700; font-size:48px; color:#0b1b3a; } .pic-tag b { font-weight:800; font-size:50px; color:#0057b7; white-space:nowrap; }
.pic-tag i { position:absolute; bottom:-18px; left:150px; width:40px; height:40px; background:#fff; transform:rotate(45deg); border-radius:6px; z-index:-1; }
.pic-note { color:#0b1b3a; background:rgba(246,241,231,.92); border-radius:20px; padding:10px 20px; }
.card-stamp { left:0; right:0; margin:0 auto; width:max-content; top:600px; }
.cta { display:flex; flex-direction:column; align-items:center; }
.sp-mark { position:absolute; left:0; right:0; top:250px; text-align:center; font-weight:800; font-size:56px; color:#ffd500; letter-spacing:1px; }
.sp-blk { position:absolute; left:56px; right:56px; height:510px; border-radius:48px; display:flex; flex-direction:column; align-items:center;
  justify-content:center; text-align:center; color:#0b1b3a; box-shadow:0 18px 50px rgba(0,0,0,.35); padding:0 40px; }
.sp-0 { top:430px; background:#fff; } .sp-1 { top:980px; background:#ffd500; }
.sp-blk i { display:block; width:118px; height:118px; margin-bottom:18px; } .sp-blk i svg { width:118px; height:118px; }
.sp-0 i { color:#0057b7; } .sp-1 i { color:#0b1b3a; }
.sp-k { font-weight:800; font-size:62px; line-height:1.1; margin-bottom:14px; }
.sp-t { font-weight:900; line-height:1.02; } .sp-t span { display:block; }
.sp-0 .sp-t { color:#0057b7; }
.cta-mark { margin-top:300px; font-weight:800; font-size:52px; color:#ffd500; }
.cta-line { margin-top:70px; font-weight:800; font-size:84px; color:#fff; }
.cta-handle { margin-top:30px; font-weight:800; font-size:72px; color:#0b1b3a; background:#ffd500; border-radius:28px; padding:18px 40px; }
.cta-btn { position:absolute; top:800px; font-weight:800; font-size:54px; color:#fff; background:#2aabee; border-radius:999px; padding:30px 70px; }
.cta-btn.long { max-width:820px; font-size:48px; line-height:1.15; text-align:center; border-radius:60px; padding:26px 56px; }
.stripe { position:absolute; left:0; right:0; bottom:0; height:22px; display:flex; transform-origin:left; }
.stripe i { flex:1; background:#0057b7; } .stripe b { flex:1; background:#ffd500; }
.captions { position:absolute; left:0; right:0; top:0; height:1920px; z-index:50; pointer-events:none; }
.cap { position:absolute; left:0; right:0; top:1030px; height:220px; display:flex; align-items:flex-end; justify-content:center; }
.cap.low { top:1500px; }
.cap-in { max-width:880px; text-align:center; font-weight:800; font-size:60px; line-height:1.18; padding:12px 24px;
  background:rgba(11,27,58,0.88); border-radius:28px; box-shadow:0 10px 30px rgba(0,0,0,.35); }
.w { display:inline-block; margin:0 0.13em; color:#fff; opacity:0.62; -webkit-text-stroke: 8px #0b1b3a; paint-order: stroke fill; }
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{{TOTAL}}" data-width="1080" data-height="1920">
{{BODY}}
</div>
<script>
const tl = gsap.timeline({ paused: true });
{{JS}}
window.__timelines["main"] = tl;
tl.seek(0);
</script>
</body>
</html>
"""
PH_H = round(844 * PHONE_SCALE)
TEMPLATE = (TEMPLATE.replace("{{PHL}}", str(round((W - PHONE_W) / 2 - 18))).replace("{{PHT}}", str(PHONE_TOP - 18))
            .replace("{{PHW}}", str(PHONE_W + 36)).replace("{{PHH}}", str(PH_H + 36)))

if __name__ == "__main__":
    build(sys.argv[1])
