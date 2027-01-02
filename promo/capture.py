"""Record real mini-app screens for the promo phone scenes — no stand access, no tokens.

Serves a read-only copy of the au-miniapp frontend (public/ only, never its .env) with PHP's built-in server,
stubs Telegram.WebApp, answers every /api/v1/* call from local mock payloads built from real price dumps
(promo/capture_data/*.json, read from the content API on 2026-12-21), drives the screen with a small action DSL
and records it with the CDP screencast → constant-30-fps MP4 (780×1688, i.e. a 390×844 phone at 2×).

  promo/.venv/bin/python promo/capture.py promo/pilots/03-travel          # every shot in capture.json
  promo/.venv/bin/python promo/capture.py promo/pilots/03-travel travel   # one shot

<pilot>/capture.json: {"shots": {"travel": {"route": "/travel", "actions": [...]}, ...}}
actions: {"wait": s} · {"scroll": px, "dur": s} · {"tap": "css selector" | [x, y], "nth": 0, "frame": iframe css, "silent": bool}
         · {"type": "text", "sel": css} · {"select": [css, value]} · {"eval": js} · {"key": k} · {"focus": [x, y]}
         · {"drag": [x0, y0, x1, y1] | "js returning [x0,y0,x1,y1] or null (evaluated in `frame`)", "frame": css, "dur": s}
           — a finger drag with mouse events; recorded as "drags" [{t, dur, x0, y0, x1, y1}] for compose's finger dot
shot keys (prod): route, settle, css, pre (css | {eval} | {frame,sel} | {until,…}), still, block (URL globs answered {"ok":true}), file (local page instead)
  pre items: "css" (click) · {"frame": css, "sel": css} (click inside the game iframe)
             · {"frame": css, "until": js, "retry": css, "tries": n} (click `retry` in the frame until `until` is truthy, e.g. a new deal)
spec/shot "fullscreen": true — Telegram's full-screen mode (Bot API 8.0, ios): a test TelegramWebviewProxy answers
  web_app_request_fullscreen with the same events Telegram sends, so the app runs its own full-screen layout. Nothing is drawn.
Writes <pilot>/assets/screens/<shot>.mp4 and <shot>.json ({"taps": [{t, x, y}]}: seconds from clip start, css px of the 390-wide
viewport). compose.py draws the tap ring and the click SFX from it (headless screencast misses CSS-only animation frames).
"""
import base64, json, pathlib, shutil, subprocess, sys, time, urllib.parse

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent
APP_SRC = pathlib.Path.home() / "Developer/ukr_bot_tg_app-stage1"
DATA = ROOT / "capture_data"
BUILD = ROOT / "build" / "au-app"
PORT = 8099
FPS = 30
VW, VH, DPR = 390, 844, 2

