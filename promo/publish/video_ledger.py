"""Record of every finished AU promo video and where it went out (owner 01.01.2027: «для постів відео використовувати всі
згенеровані наявні відео, вести облік, щоб не повторюватись на кожному ресурсі»).

  promo/.venv/bin/python promo/publish/video_ledger.py     # rebuild docs/au-promo-video/video-ledger.json + VIDEO-LEDGER.uk.md

Read only: nothing is posted or changed. Facts (done, date, link) come from the ledgers, never from a plan:
  YouTube, LinkedIn   hub ~/.au-xpost/ledger.jsonl (step done)
  Facebook page       hub ~/Developer/au-ads/state/publish-*.json (status done) + reach-*.json (every page reel, also 22–24.12)
  Facebook group      hub ~/Developer/au-ads/state/share-group-*.json (status done) + au-ads/group-comments.json (22–24.12)
  Telegram            au_bot_posts (kind promo_video, note reel=/video=; law posts that carry a reel per law_posts.json),
                      read through au-engagement's db.ro on hub
Plans (dates not yet reached): YouTube/LinkedIn = docs/au-promo-video/xpost.json in queue order, one a day (YouTube 18:05,
LinkedIn 09:05; a not-ready entry is skipped, the next one moves up); Facebook + Telegram = promo/publish/manifest.json days.
On hub it reads the files directly; anywhere else it runs the same read-only collector over `ssh hub`.
"""
import datetime as dt, json, pathlib, re, shutil, subprocess, sys, zoneinfo

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import video_families as VF  # noqa: E402
import xpost_texts as XT  # noqa: E402

ROOT = HERE.parents[1]
PILOTS = ROOT / "promo" / "pilots"
DOCS = ROOT / "docs" / "au-promo-video"
TZ = zoneinfo.ZoneInfo("Europe/Copenhagen")
FFPROBE = next((str(x) for x in (ROOT / "promo/.venv/bin/ffprobe", pathlib.Path("/opt/homebrew/bin/ffprobe")) if x.exists()),
               shutil.which("ffprobe") or "ffprobe")
PLATFORMS = ["youtube", "linkedin", "fb_page", "fb_group", "tg_channel", "tg_group"]
LABEL = {"youtube": "YouTube", "linkedin": "LinkedIn", "fb_page": "FB сторінка", "fb_group": "FB група",
         "tg_channel": "TG канал", "tg_group": "TG група"}
RUN_AT = {"youtube": (18, 5), "linkedin": (9, 5)}
TG_CHANNEL, TG_GROUP = -1001925016340, -1001809914587

# Silent finished videos (no voice): not queued anywhere that needs a voice; cost = one coral take + checks, as 43 on 1.01
# ($0.038 for 25 s). OpenAI TTS (gpt-4o-mini-tts) shuts down 06.01.2027 — after that another voice provider is needed.
SILENT = {"34-ukrbiz": "replaced by 53-ad-ukrbiz (the voiced version); never published — no need to voice",
          "20-app-gif-v2": "app animation ad, no sound (Facebook page story 23.12); its slides show 24.12 prices — a voice needs new data first"}
VOICE_COST = "≈ $0.04 (one coral take + checks; up to $0.10 with retakes)"
VIDEO_FILE = {"12-workpermit": "au-12-workpermit-v3.mp4", "20-app-gif-v2": "au-app-ad-v2-story.mp4"}
NAME_ALIAS = {"app-ad-v2-story": "20-app-gif-v2"}          # au-ads' name for the 23.12 app ad
TOPIC = {"20-app-gif-v2": "Реклама застосунку (анімація)", "34-ukrbiz": "Українські фірми (стара версія)",
         "54-ad-work-home": "Новорічний: робота й житло", "55-ad-fly-events": "Новорічний: рейси й заходи",
         "56-ad-firms-deals": "Новорічний: фірми й знижки"}

