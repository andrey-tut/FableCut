# -*- coding: utf-8 -*-
"""Publishing calendar → promo/publish/manifest.json (+ MANIFEST.uk.md), read by au-ads (Facebook) and au-engagement (Telegram).

  promo/.venv/bin/python promo/manifest.py            # build from SOCIAL.uk.md + posts.json + the mp4s in pilots/*/out
  promo/.venv/bin/python promo/manifest.py --verify   # on hub: re-hash every file and compare with the manifest

The same reel goes to every place on its day; each place gets its own source label in the app link:
Facebook __sfbNN, Telegram channel __schNN, Telegram group __sgrNN (startapp keeps the section before "__").
Paths are absolute and identical on air and hub (/Users/mac/Developer/FableCut). The video session owns this calendar and the texts;
au-ads and au-engagement publish. Change the calendar here, never in the manifest by hand.
"""
import hashlib, json, pathlib, re, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
PROMO = ROOT / "promo"
OUT = PROMO / "publish"
SOCIAL = ROOT / "docs" / "au-promo-video" / "SOCIAL.uk.md"
POSTS = ROOT / "docs" / "au-promo-video" / "posts.json"
TZ = "Europe/Copenhagen"

# date, reel, places (fb, channel, group), condition (None = go), facts to re-check on the day.
# Coordinator 24.12: one reel a day, same reel everywhere; coordinator 28.12: daily until every finished reel is out (was: weekly from 13.01).
CAL = [
    ("2026-12-24", "21-danish", ("channel", "group"), None,
     "Facebook skipped: the owner posted it on 24.12 morning. No live numbers."),
    ("2026-12-25", "22-lapse", ("fb", "channel", "group"), None,
     "No live numbers. Rules checked 23.12.2026 on nyidanmark.dk."),
    ("2026-12-26", "08-padel", ("fb", "channel", "group"), None,
     "Telegram text: number of sports in «Разом» (sport_kinds, 48 on 22.12). The link is a bot deep link (?start=rz_sport_padel_…), not the mini app."),
    ("2026-12-27", "11-igu", ("fb", "channel", "group"), None,
     "IGU from 1.01.2027: guide_igu unchanged on prod (open it once)."),
    ("2026-12-28", "18-games", ("fb", "channel", "group"), None,
     "Telegram text: number of games (games_total, 120 on 23.12) — re-read prod /api/v1/games. Swapped with #16 (coordinator 26.12: no two IGU reels on 27 and 28.12)."),
    ("2026-12-29", "12-workpermit", ("fb", "channel", "group"),
     None,
     "Coordinator's yes 29.12 09:45 (SIRI pages re-read, updated 18-12-2026, unchanged). SIRI: 333 000 kr (2027 level, SIRI news 14.12.2026), application pages from 1.01.2027; the company applies for SIRI certification from 1.01.2027, only then the worker's permit; the description says «станом на 26.12.2026» — update the date if re-checked."),
    ("2026-12-30", "16-igu-pay", ("fb", "channel", "group"), None,
     "Must go before 31.12.2026: the guide screen in the reel shows the 2026 allowance rates. Swapped with #18 (coordinator 26.12)."),
    ("2026-12-31", "14-kids", ("fb", "channel", "group"), None,
     "Daycare limits: the description says 2027 limits apply from 1.01 and 2026 limits until 31.12 — still right on 31.12, must not slip to 1.01."),
    # From 1.01: coordinator 28.12 (owner: «запости все що нагенеровано, озвучено, перевірено») — daily until every finished reel is out.
    # Group budget until 11.01: at most 3 bot posts a day, at least 90 minutes apart. Mondays 4.01/11.01/18.01 carry «AU · post · jobs» 09:00 in topic 9.
    ("2027-01-01", "50-ad-dates", ("fb", "channel", "group"), None,
     "No live numbers. The changes calendar must show the 1.01.2027 items with the «У календар» button. No dental line anywhere unless L 64 is published with a 1.01.2027 start."),
    ("2027-01-02", "19-jan2027", ("fb", "channel", "group"),
     None,
     "Coordinator's yes 31.12: L 64 (dental) published 30.12.2026 as LOV nr 1540 af 29/12/2026, in force 1.01.2027 (retsinformation.dk/eli/lta/2026/1540) — the phone frame stays, no re-recording. Telegram: no separate post — au-engagement posts its own January-changes text at 10:30 with this video (agreed 23.12). Child benefit amounts 2027."),
    ("2027-01-03", "42-ad-flights", ("fb", "channel", "group"), None,
     "Fares on #/flights: London (STN), Warsaw, Kaunas, Edinburgh, Milan (BGY) one way from CPH still from 112 kr (112,05 kr on 28.12, Ryanair). The texts name all five — if one is gone, tell the coordinator before posting. Rome and Paris are not named."),
    ("2027-01-04", "43-ad-jobs", ("fb", "channel", "group"), None,
     "Count in #/jobs chip «Без данської» still at least 700 (770 on 1.01; reel v2 re-voiced to «понад 700», owner 1.01). Monday: «AU · post · jobs» 09:00 in topic 9 — keep this post at least 90 minutes away from it."),
    # 5.01: 44-ad-housing out — its three listings are gone (live 01.01, QA 062); 45 moved here from 20.01 (coordinator 01.01).
    ("2027-01-05", "45-ad-danish", ("fb", "channel", "group"), None,
     "Re-read the rules on 4.01 on the official page behind guide_danish (5 years from the day you may start; time back for "
     "illness, leave, work from 30 h/week without løntilskud; «цієї весни» = spring 2027). Moved from 20.01 (coordinator 01.01: 44 is not true)."),
    ("2027-01-06", "53-ad-ukrbiz", ("fb", "channel", "group"), None,
     "Number of Ukrainian firms on #/ukrbiz (firms, 513 on 28.12). Replaces 34 (34 is not published)."),
    ("2027-01-07", "49-ad-jan2027", ("fb", "channel", "group"), None,
     "Must go before 17.01 (new public transport prices). Medicine cap 4 975 kr/year, kontanthjælp 37 h/week, daycare at most 21,3 % — against laegemiddelstyrelsen.dk, retsinformation.dk, dsb.dk. No dental line unless L 64 is published with a 1.01.2027 start."),
    ("2027-01-08", "51-ad-events", ("fb", "channel", "group"), None,
     "Counts on #/events: over 400 events, over 200 free (events_total/events_free, 28.12)."),
    ("2027-01-09", "52-ad-together", ("fb", "channel", "group"), None,
     "No live numbers. Replaces 47 (47 is not published)."),
    ("2027-01-10", "48-ad-bus", ("fb", "channel", "group"), None,
     "Bus on #/bus: Copenhagen → Kyiv from 519 kr one way, Mon 18 January, 1 change (28.12) — if changed, update facts in posts.py and SOCIAL §48 first; the 18.01 trip is still in the future on 10.01."),
    ("2027-01-11", "46-ad-stats", ("fb", "channel", "group"), None,
     "Figures on #/stats unchanged: 64 256, 31 483 employees, 553 born in 2025 (Statistics Denmark 1.10.2026; next release ~11.02). Monday: jobs post 09:00 in topic 9."),
    ("2027-01-12", "23-phone", ("fb", "channel", "group"), None,
     "All places (coordinator 28.12). Group neighbour that day: the games post — keep at least 90 minutes apart. The operators' arrangement runs to 4.03.2027 — must be out by the end of January; take it down after the 1.03.2027 re-check."),
    ("2027-01-13", "24-diploma", ("fb", "channel", "group"), None,
     "No live numbers. Doctors' stop «до кінця 2027» unchanged on stps.dk."),
    ("2027-01-14", "13-bank", ("fb", "channel", "group"), None,
     "No live numbers. guide_bank unchanged on prod."),
    ("2027-01-15", "26-flights", ("fb", "channel", "group"),
     "re-capture the hook frame on hub (capture.py, free) by 14.01 and re-render: the 24.12 frame shows «Рим 112 kr, вт 23 лютого», and Rome had no 112 kr day on 28.12; the new sha goes into this manifest",
     "No numbers in the texts on purpose. After the re-render run manifest.py again (new sha) and --verify on hub."),
    ("2027-01-16", "06-household", ("fb", "channel", "group"),
     "re-record the guide frame on hub on 15.01 (no paid calls): the frame shows fuel prices dated «вт, 22 груд.»",
     "Telegram text: lowest petrol price in Denmark (fuel_min, 13,49 kr on 24.12). Group neighbour that day: IGU post t9 — keep at least 90 minutes apart."),
    ("2027-01-17", "35-stats", ("fb", "channel", "group"), None,
     "v2 02.01.2027: now voiced (this sha). «9 of 10 outside Copenhagen kommune» unchanged on #/stats (Statistics Denmark 1.10.2026)."),
    ("2027-01-18", "01-jobs", ("fb", "channel"),
     "check on prod by 17.01 20:00 that «Без данської» still shows at least 200 and the nearest-first list looks like the frame (Aarhus, 1 km cards); under 200 → tell the coordinator, no post",
     "Channel and group the same day (coordinator 28.12). Gated automatically: on 18.01 before 08:00 au-video writes the fresh count (mini app #/jobs chip «Без данської», GET /api/v1/jobs english_total), digits only, to au_engagement_config reel:jobs_count:2027-01-18 on hub (tools/au_engagement/db.py, db.rw inside db.session(), INSERT ... ON DUPLICATE KEY UPDATE, then read back); au-engagement's oneshot (was reel0112, retarget to 18.01) sets reel:ok:2027-01-18 = yes if >=200, else reel_daily skips. Update jobs_no_danish in posts.py. Monday: «AU · post · jobs» 09:00 in topic 9 — at least 90 minutes away."),
    ("2027-01-19", "25-bus", ("fb", "channel", "group"),
     "re-capture the hook frame on hub (capture.py, free) by 18.01 and re-render: the 24.12 frame shows «507 kr, пн 18 січня», a trip date that is past on 19.01; the new sha goes into this manifest",
     "No numbers in the texts on purpose. After the re-render run manifest.py again (new sha) and --verify on hub."),
    ("2027-01-20", "04-games", ("fb", "channel", "group"), None,
     "Re-voiced 02.01.2027 «понад 90 ігор», new screen (this sha). On the day: #/games still shows at least 90 games "
     "(02.01: 85 cards + 34 more in «Головоломки (35)»); texts say «понад 90». Never on Facebook or Telegram before."),
    ("2027-01-21", "41-ad-general", ("fb", "channel", "group"), None,
     "Re-voiced 02.01.2027 «понад 700», two rooms «трохи більше за 3 000» (this sha). On the day: flights from 112 kr (Paris "
     "Beauvais 112,06 on 02.01) on #/flights, at least 700 jobs «Без данської» (742 as QA 062 on 02.01), cheapest two-room "
     "above 3 000 kr (3 275 Гольстебро on 02.01); update the facts in posts.py and SOCIAL §41 if they moved. Rome is not named."),
    # 18-games in the Telegram group: it was refused there on 28.12; 01-jobs already went to the group on 28.12 (clip 88442).
    # One reel per day in this manifest (reel_daily reads the first entry of a date), so the group gets 18-games on its own day.
    ("2027-01-22", "18-games", ("group",), None,
     "Telegram group only (FB and the channel had it on 28.12). Re-rendered 02.01.2027 (coordinator): on-screen label «понад 100 ігор» "
     "(was «120 ігор»), voice unchanged («понад сто»), this sha. On the day: #/games still shows more than 100 (119 on 02.01)."),
]
LATER = ("After 21.01 (the coordinator decides): Telegram-only 02, 03, 05, 07, 09 (Facebook had them on 22.12) with numbers refreshed; "
         "#15 (deals) needs a re-record; #17 (events) is not finished. Not published at all: 34 (replaced by 53) and 47 (replaced by 52).")