TG_STUB = r"""
(() => {
  const noop = () => {};
  const btn = () => ({ show: noop, hide: noop, onClick: noop, offClick: noop, setText: noop, setParams: noop, enable: noop,
                       disable: noop, showProgress: noop, hideProgress: noop, isVisible: false, text: '' });
  const user = { id: 555000001, first_name: 'Олена', language_code: 'uk' };
  const sp = new URLSearchParams(location.search).get('startapp') || '';
  const wa = {
    initData: 'user=%7B%22id%22%3A555000001%7D&auth_date=1766300000&hash=demo', initDataUnsafe: { user, start_param: sp || undefined },
    version: '9.1', platform: 'ios', colorScheme: 'light', isExpanded: true, viewportHeight: 844, viewportStableHeight: 844,
    themeParams: { bg_color: '#ffffff', text_color: '#0f1115', hint_color: '#8a8f98', link_color: '#2481cc', button_color: '#2481cc',
                   button_text_color: '#ffffff', secondary_bg_color: '#f1f2f6', header_bg_color: '#ffffff', section_bg_color: '#ffffff' },
    safeAreaInset: { top: 0, bottom: 0, left: 0, right: 0 }, contentSafeAreaInset: { top: 0, bottom: 0, left: 0, right: 0 },
    MainButton: btn(), SecondaryButton: btn(), BackButton: btn(), SettingsButton: btn(),
    HapticFeedback: { impactOccurred: noop, notificationOccurred: noop, selectionChanged: noop },
    CloudStorage: { getItem: (k, cb) => cb && cb(null, ''), setItem: (k, v, cb) => cb && cb(null, true), getKeys: (cb) => cb && cb(null, []) },
    LocationManager: { init: (cb) => cb && cb(), isInited: true, isLocationAvailable: false, isAccessRequested: false, isAccessGranted: false, getLocation: (cb) => cb && cb(null) },
    DeviceStorage: {}, SecureStorage: {}, Accelerometer: {}, Gyroscope: {}, DeviceOrientation: {},
    ready: noop, expand: noop, close: noop, onEvent: noop, offEvent: noop, sendData: noop, openLink: noop, openTelegramLink: noop,
    setHeaderColor: noop, setBackgroundColor: noop, setBottomBarColor: noop, enableClosingConfirmation: noop, disableClosingConfirmation: noop,
    disableVerticalSwipes: noop, enableVerticalSwipes: noop, requestFullscreen: noop, exitFullscreen: noop, lockOrientation: noop,
    isVersionAtLeast: () => true, showPopup: (p, cb) => cb && cb(''), showAlert: (m, cb) => cb && cb(), showConfirm: (m, cb) => cb && cb(true),
    shareToStory: noop, shareMessage: noop, switchInlineQuery: noop, requestWriteAccess: (cb) => cb && cb(true), requestContact: (cb) => cb && cb(false),
    addToHomeScreen: noop, checkHomeScreenStatus: (cb) => cb && cb('unsupported'), setEmojiStatus: noop, requestEmojiStatusAccess: (cb) => cb && cb(false),
    downloadFile: noop, hideKeyboard: noop, readTextFromClipboard: (cb) => cb && cb(''), showScanQrPopup: noop, closeScanQrPopup: noop,
  };
  window.Telegram = { WebApp: new Proxy(wa, { get: (t, k) => (k in t ? t[k] : noop) }) };
})();
"""

COUNTRY_UK = {"IT": "Італія", "LT": "Литва", "PL": "Польща", "HU": "Угорщина", "BG": "Болгарія", "AT": "Австрія",
              "PT": "Португалія", "RO": "Румунія", "MD": "Молдова", "UA": "Україна"}
CITY_UK = {"København": "Копенгаген", "Aarhus": "Орхус", "Odense": "Оденсе", "Aalborg": "Ольборг", "Kyiv": "Київ", "Lviv": "Львів",
           "Odesa": "Одеса", "Zhytomyr": "Житомир", "Rivne": "Рівне", "Uman": "Умань", "Poltava": "Полтава",
           "Khmelnytskyi": "Хмельницький", "Kharkiv": "Харків", "Lutsk": "Луцьк", "Pyriatyn": "Пирятин"}
IATA_UK = {"BGY": "Бергамо", "KUN": "Каунас", "POZ": "Познань", "BUD": "Будапешт", "SOF": "Софія", "NAP": "Неаполь", "VIE": "Відень",
           "GDN": "Гданськ", "WAW": "Варшава", "FAO": "Фару", "OTP": "Бухарест", "RMO": "Кишинів"}


FULLSCREEN_PROXY = """
window.TelegramWebviewProxy = { postEvent(type, data) {
  const W = () => window.Telegram && window.Telegram.WebView;
  if (type === 'web_app_request_fullscreen') setTimeout(() => { if (!W()) return;
    W().receiveEvent('safe_area_changed', {top: 59, bottom: 34, left: 0, right: 0});
    W().receiveEvent('content_safe_area_changed', {top: 46, bottom: 0, left: 0, right: 0});
    W().receiveEvent('fullscreen_changed', {is_fullscreen: true}); }, 120);
  if (type === 'web_app_exit_fullscreen') setTimeout(() => W() && W().receiveEvent('fullscreen_changed', {is_fullscreen: false}), 80);
}};
"""


def _frame(page, css):
    """(Frame, (dx, dy)) for an iframe: coordinates inside it + its offset = page coordinates."""
    h = page.locator(css).first.element_handle()
    b = h.bounding_box()
    return h.content_frame(), (b["x"], b["y"])


def _load(name):
    return json.loads((DATA / f"{name}.json").read_text())


EVENT = {"id": 1, "title": "Нейроялинка — творча зустріч", "emoji": "📌", "starts_at": "2027-01-03 16:00:00", "time_known": True,
         "city_uk": "Копенгаген", "venue": "Studiestræde 24, 1455 København K", "is_free": True, "langs": ["uk"], "open": True,
         "state": "soon"}   # a real upcoming афіша event (prod list, 2026-12-21); no invented details or counts