COLLECT = r'''
import glob, json, os, pathlib, re, sys
H = pathlib.Path.home(); out = {"xpost": [], "fb_page": [], "fb_group": [], "reach": [], "group_old": [], "tg": [], "tg_err": None}
L = H / ".au-xpost/ledger.jsonl"
if L.exists():
    out["xpost"] = [r for r in map(json.loads, filter(str.strip, L.read_text().splitlines())) if r.get("step") == "done"]
S = H / "Developer/au-ads/state"
for f in sorted(S.glob("publish-2*.json")):
    d = json.loads(f.read_text())
    if d.get("status") == "done" and d.get("live"):
        out["fb_page"].append({"reel": d.get("reel"), "at": d.get("at"), "link": d.get("link"), "reel_id": d.get("reel_id")})
for f in sorted(S.glob("share-group-2*.json")):
    d = json.loads(f.read_text())
    if d.get("status") == "done" and d.get("live"):
        out["fb_group"].append({"reel": d.get("reel"), "at": d.get("at"), "link": d.get("post"), "reel_id": d.get("reel_id")})
for f in sorted(S.glob("reach-2*.json")):
    for r in json.loads(f.read_text()).get("reels", []):
        out["reach"].append({"reel": r.get("reel"), "at": r.get("published_at"), "link": r.get("link"), "reel_id": r.get("reel_id")})
G = H / "Developer/au-ads/group-comments.json"
if G.exists():
    out["group_old"] = json.loads(G.read_text())
T = H / "Developer/n8n-au-engagement/tools/au_engagement"
try:
    sys.path.insert(0, str(T)); os.chdir(T)
    import db
    laws = {k: v.get("reel") or v.get("video") for k, v in json.loads((T / "law_posts.json").read_text()).items()
            if isinstance(v, dict) and (v.get("reel") or v.get("video"))}
    keys = dict(re.findall(r'"(\w+)": \("(au-[\w-]+?)\.mp4"', (T / "promo_videos.py").read_text()))
    q = ("SELECT chat_id, message_id, kind, DATE_FORMAT(CONVERT_TZ(posted_at, '+00:00', 'Europe/Copenhagen'), '%Y-%m-%d %H:%i') t, "
         "DATE_FORMAT(posted_at, '%Y-%m-%d %H:%i') tu, note FROM au_bot_posts WHERE chat_id IN (-1001925016340, -1001809914587) "
         "AND message_id > 0 AND (kind = 'promo_video' OR kind = 'law') ORDER BY posted_at")
    for r in db.rows(db.ro(q)):
        out["tg"].append(dict(r))
    out["tg_laws"] = laws; out["tg_keys"] = keys
except Exception as e:
    out["tg_err"] = repr(e)[:300]
print(json.dumps(out, ensure_ascii=False, default=str))
'''


def collect():
    on_hub = (pathlib.Path.home() / ".au-xpost" / "ledger.jsonl").exists()     # only hub runs the uploader
    cmd = ["python3", "-"] if on_hub else ["ssh", "-4", "-o", "BatchMode=yes", "hub", "python3", "-"]
    r = subprocess.run(cmd, input=COLLECT, capture_output=True, text=True, timeout=120)
    if r.returncode:
        raise SystemExit(f"collector failed: {r.stderr[-800:]}")
    return json.loads(r.stdout)


def pilot_of(name):
    """au-ads / Telegram names and file names → pilot folder name."""
    if not name:
        return None
    name = NAME_ALIAS.get(name, name)
    if (PILOTS / name).is_dir():
        return name
    m = re.match(r"(?:au-)?(\d\d-[\w-]+?)(?:-v\d+|-final|-silent)?(?:\.mp4)?$", name)
    if not m:
        return None
    n = m.group(1)
    return n if (PILOTS / n).exists() else next((d.name for d in PILOTS.iterdir() if d.name.startswith(n)), n)


def day(ts):
    return (ts or "")[:10]