# Places a day leaves out, and why (default: not scheduled there).
SKIP = {"21-danish": "already on Facebook (posted by the owner 24.12)",
        "01-jobs": "already in the Telegram group (clip under the jobs digest, 28.12)",
        "18-games": "already on Facebook and in the channel (28.12)"}

# Telegram days where the video rides on au-engagement's existing post on the same subject (au-engagement 24.12):
# their caption, our video/cover/button. Their numbers must match the reel (see caption_must_match).
CARRIED = {
    "12-workpermit": "333 000 kr a year (2027 level, SIRI), full-time, collective agreement, company applies for SIRI certification from 1.01.2027, only after it the worker's permit",
    # 18-games: no longer carried by au-engagement's games post (not sent on 30.12) — an ordinary reel with its own caption (au-engagement 26.12)
    "14-kids": "2027: free place up to 224 400 kr a year household income, partial discount up to 697 099 kr a year, parents pay at most 21,3 % from 1.01.2027; 2026 limits 218 100 / 677 499 kr a year until 31.12",
    "19-jan2027": "au-engagement's January-changes text (agreed 23.12)",
}

PLACE = {"fb": ("facebook", "sfb"), "channel": ("telegram_channel", "sch"), "group": ("telegram_group", "sgr")}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def probe(p):
    """Duration in seconds via ffprobe (reels without qa/qa.json); the venv copy on hub, PATH on air."""
    exe = PROMO / ".venv" / "bin" / "ffprobe"
    exe = str(exe) if exe.exists() else shutil.which("ffprobe")
    if not exe or not pathlib.Path(p).exists():
        return None
    r = subprocess.run([exe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True)
    try:
        return round(float(r.stdout.strip()), 2)
    except ValueError:
        return None


def fileinfo(p):
    p = pathlib.Path(p)
    return {"path": str(p), "bytes": p.stat().st_size, "sha256": sha(p)} if p.exists() else {"path": str(p), "missing": True}


def social_sections():
    text = SOCIAL.read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r"^## (\d+)\. .*?$(.*?)(?=^## |\Z)", text, re.S | re.M):
        body = m.group(2)
        blocks = re.findall(r"\*\*(Заголовок|Опис|Перший коментар)\*\*\s*```\n(.*?)\n```", body, re.S)
        head = text[m.start():m.start() + 300].splitlines()[0]
        out[m.group(1).zfill(2)] = {**{k: v.strip() for k, v in blocks},
                                     "topic": re.sub(r"^## \d+\. (.*?)(?: — `.*`)?$", r"\1", head).strip()}
    return out