RSVP = {"mine": None}


def mock(path, q, body=None):
    """The API payloads the frontend expects (shapes copied from ContentController / FlightsController / access.js)."""
    if path.startswith("/api/v1/events/") and path.endswith("/card"):
        return {"event": EVENT, "counts": {}, "mine": RSVP["mine"]}
    if path.startswith("/api/v1/events/") and path.endswith("/rsvp"):
        b = body or {}
        st = b.get("status")
        RSVP["mine"] = None if st == "not_going" else {"status": st, "company": bool(b.get("company"))}
        m = RSVP["mine"] or {}
        return {"counts": {"going": int(m.get("status") == "going"), "maybe": int(m.get("status") == "maybe"),
                           "company": int(bool(m.get("company")))}, "mine": RSVP["mine"]}
    if path == "/api/v1/auth/login":
        return {"token": "promo-demo"}
    if path == "/api/v1/me":
        return {"user": {"id": 1, "tg_id": 555000001, "first_name": "Олена", "language_code": "uk"},
                "profile": {"display_name": "Олена"}, "access": {"state": "member", "onboarding_step": 3, "level": 1},
                "flags": {"travel": True, "flights": True, "jobs": True, "events": True}, "perms": [], "ref": None}
    if path == "/api/v1/travel":
        t = _load("travel")
        country = (q.get("country") or "UA").upper()
        rows = [r for r in t["items"] if r["to_country"] == country and (not q.get("from") or r["from_name"] == q["from"])]
        rows.sort(key=lambda r: r["min_price"])
        froms = list(dict.fromkeys(r["from_name"] for r in t["items"]))
        return {"routes": [{"id": r["id"], "from": r["from_name"], "from_uk": CITY_UK.get(r["from_name"], r["from_name"]),
                            "to": r["to_name"], "to_uk": CITY_UK.get(r["to_name"], r["to_name"]), "country": r["to_country"],
                            "price": round(r["min_price"]), "currency": r["currency"], "date": r["cheapest_date"], "legs": r["legs"],
                            "carrier": r["carriers"], "url": r["url"]} for r in rows],
                "from_options": [{"key": f, "label": CITY_UK.get(f, f)} for f in froms],
                "countries": {"UA": "Україна", "MD": "Молдова", "PL": "Польща (пересадка)"},
                "country_counts": {"UA": t["total"]}, "total": len(rows), "locked": False, "hidden": 0,
                "sub": {"enabled": False, "params": None}, "updated_at": t["updated_at"],
                "share": "https://t.me/ActiveUkrainians_bot/app?startapp=travel"}
    if path == "/api/v1/flights":
        f = _load("flights")
        items = sorted(f["items"], key=lambda x: x["price_dkk"])
        if q.get("country"):
            items = [x for x in items if x["dest_country"] == q["country"]]
        counts = {}
        for x in f["items"]:
            counts[x["dest_country"]] = counts.get(x["dest_country"], 0) + 1
        return {"origin": "CPH", "origins": {"CPH": "Копенгаген", "BLL": "Біллунн", "AAR": "Орхус"},
                "countries": [{"key": c, "label": COUNTRY_UK.get(c, c), "n": n} for c, n in counts.items()],
                "items": [{"origin": x["origin"], "dest": x["dest"], "city": IATA_UK.get(x["dest"], x["dest_city"]),
                           "city_local": x["dest_city"] if x["dest"] in IATA_UK else None, "country": x["dest_country"],
                           "country_uk": COUNTRY_UK.get(x["dest_country"], x["dest_country"]), "price": round(x["price_dkk"], 2),
                           "date": x["fare_date"], "airline": x["airline"], "days": x.get("days_with_fares", 0), "url": x["url"],
                           "deal": None} for x in items],
                "total": len(items), "locked": False, "hidden": 0, "sample": False, "updated_at": f["updated_at"],
                "share": "https://t.me/ActiveUkrainians_bot?startapp=flights"}
    if path == "/api/v1/flights/route":
        cal = _load("flight_calendar")
        days = {}
        for x in cal["items"]:
            d = x["fare_date"]
            if d not in days or x["price_dkk"] < days[d]["price"]:
                days[d] = {"date": d, "price": round(x["price_dkk"], 2), "airline": x["airline"], "dep": x["dep_time"][11:16],
                           "note": x.get("fare_note"), "url": x["url"]}
        days = [days[k] for k in sorted(days)]
        prices = sorted(d["price"] for d in days)
        h = _load("flight_history")["items"]
        return {"origin": "CPH", "origin_uk": "Копенгаген", "dest": q.get("dest", "BGY"), "dest_city": "Бергамо", "dest_city_local": "Bergamo",
                "days": days, "median": prices[len(prices) // 2], "min": prices[0],
                "history": [{"on": x["observed_on"], "price": round(x["price_dkk"], 2)} for x in h],
                "sample": False, "updated_at": cal["updated_at"]}
    return {}


def stage_app():
    """public/ + the one helper index.php needs; the project's .env is never copied (nothing secret is served)."""
    if BUILD.exists():
        shutil.rmtree(BUILD)
    shutil.copytree(APP_SRC / "public", BUILD / "public", ignore=shutil.ignore_patterns("._*", ".DS_Store"))
    (BUILD / "src/Helpers").mkdir(parents=True)
    shutil.copy(APP_SRC / "src/Helpers/env.php", BUILD / "src/Helpers/env.php")


def record(page, cdp, shot, out_mp4):
    frames = []  # (t, jpeg bytes)

    def on_frame(p):
        frames.append((time.monotonic(), base64.b64decode(p["data"])))
        cdp.send("Page.screencastFrameAck", {"sessionId": p["sessionId"]})

    cdp.on("Page.screencastFrame", on_frame)
    cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 92, "maxWidth": VW * DPR, "maxHeight": VH * DPR, "everyNthFrame": 1})
    t0 = time.monotonic()
    taps, drags = [], []
    for a in shot.get("actions", []):
        if "wait" in a:
            page.wait_for_timeout(a["wait"] * 1000)
        elif "scroll" in a:
            steps = max(1, int(a.get("dur", 1.0) * 60))
            for i in range(steps):   # eased smooth scroll, 60 steps a second
                k0, k1 = i / steps, (i + 1) / steps
                ease = lambda k: k * k * (3 - 2 * k)
                page.mouse.wheel(0, a["scroll"] * (ease(k1) - ease(k0)))
                page.wait_for_timeout(1000 / 60)
        elif "tap" in a:
            if isinstance(a["tap"], list):
                x, y = a["tap"]
            else:
                root = page.frame_locator(a["frame"]) if a.get("frame") else page   # a game inside the app's iframe
                el = root.locator(a["tap"]).nth(a.get("nth", 0))
                el.scroll_into_view_if_needed()
                b = el.bounding_box()
                x, y = b["x"] + b["width"] / 2, b["y"] + b["height"] / 2
            if a.get("silent"):                  # fast play: no tap ring / click sound in compose
                page.mouse.click(x, y)
                page.wait_for_timeout(a.get("pause", 0.1) * 1000)
                continue
            taps.append({"t": round(time.monotonic() - t0, 3), "x": round(x), "y": round(y)})
            page.wait_for_timeout(180)
            page.mouse.click(x, y)
        elif "drag" in a:                    # finger drag: mouse down, eased move, mouse up
            v, (dx, dy) = a["drag"], (0, 0)
            if isinstance(v, str):
                fr, (dx, dy) = _frame(page, a["frame"]) if a.get("frame") else (page.main_frame, (0, 0))
                v = fr.evaluate(v)
                if not v:
                    print("drag: no move found, skipped"); continue
            x0, y0, x1, y1 = v[0] + dx, v[1] + dy, v[2] + dx, v[3] + dy
            dur = a.get("dur", 0.6)
            drags.append({"t": round(time.monotonic() - t0, 3), "dur": dur, "x0": round(x0), "y0": round(y0), "x1": round(x1), "y1": round(y1)})
            page.mouse.move(x0, y0); page.wait_for_timeout(250); page.mouse.down(); page.wait_for_timeout(120)
            steps = max(2, int(dur * 60))
            for i in range(1, steps + 1):
                k = i / steps; e = k * k * (3 - 2 * k)
                page.mouse.move(x0 + (x1 - x0) * e, y0 + (y1 - y0) * e)
                page.wait_for_timeout(1000 / 60)
            page.wait_for_timeout(80); page.mouse.up()
        elif "select" in a:                  # [css, value]: set a <select> (native list is not drawn anyway)
            page.locator(a["select"][0]).first.select_option(a["select"][1])
        elif "eval" in a:
            page.evaluate(a["eval"])
        elif "key" in a:                     # keyboard into the focused element/iframe (e.g. 2048 moves)
            page.keyboard.press(a["key"])
        elif "focus" in a:                   # silent click to focus an iframe; not drawn as a tap
            page.mouse.click(*a["focus"])
        elif "type" in a:
            page.locator(a["sel"]).click()
            page.keyboard.type(a["type"], delay=90)
    page.wait_for_timeout(300)
    cdp.send("Page.stopScreencast")
    t_end = time.monotonic()
    if not frames:
        raise SystemExit(f"no frames for {out_mp4.name}")
    # constant 30 fps: each output frame shows the latest captured frame at that moment
    tmp = BUILD / "frames" / out_mp4.stem
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True)
    n = int((t_end - t0) * FPS)
    j = 0
    for i in range(n):
        t = t0 + i / FPS
        while j + 1 < len(frames) and frames[j + 1][0] <= t:
            j += 1
        (tmp / f"{i:05d}.jpg").write_bytes(frames[j][1])
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(tmp / "%05d.jpg"),
                    "-vf", f"scale={VW * DPR}:{VH * DPR}:flags=lanczos,format=yuv420p", "-c:v", "libx264", "-crf", "16", "-g", "30", "-keyint_min", "30",
                    "-preset", "slow", "-movflags", "+faststart", str(out_mp4)], check=True)
    out_mp4.with_suffix(".json").write_text(json.dumps({"taps": taps, "drags": drags, "duration": round(n / FPS, 3)}))
    print(f"{out_mp4.name}: {n / FPS:.1f}s, {len(frames)} captured frames, taps {taps}, drags {drags}")