def facts(raw):
    """platform → pilot → {date, link, how} (earliest)."""
    f = {p: {} for p in PLATFORMS}

    def add(p, reel, at, link, how=""):
        reel = pilot_of(reel)
        if reel and (reel not in f[p] or at < f[p][reel]["at"]):
            f[p][reel] = {"at": at, "date": day(at), "link": link, "how": how}
    for r in raw["xpost"]:
        add(r["platform"], r["reel"], r["ts"], r.get("url"))
    by_id = {r["reel_id"]: r["reel"] for r in raw["reach"] + raw["fb_page"] if r.get("reel")}
    for r in raw["fb_page"] + raw["reach"]:
        add("fb_page", r["reel"], r["at"], r["link"])
    for r in raw["fb_group"]:
        add("fb_group", r["reel"], r["at"], r["link"])
    for r in raw["group_old"]:
        name = by_id.get(r["reel"])
        m = re.match(r"(\d+)\.(\d+)", r.get("topic", ""))
        at = f"2026-{int(m.group(2)):02d}-{int(m.group(1)):02d}T12:00" if m else "2026-12-22T12:00"
        add("fb_group", name, at, f"https://www.facebook.com/groups/2104546999755421/posts/{r['post']}/", "before share.py")
    laws, keys = raw.get("tg_laws", {}), raw.get("tg_keys", {})
    for r in raw["tg"]:
        p = "tg_channel" if int(r["chat_id"]) == TG_CHANNEL else "tg_group"
        note = r.get("note") or ""
        link = (f"https://t.me/c/{str(r['chat_id'])[4:]}/{r['message_id']}")
        m = re.match(r"reel=([\w-]+)", note)
        if r["kind"] == "promo_video" and m:
            add(p, m.group(1), r["t"], link)
        elif r["kind"] == "promo_video" and note.startswith("video="):
            k = note.split()[0][6:]
            add(p, keys.get(k), r["t"], link, f"clip under the {k} post")
        elif r["kind"] == "law":
            m = re.match(r"law=([\w-]+)", note)
            if m and m.group(1) in laws:
                add(p, laws[m.group(1)], r["t"], link, f"with the law post {m.group(1)}")
    return f


def inventory():
    soc = {}
    for m in re.finditer(r"^## (\d\d)\. (.+?) — `", (DOCS / "SOCIAL.uk.md").read_text(), re.M):
        soc.setdefault(m.group(1), m.group(2))
    plan = {e["reel"]: e for e in json.loads((DOCS / "xpost.json").read_text())["reels"]}
    vids = []
    for d in sorted(PILOTS.iterdir()):
        mp4 = d / "out" / VIDEO_FILE.get(d.name, f"au-{d.name}.mp4")
        if not mp4.exists():
            continue
        r = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
                           capture_output=True, text=True)
        topic = TOPIC.get(d.name) or soc.get(d.name[:2]) or (plan.get(d.name, {}).get("youtube", {}).get("title")) or d.name
        vids.append({"reel": d.name, "file": str(mp4.relative_to(ROOT)), "duration_s": round(float(r.stdout or 0), 1),
                     "voice": d.name not in SILENT, "topic": topic,
                     "replaces": VF.REPLACES.get(d.name, []), "replaced_by": VF.replaced_by(d.name),
                     "reuses": VF.COMBOS.get(d.name, []), "related": VF.related(d.name)})
    return vids


def queue_dates(platform, plan, done, now):
    """Planned day per reel for the xpost queue: the daily run posts the first eligible entry."""
    h, m = RUN_AT[platform]
    start = now.date()
    posted_today = any(v["date"] == start.isoformat() for v in done.values())
    if posted_today or (now.hour, now.minute) >= (h, m):
        start += dt.timedelta(days=1)
    rows = plan
    if platform == "linkedin":
        rows = sorted([e for e in plan if "text" in e["linkedin"]], key=lambda e: e["linkedin"]["order"])
    out, i = {}, 0
    for e in rows:
        if e["reel"] in done or any(o in done for o in VF.related(e["reel"])) or not e["ready"]:
            continue
        if platform == "linkedin" and e.get("longform"):
            continue
        out[e["reel"]] = (start + dt.timedelta(days=i)).isoformat(); i += 1
    return out