def relabel(url, num, label):
    """Put this place's source label on an app link: startapp=X[__anything] → startapp=X__<label><NN>; bot links ?start=rz_…_fb → _<label><NN>."""
    if "startapp=" in url:
        return re.sub(r"startapp=([A-Za-z0-9_]+?)(?:__[A-Za-z0-9]*)?(?=$|[&\s])", lambda m: f"startapp={m.group(1)}__{label}{num}", url)
    if "start=rz_" in url:
        # bot deep links («Разом»): rz_…_s{ch|gr|fb}NN, two digits, lower case (au-together, live on prod 24.12 11:21);
        # the old _fb still opens but is counted as plain «fb».
        return re.sub(r"start=(rz_[a-z_]+?)(?:_fb|_s(?:ch|gr|fb)\d\d)?(?=$|[&\s])", lambda m: f"start={m.group(1)}_{label}{num}", url)
    return url


# Group ad reels the owner posts himself (brief 29.12): drafts, never in the manifest.
NOT_IN_MANIFEST = {"54-ad-work-home", "55-ad-fly-events", "56-ad-firms-deals", "60-longform-app"}   # 60: 16:9 YouTube film, not a reel


def catalog(soc, posts):
    """Every reel that exists (has an mp4), for «is there a reel on this already?»: topic = SOCIAL heading, section = app section."""
    out = []
    for d in sorted((PROMO / "pilots").iterdir()):
        mp4 = d / "out" / f"au-{d.name}.mp4"
        if not mp4.exists() or d.name in NOT_IN_MANIFEST:
            continue
        num, p = d.name[:2], posts.get(d.name, {})
        out.append({"reel": d.name, "topic": soc.get(num, {}).get("topic"), "fb_title": soc.get(num, {}).get("Заголовок"),
                    "section": p.get("section"), "scheduled": next((c[0] for c in CAL if c[1] == d.name), None)})
    return out