# Every firm/employer name the filmed page shows, sampled while recording (firm card titles, data-check-co, and any
# text a shot's wrap-blur marked with data-au-blur — e.g. employer names inside job cards).
NAME_WATCH = """(() => { const s = window.__auNames = new Set();
  const grab = () => document.querySelectorAll('.ct-card__title, [data-check-co], [data-au-blur]').forEach(e => {
    if (e.matches('.ct-job .ct-card__title')) return;   // a job card's title is the job, not a firm
    if (e.closest('[data-route]') || /→/.test(e.textContent)) return;   // a bus/flight route card names places, not a firm
    const t = (e.getAttribute('data-check-co') || e.textContent || '').trim(); if (t) s.add(t); });
  grab(); setInterval(grab, 250); })()"""


def main_prod(pilot, spec, only):
    """Record the LIVE mini app as a prod QA user (au-miniapp's signing helper on hostbc; the bot token never leaves it).
    No mocks: what is filmed is what members see. Hide/blur member data with each shot's `css`."""
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    from prod_shots import signed_url
    url = signed_url(spec.get("qa_id", 9000000062), spec.get("env", "prod"), sp=spec.get("sp"))   # sp: start_param deep link
    fs_url = url.replace("tgWebAppPlatform=unknown", "tgWebAppPlatform=ios")
    base = url.split("#")[0].split("?")[0].rstrip("/")
    out_dir = pilot / "assets" / "screens"
    out_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch()
        for name, shot in spec["shots"].items():
            if only and name != only:
                continue
            ctx = br.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=DPR, locale="uk-UA",
                                 timezone_id="Europe/Copenhagen", color_scheme=shot.get("scheme", "light"),
                                 is_mobile=True, has_touch=False)
            for pat in shot.get("block", []):       # keep the QA user's play out of prod data (e.g. scores)
                ctx.route(pat, lambda r: r.fulfill(status=200, content_type="application/json", body='{"ok":true}'))
            fs = shot.get("fullscreen", spec.get("fullscreen", False))
            if fs:
                ctx.add_init_script(FULLSCREEN_PROXY)
            page = ctx.new_page()
            if shot.get("file"):                     # a local page (e.g. the bot chat built from the bot's own texts)
                page.goto(pathlib.Path(shot["file"]).resolve().as_uri() + shot.get("query", ""))
                page.wait_for_timeout(shot.get("settle", 1200))
            else:
                page.goto(base + "/robots.txt")
                page.goto(fs_url if fs else url, wait_until="commit")   # "load" can hang on the live app
                page.wait_for_timeout(5000)
                page.add_style_tag(content=".ai-assist__bubble{display:none!important}" + shot.get("css", ""))
                if shot.get("route"):                # no route: stay where the start_param (spec "sp") landed
                    page.evaluate(f"location.hash = {json.dumps('#' + shot['route'])}")
                page.wait_for_timeout(shot.get("settle", 2500))
            for sel in shot.get("pre", []):          # untimed setup clicks before filming
                if isinstance(sel, str):
                    page.locator(sel).first.click()
                elif "until" in sel:                 # e.g. deal again until the deal has the moves the shot needs
                    fr, _ = _frame(page, sel["frame"])
                    for _ in range(sel.get("tries", 20)):
                        if fr.evaluate(sel["until"]):
                            break
                        fr.locator(sel["retry"]).first.click(); page.wait_for_timeout(700)
                    else:
                        raise SystemExit(f"{name}: pre condition never met")
                elif "eval" in sel:                  # untimed script, e.g. jump to a section before filming
                    page.evaluate(sel["eval"])
                else:
                    page.frame_locator(sel["frame"]).locator(sel["sel"]).first.click()
                page.wait_for_timeout(sel.get("wait", 1200) if isinstance(sel, dict) else 1200)
            if shot.get("still"):
                page.screenshot(path=str(out_dir / f"{name}.png"))
            page.evaluate(NAME_WATCH)            # firm names on screen, for name_check.py's OCR test
            cdp = ctx.new_cdp_session(page)
            record(page, cdp, shot, out_dir / f"{name}.mp4")
            meta = out_dir / f"{name}.json"
            m = json.loads(meta.read_text()); m["names"] = page.evaluate("[...(window.__auNames || [])]")
            meta.write_text(json.dumps(m, ensure_ascii=False))
            ctx.close()
        br.close()