def build():
    now = dt.datetime.now(TZ)
    raw = collect()
    f = facts(raw)
    plan = json.loads((DOCS / "xpost.json").read_text())["reels"]
    pl = {e["reel"]: e for e in plan}
    man = json.loads((HERE / "manifest.json").read_text())
    q = {p: queue_dates(p, plan, f[p], now) for p in ("youtube", "linkedin")}
    cal = {}
    for d in man["days"]:
        cal.setdefault(d["reel"], []).append(d)
    PLACE = {"fb_page": "facebook", "fb_group": "facebook", "tg_channel": "telegram_channel", "tg_group": "telegram_group"}

    def on_day(d, p):       # the calendar day posts to this platform (a place marked skip does not)
        x = (d.get("places") or {}).get(PLACE.get(p, p))
        return bool(x) and not x.get("skip")
    vids = inventory()
    repeats = []
    for v in vids:
        st = {}
        r = v["reel"]
        for p in PLATFORMS:
            if r in f[p]:
                x = f[p][r]; st[p] = {"state": "done", "date": x["date"], "link": x["link"], "how": x["how"]}; continue
            if v["replaced_by"]:
                st[p] = {"state": "covered", "why": f"replaced by {', '.join(v['replaced_by'])}; never published again"}; continue
            rel = next((o for o in v["related"] if o in f[p]), None)
            if rel:
                st[p] = {"state": "covered", "why": f"{LABEL[p]} already has {rel} (another version/part)"}; continue
            if p in q:
                e = pl.get(r)
                if r in q[p]:
                    st[p] = {"state": "planned", "date": q[p][r]}
                elif not v["voice"]:
                    st[p] = {"state": "silent", "why": SILENT[r]}
                elif e is None:
                    st[p] = {"state": "held", "why": XT.SKIPPED.get(r) or "not in the queue"}
                elif not e["ready"]:
                    st[p] = {"state": "held", "why": e["recheck"]}
                elif p == "linkedin":
                    st[p] = {"state": "skip", "why": e["linkedin"].get("skip") or "long-form is YouTube only"}
                continue
            days = [d for d in cal.get(r, []) if d["date"] >= now.date().isoformat() and on_day(d, p)]
            tg = p.startswith("tg_")
            if days:
                d = days[0]
                warn = XT.SKIPPED.get(r) if (XT.SKIPPED.get(r) or "").startswith("not true now") else \
                    (pl[r]["recheck"] if r in pl and pl[r]["recheck"].startswith("NOT TRUE NOW") else "")
                st[p] = {"state": "planned", "date": d["date"], "cond": d["status"] != "go", "why": d.get("condition") or "",
                         "warn": warn}
            elif any(d["date"] < now.date().isoformat() and on_day(d, p) for d in cal.get(r, [])):
                st[p] = {"state": "missed", "why": "calendar day passed, no record in the ledger"}
            elif tg and r in ("02-weekend", "03-travel", "05-prices", "07-sim", "09-evening"):
                st[p] = {"state": "later", "why": "after 21.01, Telegram only, numbers refreshed (calendar «later»)"}
        v["platforms"] = st
        for p in PLATFORMS:        # a calendar day for a platform that already has this video (or another version of it)
            for d in cal.get(r, []):
                s = st.get(p, {})
                if d["date"] >= now.date().isoformat() and on_day(d, p) and (s.get("state") == "covered" or
                                                            (s.get("state") == "done" and s["date"] < d["date"])):
                    repeats.append({"reel": r, "platform": LABEL[p], "calendar_day": d["date"],
                                    "already": st[p].get("date") or st[p].get("why")})
    totals = {}
    for p in PLATFORMS:
        c = {}
        for v in vids:
            s = v["platforms"].get(p, {}).get("state", "none")
            c[s] = c.get(s, 0) + 1
        last = max([v["platforms"][p]["date"] for v in vids if v["platforms"].get(p, {}).get("state") == "planned"] or [""])
        totals[p] = {"counts": c, "last_planned": last}
    data = {"generated_by": "promo/publish/video_ledger.py", "at": now.isoformat(timespec="seconds"),
            "telegram_error": raw.get("tg_err"), "voice_cost_silent": VOICE_COST, "totals": totals,
            "calendar_repeats": repeats, "videos": vids}
    (DOCS / "video-ledger.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    (DOCS / "VIDEO-LEDGER.uk.md").write_text(markdown(data))
    print(f"{len(vids)} videos → {DOCS / 'VIDEO-LEDGER.uk.md'}")
    for p in PLATFORMS:
        print(f"  {LABEL[p]:<12} {totals[p]['counts']}  last planned {totals[p]['last_planned'] or '—'}")
    for x in repeats:
        print(f"  ⚠ calendar repeat: {x['reel']} on {x['platform']} {x['calendar_day']} (already: {x['already']})")
    if raw.get("tg_err"):
        print("  ⚠ Telegram not read:", raw["tg_err"])


def dm(iso):
    return f"{int(iso[8:10])}.{iso[5:7]}" if iso else ""


def cell(s):
    if not s:
        return "—"
    k = s["state"]
    if k == "done":
        return f"✅ [{dm(s['date'])}]({s['link']})" if s.get("link") else f"✅ {dm(s['date'])}"
    if k == "planned":
        return f"📅 {dm(s['date'])}" + (" (умовно)" if s.get("cond") else "") + (" ⚠️" if s.get("warn") else "")
    return {"covered": "🔁", "held": "⏸", "silent": "🔇", "skip": "✖", "missed": "⚠️", "later": "🕓"}.get(k, "—")


def markdown(data):
    vids = data["videos"]
    out = ["# Облік відео: що де вийшло і що заплановано\n",
           f"Згенеровано `promo/publish/video_ledger.py` {data['at'][:16].replace('T', ' ')}. Не редагувати руками: "
           "перезапустити команду. Факти (✅ дата + посилання) — з журналів публікацій, плани (📅) — з черги xpost.json "
           "і календаря manifest.json.\n",
           "\n✅ вийшло · 📅 заплановано · ⏸ затримано (причина нижче) · 🔁 уже є інша версія цього відео · "
           "🔇 без голосу · ✖ не для LinkedIn · 🕓 пізніше · ⚠️ день минув, запису нема · — не плануємо\n",
           "\n## Підсумок по платформах\n\n| Платформа | вийшло | заплановано | затримано | без голосу | останній план |\n"
           "|---|---|---|---|---|---|\n"]
    for p in PLATFORMS:
        c = data["totals"][p]["counts"]
        out.append(f"| {LABEL[p]} | {c.get('done', 0)} | {c.get('planned', 0)} | {c.get('held', 0)} | {c.get('silent', 0)} "
                   f"| {dm(data['totals'][p]['last_planned']) or '—'} |\n")
    if data.get("telegram_error"):
        out.append(f"\n⚠️ Telegram не прочитано: `{data['telegram_error']}`\n")
    out.append("\n## Усі готові відео\n\n| Відео | Тема | с | Голос | Версії | " + " | ".join(LABEL[p] for p in PLATFORMS) + " |\n"
               + "|---" * (5 + len(PLATFORMS)) + "|\n")
    for v in vids:
        rel = "; ".join([f"замінює {', '.join(v['replaces'])}"] * bool(v["replaces"]) + [f"замінено {', '.join(v['replaced_by'])}"] * bool(v["replaced_by"])
                        + [f"містить {', '.join(v['reuses'])}"] * bool(v["reuses"]))
        out.append(f"| {v['reel']} | {v['topic']} | {v['duration_s']:.0f} | {'так' if v['voice'] else 'ні'} | {rel or ''} | "
                   + " | ".join(cell(v["platforms"].get(p)) for p in PLATFORMS) + " |\n")
    out.append("\n## Чому затримано або пропущено\n\n")
    for v in vids:
        why = {}
        for p in PLATFORMS:
            s = v["platforms"].get(p)
            if s and s["state"] in ("held", "covered", "skip", "missed", "later") and s.get("why"):
                why.setdefault(s["why"], []).append(LABEL[p])
            if s and s["state"] == "planned" and s.get("cond") and s.get("why"):
                why.setdefault("умовно: " + s["why"], []).append(LABEL[p])
            if s and s["state"] == "planned" and s.get("warn"):
                why.setdefault("⚠️ у календарі, але зараз неправда: " + s["warn"], []).append(LABEL[p])
        for w, ps in why.items():
            out.append(f"- **{v['reel']}** ({', '.join(ps)}): {w}\n")
    if data["calendar_repeats"]:
        out.append("\n## ⚠️ Повтор у календарі (платформа вже має це відео)\n\n")
        for x in data["calendar_repeats"]:
            out.append(f"- **{x['reel']}** — {x['platform']}: день {dm(x['calendar_day'])}, а вже є: {x['already']}\n")
    out.append("\n## Без голосу\n\n")
    for v in vids:
        if not v["voice"]:
            out.append(f"- **{v['reel']}** ({v['duration_s']:.0f} с): {SILENT[v['reel']]}. Озвучити: {data['voice_cost_silent']}.\n")
    out.append("\n## Версії й спільні теми\n\nБлокує повтор (xpost.py відмовить): "
               + "; ".join(f"{k} замінює {', '.join(v)}" for k, v in VF.REPLACES.items()) + "; "
               + "; ".join(f"{k} містить {', '.join(v)}" for k, v in VF.COMBOS.items())
               + ".\n\nЛише для довідки (різні відео на одну тему): "
               + "; ".join(f"{k}: {', '.join(v)}" for k, v in VF.TOPICS.items()) + ".\n")
    return "".join(out)


if __name__ == "__main__":
    build()