def build():
    soc, posts = social_sections(), {p["pilot"]: p for p in json.load(open(POSTS, encoding="utf-8"))}
    days = []
    for date, reel, places, cond, recheck in CAL:
        num = reel[:2]
        d = PROMO / "pilots" / reel
        qa = json.load(open(d / "qa" / "qa.json")) if (d / "qa" / "qa.json").exists() else {}
        dur = qa.get("duration") or probe(d / "out" / f"au-{reel}.mp4")
        e = {"date": date, "reel": reel, "topic": soc.get(num, {}).get("topic"), "status": "conditional" if cond else "go", "condition": cond,
             "video": {**fileinfo(d / "out" / f"au-{reel}.mp4"), "duration_s": dur},
             "cover": fileinfo(d / "out" / f"au-{reel}-cover.png"),
             "srt": fileinfo(d / "out" / f"au-{reel}.srt"),
             "recheck_on_the_day": recheck, "places": {}}
        s = soc.get(num, {})
        for key in ("fb", "channel", "group"):
            name, label = PLACE[key]
            if key not in places:
                e["places"][name] = {"skip": True, "reason": SKIP.get(reel, "not scheduled for this place that day")}
                continue
            if key == "fb":
                fc = s.get("Перший коментар", "")
                link = (re.findall(r"https://t\.me/\S+", fc) or [""])[0]
                new = relabel(link, num, label)
                e["places"][name] = {"title": s.get("Заголовок"), "description": s.get("Опис"),
                                     "first_comment": fc.replace(link, new) if link else fc, "link": new,
                                     "src": re.split(r"start(?:app)?=", new)[-1] if new else None,
                                     "note": "first comment right after publishing, then pin it"}
            else:
                p = posts.get(reel)
                if reel == "19-jan2027":
                    e["places"][name] = {"text_html": None, "note": "au-engagement's own January post (2.01 10:30) with this video; no text from here"}
                    continue
                if not p:
                    e["places"][name] = {"missing": "no Telegram text in posts.json"}
                    continue
                kb = json.loads(json.dumps(p["reply_markup"]))
                carried = CARRIED.get(reel)
                main = kb["inline_keyboard"][0][0]
                main["url"] = relabel(main["url"], num, label)
                e["places"][name] = {"parse_mode": "HTML", "text_html": p["long"], "reply_markup": kb, "link": main["url"],
                                     "src": re.split(r"start(?:app)?=", main["url"])[-1],
                                     "live_facts": {k: v["value"] + " (as of " + v["as_of"] + "; " + v["source"] + ")" for k, v in p["facts"].items()},
                                     **({"caption_owner": "au-engagement (existing post on the same subject; text_html here is the fallback)",
                                         "caption_must_match": carried} if carried else {})}
        days.append(e)
    man = {"generated_by": "promo/manifest.py (video session)", "timezone": TZ,
           "rule": "one reel a day, the same reel in every place, daily until every finished reel is out; a 'conditional' day goes out only when its condition is confirmed by the coordinator; Telegram group: at most 3 bot posts a day until 11.01, at least 90 minutes apart",
           "labels": {"facebook": "__sfbNN", "telegram_channel": "__schNN", "telegram_group": "__sgrNN"},
           "later": LATER, "days": days,
           "reels": catalog(soc, posts)}
    OUT.mkdir(exist_ok=True)
    (OUT / "manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    md = ["# Календар публікацій (генерує promo/manifest.py; не редагувати вручну)\n",
          "Один ролик на день, той самий у Facebook, каналі й групі. Facebook — au-ads, Telegram — au-engagement. Мітки: FB `__sfbNN`, канал `__schNN`, група `__sgrNN`.\n",
          "| Дата | Ролик | Куди | Умова | Перевірити в день публікації |", "|---|---|---|---|---|"]
    for e in days:
        where = ", ".join(k for k, v in e["places"].items() if not v.get("skip"))
        md.append(f"| {e['date']} | {e['reel']} | {where} | {e['condition'] or '—'} | {e['recheck_on_the_day']} |")
    md += ["", f"Далі: {LATER}", ""]
    (OUT / "MANIFEST.uk.md").write_text("\n".join(md), encoding="utf-8")
    bad = [(e["reel"], k) for e in days for k in ("video", "cover", "srt") if e[k].get("missing")]
    bad += [(e["reel"], n) for e in days for n, v in e["places"].items() if v.get("missing")]
    for e in days:
        print(e["date"], e["reel"], e["status"], e["video"].get("bytes"), {n: v.get("src") for n, v in e["places"].items()})
    if bad:
        sys.exit(f"missing: {bad}")


def verify():
    man = json.load(open(OUT / "manifest.json", encoding="utf-8"))
    bad = 0
    for e in man["days"]:
        for k in ("video", "cover", "srt"):
            f = e[k]
            ok = pathlib.Path(f["path"]).exists() and sha(f["path"]) == f["sha256"]
            bad += not ok
            print("OK " if ok else "BAD", e["date"], f["path"])
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    verify() if "--verify" in sys.argv else build()