def main():
    pilot = pathlib.Path(sys.argv[1])
    only = sys.argv[2] if len(sys.argv) > 2 else None
    spec = json.loads((pilot / "capture.json").read_text())
    if spec.get("host") == "prod":
        return main_prod(pilot, spec, only)
    stage_app()
    srv = subprocess.Popen(["php", "-S", f"127.0.0.1:{PORT}", "router.php"], cwd=BUILD / "public",
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.8)
    out_dir = pilot / "assets" / "screens"
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        with sync_playwright() as p:
            br = p.chromium.launch()
            for name, shot in spec["shots"].items():
                if only and name != only:
                    continue
                ctx = br.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=DPR, locale="uk-UA",
                                     timezone_id="Europe/Copenhagen", color_scheme=shot.get("scheme", "light"),
                                     is_mobile=True, has_touch=False)
                ctx.add_init_script(TG_STUB)
                ctx.add_init_script("try{localStorage.setItem('auth_token','promo-demo')}catch(e){}")

                def handle(route):
                    u = urllib.parse.urlparse(route.request.url)
                    if u.netloc.endswith("telegram.org"):
                        return route.fulfill(status=200, content_type="application/javascript", body="/* stubbed */")
                    if u.path.startswith("/api/"):
                        q = dict(urllib.parse.parse_qsl(u.query))
                        try:
                            body = json.loads(route.request.post_data or "null")
                        except ValueError:
                            body = None
                        return route.fulfill(status=200, content_type="application/json",
                                             body=json.dumps(mock(u.path, q, body), ensure_ascii=False))
                    if u.hostname not in ("127.0.0.1", "localhost") and not u.netloc.endswith(("fonts.googleapis.com", "fonts.gstatic.com")):
                        return route.abort()
                    return route.continue_()

                ctx.route("**/*", handle)
                RSVP["mine"] = None
                page = ctx.new_page()
                page.goto(f"http://127.0.0.1:{PORT}/#{shot['route']}")
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(shot.get("settle", 1200))
                if shot.get("css"):
                    page.add_style_tag(content=shot["css"])
                if shot.get("still"):
                    page.screenshot(path=str(out_dir / f"{name}.png"))
                cdp = ctx.new_cdp_session(page)
                record(page, cdp, shot, out_dir / f"{name}.mp4")
                ctx.close()
            br.close()
    finally:
        srv.terminate()


if __name__ == "__main__":
    main()
