"""Post the AU reels to YouTube (Shorts) and LinkedIn (through JaDel) — one video per platform per day. Runs on hub.

DRY RUN BY DEFAULT: nothing leaves the machine without --live.

  promo/.venv/bin/python promo/publish/xpost.py status                 # ledger + what would go next
  promo/.venv/bin/python promo/publish/xpost.py run                    # dry run: every check, the exact payloads, no calls
  promo/.venv/bin/python promo/publish/xpost.py run --live [--only youtube|linkedin]
      [--reel <id>]            that reel instead of the next one (same checks; still one new post a day)
      [--run-at <ISO time>]    LinkedIn only: schedule for later (e.g. 2027-01-02T08:00Z); a later run reads it back
  promo/.venv/bin/python promo/publish/xpost.py verify                 # read back every posted video (live read, no writes)
  promo/.venv/bin/python promo/publish/xpost.py check-youtube          # refresh the token, name its channel (read only)
  python3 promo/publish/yt_signin.py                                   # one-time owner sign-in, on air (see that file)

Plan: docs/au-promo-video/xpost.json (built by xpost_texts.py). An entry goes out only when ready is true, its file still
has the sha256 of the plan (reel 12 = v3), and the platform text exists.

YouTube access, outside git, in $AU_YOUTUBE_HOME (default ~/.config/au-youtube, folder 0700):
  client.json         0600  the Google "Desktop app" OAuth client JSON as downloaded from Cloud Console
                            (or YT_CLIENT_ID / YT_CLIENT_SECRET in .env)
  token.json          0600  the owner's refresh token (yt_signin.py writes it on air and moves it here)
Scopes: youtube.upload + youtube.readonly only (owner's choice). No force-ssl → no captions.insert and no comments;
the reels carry burned-in subtitles.

Other state, outside git, in $XPOST_HOME (default ~/.au-xpost, folder 0700):
  .env                0600  JADEL_API_KEY (jd_sk_…, scopes posts:write posts:read media:write channels:read),
                            JADEL_LINKEDIN_CHANNEL_ID (optional: found by the page URN), JADEL_BASE (optional)

Targets are fixed (owner facts, 1.01.2027): YouTube channel UCpTQzrZ-rUooAcwAAGy4bcw (brand account, @AktiveUkraineredk),
LinkedIn page urn:li:organization:93636544 («Aktive Ukrainere»). Before the first write of every post the uploader
asks YouTube (channels.list mine=true) / JaDel (GET /channels) who it would post as and refuses anything else — a personal
profile, another page, another channel.
  ledger.jsonl              append-only: every step with its ids, so a stop/crash resumes and nothing is posted twice
  STOP                      if this file exists, nothing starts and a running job stops before its next step

YouTube: resumable upload (session URL logged BEFORE bytes move; on restart the session is asked for its offset), then
thumbnail (cover → JPEG ≤ 2 MB), captions only if a token ever carries youtube.force-ssl (today it does not: skipped
and logged), read-back of status/title. Not made for kids, language uk, category 22, public. Quota: upload ~100 units
(own bucket), thumbnail 50 of 10 000/day.
LinkedIn: JaDel public API (Bearer jd_sk_…, Idempotency-Key on every write): asset upload → idea → variant on the
LinkedIn channel → attach video → schedule now → poll the variant until published/failed, read back external_url.
"""
import datetime as dt, hashlib, io, json, os, pathlib, secrets, sys, time

import requests

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import video_families  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
PLAN = ROOT / "docs" / "au-promo-video" / "xpost.json"
HOME = pathlib.Path(os.environ.get("XPOST_HOME", pathlib.Path.home() / ".au-xpost"))
YTDIR = pathlib.Path(os.environ.get("AU_YOUTUBE_HOME", pathlib.Path.home() / ".config" / "au-youtube"))
ENV, LEDGER, STOP = HOME / ".env", HOME / "ledger.jsonl", HOME / "STOP"
CLIENT, TOKEN = YTDIR / "client.json", YTDIR / "token.json"
YT_CHANNEL = "UCpTQzrZ-rUooAcwAAGy4bcw"           # «Aktive Ukrainere dk», @AktiveUkraineredk (brand account)
LI_AUTHOR = "urn:li:organization:93636544"        # LinkedIn page «Aktive Ukrainere» — never a personal profile
TZ = dt.timezone(dt.timedelta(hours=1))   # Copenhagen winter time; the day boundary only gates "one per day"
YT_API, YT_UP = "https://www.googleapis.com/youtube/v3", "https://www.googleapis.com/upload/youtube/v3"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly"]
CHUNK = 8 * 1024 * 1024   # multiple of 256 KiB, as the resumable protocol requires
PLATFORMS = ("youtube", "linkedin")


class Stop(Exception):
    pass


# ---------- state ----------

def env():
    out = {}
    if ENV.exists():
        for line in ENV.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1); out[k.strip()] = v.strip().strip('"')
    return out


def private(p):
    return p.exists() and (p.stat().st_mode & 0o077) == 0


def yt_client(cfg):
    """(client_id, client_secret) from youtube-client.json (Cloud Console download, 0600) or .env; None if neither."""
    if CLIENT.exists():
        if not private(CLIENT):
            raise SystemExit(f"{CLIENT} must be 0600 (chmod 600)")
        j = json.loads(CLIENT.read_text()); j = j.get("installed") or j.get("web") or j
        return j["client_id"], j["client_secret"]
    if cfg.get("YT_CLIENT_ID") and cfg.get("YT_CLIENT_SECRET") and private(ENV):
        return cfg["YT_CLIENT_ID"], cfg["YT_CLIENT_SECRET"]
    return None


def ledger():
    return [json.loads(x) for x in LEDGER.read_text().splitlines() if x.strip()] if LEDGER.exists() else []


def log(**row):
    HOME.mkdir(mode=0o700, exist_ok=True)
    row = {"ts": dt.datetime.now(TZ).isoformat(timespec="seconds"), **row}
    with LEDGER.open("a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("  ledger:", {k: v for k, v in row.items() if k not in ("ts",)})
    return row


def steps(platform, reel):
    """Latest value of every step logged for this platform + reel (the resume point)."""
    s = {}
    for r in ledger():
        if r.get("platform") == platform and r.get("reel") == reel:
            s[r["step"]] = r
    return s


def now():
    return dt.datetime.now(TZ)


def parse_time(s):
    """ISO time with a zone (Z or ±hh:mm) → aware datetime; a time without a zone is refused."""
    t = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise SystemExit(f"--run-at {s}: give a zone, e.g. 2027-01-02T08:00Z or 2027-01-02T09:00+01:00")
    return t


def post_day(r):
    """The day a ledger row's post goes out: its run_at when scheduled for later, else when it was logged."""
    return (parse_time(r["run_at"]).astimezone(TZ) if r.get("run_at") else dt.datetime.fromisoformat(r["ts"])).date()


def posted_today(platform):
    today = now().date()
    return [r for r in ledger() if r.get("platform") == platform and r["step"] in ("uploaded", "scheduled")
            and post_day(r) == today]


def waiting_for_run_at(platform):
    """Reels scheduled for a time still in the future (started, not done, and that is expected)."""
    out = set()
    for e in plan():
        s = steps(platform, e["reel"])
        r = s.get("scheduled")
        if r and "done" not in s and r.get("run_at") and parse_time(r["run_at"]) > now():
            out.add(e["reel"])
    return out


def check_stop():
    if STOP.exists():
        raise Stop(f"{STOP} exists")


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def plan():
    return json.loads(PLAN.read_text())["reels"]


def done_as_related(platform, reel):
    """Another version or part of this video already done on this platform (video_families.py), or None."""
    return next((o for o in video_families.related(reel) if "done" in steps(platform, o)), None)


def problems(e, platform):
    """Why this entry may not go out on this platform now ([] = it may)."""
    out = []
    other = done_as_related(platform, e["reel"])
    if other:
        out.append(f"{platform} already has {other}, another version or part of this video (owner 01.01.2027: no repeats)")
    if not e.get("ready"):
        out.append("ready is false: " + (e.get("recheck") or "recheck first"))
    if platform == "linkedin" and "text" not in e["linkedin"]:
        out.append("no LinkedIn text: " + e["linkedin"].get("skip", ""))
    v = ROOT / e["video"]
    if not v.exists():
        out.append(f"missing {e['video']}")
    elif sha256(v) != e["sha256"]:
        out.append(f"{e['video']} changed since the plan (sha256) — rebuild xpost.json or restore the file")
    if platform == "linkedin" and e.get("longform"):
        out.append("long-form is YouTube only")
    for k in ("cover", "srt"):
        if e.get(k) and not (ROOT / e[k]).exists():
            out.append(f"missing {e[k]}")
    return out


def next_entry(platform, reel=None):
    rows = plan()
    if platform == "linkedin":     # LinkedIn keeps its own order (xpost_texts.LI_ORDER); entries without one go last
        rows = sorted(rows, key=lambda e: (e["linkedin"].get("order") is None, e["linkedin"].get("order") or 0, e["order"]))
    if reel:
        rows = [e for e in rows if e["reel"] == reel]
        if not rows:
            raise SystemExit(f"--reel {reel}: not in {PLAN.name}")
    for e in rows:
        s = steps(platform, e["reel"])
        if "done" in s:
            if reel:
                print(f"  --reel {reel}: already done on {platform}")
            continue
        if platform == "linkedin" and ("text" not in e["linkedin"] or e.get("longform")):
            continue
        if s:              # started earlier and not done: resume it before anything new
            return e, True
        if not problems(e, platform):
            return e, False
    return None, False


# ---------- YouTube ----------

def yt_token(cfg):
    if not private(TOKEN):
        raise SystemExit(f"{TOKEN} missing or not 0600: run yt_signin.py on air first")
    t = json.loads(TOKEN.read_text()); cid, csec = yt_client(cfg)
    r = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
        "client_id": cid, "client_secret": csec,
        "refresh_token": t["refresh_token"], "grant_type": "refresh_token"})
    if r.status_code != 200:
        raise SystemExit(f"YouTube token refresh failed {r.status_code}: {r.text[:300]} — run yt_signin.py on air again")
    j = r.json()
    return j["access_token"], t.get("scope", j.get("scope", ""))


def yt_channel(tok):
    """The channel this token uploads to (the one picked at sign-in). Refuses anything but YT_CHANNEL."""
    r = requests.get(f"{YT_API}/channels", params={"part": "id,snippet", "mine": "true"},
                     headers={"Authorization": f"Bearer {tok}"}, timeout=30)
    items = r.json().get("items", []) if r.status_code == 200 else []
    got = [(i["id"], i.get("snippet", {}).get("title", "")) for i in items]
    if [g[0] for g in got] != [YT_CHANNEL]:
        raise SystemExit(f"YouTube token is for {got or r.status_code}, not {YT_CHANNEL} — run yt_signin.py on air and "
                         f"pick «Aktive Ukrainere dk» at sign-in; nothing sent")
    return got[0]


def yt_body(e):
    y = e["youtube"]
    return {"snippet": {"title": y["title"], "description": y["description"], "tags": y["tags"],
                        "categoryId": y["category_id"], "defaultLanguage": y["language"],
                        "defaultAudioLanguage": y["language"]},
            "status": {"privacyStatus": y["privacy"], "selfDeclaredMadeForKids": y["made_for_kids"],
                       "embeddable": True, "license": "youtube"}}


def yt_upload(e, tok):
    """Resumable upload; returns the video id. The session URL is logged before the first byte."""
    video = ROOT / e["video"]; size = video.stat().st_size; h = {"Authorization": f"Bearer {tok}"}
    s = steps("youtube", e["reel"])
    if "uploaded" in s:
        return s["uploaded"]["video_id"]
    url = s.get("session", {}).get("url")
    offset = 0
    if url:   # ask the old session where it stopped
        r = requests.put(url, headers={**h, "Content-Length": "0", "Content-Range": f"bytes */{size}"}, timeout=60)
        if r.status_code in (200, 201):
            vid = r.json()["id"]; log(platform="youtube", reel=e["reel"], step="uploaded", video_id=vid, resumed=True)
            return vid
        if r.status_code == 308:
            rng = r.headers.get("Range"); offset = int(rng.split("-")[1]) + 1 if rng else 0
            print(f"  resuming session at byte {offset} of {size}")
        else:
            print(f"  old session answered {r.status_code}; starting a new one"); url = None
    if not url:
        r = requests.post(f"{YT_UP}/videos?uploadType=resumable&part=snippet,status", json=yt_body(e), timeout=60,
                          headers={**h, "X-Upload-Content-Length": str(size), "X-Upload-Content-Type": "video/mp4"})
        if r.status_code != 200:
            raise SystemExit(f"videos.insert session {r.status_code}: {r.text[:400]}")
        url = r.headers["Location"]
        log(platform="youtube", reel=e["reel"], step="session", url=url, sha256=e["sha256"])
    with open(video, "rb") as f:
        while True:
            check_stop()
            f.seek(offset); chunk = f.read(CHUNK); end = offset + len(chunk) - 1
            r = requests.put(url, data=chunk, timeout=300, headers={
                **h, "Content-Length": str(len(chunk)), "Content-Range": f"bytes {offset}-{end}/{size}"})
            if r.status_code in (200, 201):
                vid = r.json()["id"]
                log(platform="youtube", reel=e["reel"], step="uploaded", video_id=vid, url=yt_url(e, vid))
                return vid
            if r.status_code != 308:
                raise SystemExit(f"upload chunk {r.status_code}: {r.text[:400]} (rerun resumes)")
            rng = r.headers.get("Range"); offset = int(rng.split("-")[1]) + 1 if rng else 0


def yt_url(e, vid):
    return f"https://www.youtube.com/watch?v={vid}" if e.get("longform") else f"https://youtube.com/shorts/{vid}"


def yt_get(vid, tok, parts="status,snippet,processingDetails"):
    r = requests.get(f"{YT_API}/videos", params={"part": parts, "id": vid}, timeout=30,
                     headers={"Authorization": f"Bearer {tok}"})
    r.raise_for_status()
    items = r.json().get("items", [])
    return items[0] if items else None


def cover_jpeg(p):
    from PIL import Image
    if str(p).endswith(".jpg") and p.stat().st_size <= 2_000_000:
        return p.read_bytes()
    im = Image.open(p).convert("RGB")
    for q in (90, 82, 74, 66):
        b = io.BytesIO(); im.save(b, "JPEG", quality=q, optimize=True)
        if b.tell() <= 2_000_000:
            return b.getvalue()
    im.thumbnail((720, 1280)); b = io.BytesIO(); im.save(b, "JPEG", quality=80); return b.getvalue()


def yt_finish(e, vid, tok, scope):
    s = steps("youtube", e["reel"]); h = {"Authorization": f"Bearer {tok}"}
    for _ in range(40):   # thumbnails on Shorts only after processing succeeded (thumbnails.set docs)
        check_stop()
        it = yt_get(vid, tok)
        st = ((it or {}).get("processingDetails") or {}).get("processingStatus")
        if st in ("succeeded", "failed", "terminated") or it is None:
            break
        time.sleep(15)
    if "thumbnail" not in s:
        r = requests.post(f"{YT_UP}/thumbnails/set", params={"videoId": vid}, data=cover_jpeg(ROOT / e["cover"]),
                          headers={**h, "Content-Type": "image/jpeg"}, timeout=120)
        log(platform="youtube", reel=e["reel"], step="thumbnail", ok=r.ok, code=r.status_code,
            note="" if r.ok else r.text[:200] + " (custom thumbnails need a phone-verified channel)")
    if "captions" not in s:
        if not e.get("srt"):
            log(platform="youtube", reel=e["reel"], step="captions", ok=True, note="no voice, no captions")
        elif "youtube.force-ssl" not in scope:
            log(platform="youtube", reel=e["reel"], step="captions", ok=True,
                note="not sent: scopes are upload+readonly by the owner's choice; subtitles are burned in")
        else:
            meta = json.dumps({"snippet": {"videoId": vid, "language": "uk", "name": "Українська", "isDraft": False}})
            bnd = "xpost" + secrets.token_hex(8)
            body = (f"--{bnd}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{meta}\r\n"
                    f"--{bnd}\r\nContent-Type: application/octet-stream\r\n\r\n").encode() + \
                (ROOT / e["srt"]).read_bytes() + f"\r\n--{bnd}--\r\n".encode()
            r = requests.post(f"{YT_UP}/captions", params={"part": "snippet", "uploadType": "multipart"}, data=body,
                              headers={**h, "Content-Type": f"multipart/related; boundary={bnd}"}, timeout=120)
            log(platform="youtube", reel=e["reel"], step="captions", ok=r.ok, code=r.status_code,
                note="" if r.ok else r.text[:200])
    it = yt_get(vid, tok) or {}
    st, sn = it.get("status", {}), it.get("snippet", {})
    ok = bool(it) and sn.get("title") == e["youtube"]["title"] and st.get("uploadStatus") in ("uploaded", "processed")
    log(platform="youtube", reel=e["reel"], step="done" if ok else "readback_mismatch", video_id=vid,
        url=yt_url(e, vid), privacy=st.get("privacyStatus"), upload=st.get("uploadStatus"),
        kids=st.get("selfDeclaredMadeForKids"), title_ok=sn.get("title") == e["youtube"]["title"])


# ---------- LinkedIn via JaDel ----------

def jd(cfg):
    base = cfg.get("JADEL_BASE", "https://jadel.dk/api/v1").rstrip("/")

    def call(method, path, reel, step, key=None, headers=None, **kw):
        h = {"Authorization": f"Bearer {cfg['JADEL_API_KEY']}", **(headers or {})}
        if method != "GET":
            h["Idempotency-Key"] = hashlib.sha256((key or f"au-xpost:{reel}:{step}").encode()).hexdigest()[:40]
        r = requests.request(method, base + path, headers=h, timeout=300, **kw)
        if r.status_code == 422 and "idempotency_key_reused" in r.text:
            raise KeyReused(f"JaDel {method} {path}: {r.text[:200]}")
        if r.status_code >= 300:
            raise SystemExit(f"JaDel {method} {path} → {r.status_code}: {r.text[:400]}")
        return r.json() if r.content else {}
    return call


class KeyReused(Exception):
    """JaDel saw this Idempotency-Key before with a different body (422 idempotency_key_reused)."""


def li_asset_body(path, digest):
    """Multipart body for POST /assets, byte-identical on every attempt (fixed boundary from the file hash), so a
    retry under the same Idempotency-Key replays the first answer instead of 422 idempotency_key_reused."""
    from urllib3 import encode_multipart_formdata
    return encode_multipart_formdata(
        [("folder", "au-reels"), ("file", (pathlib.Path(path).name, pathlib.Path(path).read_bytes(), "video/mp4"))],
        boundary="au-xpost-" + digest[:32])


def li_channel(cfg):
    """JaDel channel id that posts as LI_AUTHOR. Refuses a personal profile, another page or an unhealthy channel."""
    call = jd(cfg)
    rows = [c for c in call("GET", "/channels", "-", "channels").get("channels", []) if c.get("provider") == "linkedin"]
    want = cfg.get("JADEL_LINKEDIN_CHANNEL_ID")
    hit = [c for c in rows if c.get("external_id") == LI_AUTHOR and (not want or c["id"] == want)]
    if len(hit) != 1:
        seen = [(c["id"], c.get("external_id"), c.get("handle")) for c in rows]
        raise SystemExit(f"JaDel has no single LinkedIn channel posting as {LI_AUTHOR}"
                         f"{' with id ' + want if want else ''}: {seen} — reconnect the page in JaDel; nothing sent")
    if hit[0].get("status") != "active":
        raise SystemExit(f"JaDel LinkedIn channel {hit[0]['id']} status {hit[0].get('status')}: "
                         f"{hit[0].get('status_reason')} — nothing sent")
    return hit[0]["id"]


def li_post(e, cfg, run_at=None):
    call, reel, s = jd(cfg), e["reel"], steps("linkedin", e["reel"])
    sch = s.get("scheduled", {})
    if sch.get("run_at") and parse_time(sch["run_at"]) > now() and "done" not in s:
        print(f"  scheduled for {sch['run_at']} — not due yet; a run after that reads it back")
        return
    ch, text = li_channel(cfg), e["linkedin"]["text"]
    if "asset" not in s:
        check_stop()
        body, ctype = li_asset_body(ROOT / e["video"], e["sha256"])
        key = f"au-xpost:{reel}:asset:{e['sha256'][:16]}"
        try:
            a = call("POST", "/assets", reel, "asset", key=key, data=body, headers={"Content-Type": ctype})
        except KeyReused:
            # that key went out earlier with another body (an older run); JaDel dedups assets by content, so one
            # more try under a fresh key cannot make a second asset
            a = call("POST", "/assets", reel, "asset", key=key + ":retry", data=body, headers={"Content-Type": ctype})
        # JaDel answers {"deduplicated": …, "asset": {"id": …}}; a flat {"id": …} is read too
        aid = (a["asset"] if isinstance(a.get("asset"), dict) else a)["id"]
        s["asset"] = log(platform="linkedin", reel=reel, step="asset", asset_id=aid,
                         deduplicated=a.get("deduplicated"))
    if "idea" not in s:
        check_stop()
        i = call("POST", "/ideas", reel, "idea", json={"text": text})
        s["idea"] = log(platform="linkedin", reel=reel, step="idea", idea_id=i["id"])
    idea = s["idea"]["idea_id"]
    if "variant" not in s:
        check_stop()
        cur = call("GET", f"/ideas/{idea}", reel, "get")
        v = next((x for x in cur.get("variants", []) if x.get("channel_id") == ch), None) or \
            call("POST", f"/ideas/{idea}/variants", reel, "variant", json={"channel_id": ch, "text": text})
        s["variant"] = log(platform="linkedin", reel=reel, step="variant", variant_id=v["id"])
    var = s["variant"]["variant_id"]
    if "attached" not in s:
        check_stop()
        call("POST", f"/assets/attach/{idea}/{var}", reel, "attach", json={"asset_ids": [s["asset"]["asset_id"]]})
        s["attached"] = log(platform="linkedin", reel=reel, step="attached")
    if "scheduled" not in s:
        check_stop()
        call("POST", f"/ideas/{idea}/schedule", reel, "schedule", json={"run_at": run_at})
        s["scheduled"] = log(platform="linkedin", reel=reel, step="scheduled", idea_id=idea, variant_id=var,
                             **({"run_at": run_at} if run_at else {}))
        if run_at:
            print(f"  scheduled for {run_at}; a run after that reads it back and logs done")
            return
    for _ in range(40):
        check_stop()
        cur = call("GET", f"/ideas/{idea}", reel, "get")
        v = next((x for x in cur.get("variants", []) if x.get("id") == var), {})
        if v.get("status") in ("published", "failed", "needs_action"):
            break
        time.sleep(15)
    ok = v.get("status") == "published" and bool(v.get("external_url"))
    log(platform="linkedin", reel=reel, step="done" if ok else "readback_mismatch", status=v.get("status"),
        url=v.get("external_url"), idea_id=idea, variant_id=var)


# ---------- commands ----------

def dry(e, platform, resume, run_at=None):
    print(f"\n[{platform}] next: #{e['order']} {e['reel']}" + (" (resume)" if resume else ""))
    bad = problems(e, platform)
    print("  checks:", "OK" if not bad else bad)
    print(f"  file: {e['video']} · {e['duration_s']} s · {e['size'][0]}×{e['size'][1]} · sha256 {e['sha256'][:12]}")
    if platform == "youtube":
        b = yt_body(e)
        print(f"  POST {YT_UP}/videos?uploadType=resumable&part=snippet,status")
        print("   ", json.dumps({**b, "snippet": {**b["snippet"], "description": b["snippet"]["description"][:120] + "…"}},
                                ensure_ascii=False))
        print(f"  then: PUT bytes in {CHUNK // 1048576} MiB chunks · thumbnails.set ← {e['cover']} (JPEG ≤ 2 MB) · "
              f"captions: not sent (no force-ssl scope; burned-in subtitles) · videos.list read-back"
              + (" · LONG-FORM (16:9): the Shorts link to it as «related video» (set in YouTube Studio)" if e.get("longform") else ""))
    else:
        print("  JaDel: POST /assets (video) → POST /ideas → POST /ideas/{id}/variants {channel_id} → "
              "POST /assets/attach → POST /ideas/{id}/schedule {run_at:" + (run_at or "null") + "} → "
              + ("read back by a later run" if run_at else "GET /ideas/{id} until published"))
        print("  text:", e["linkedin"]["text"][:160].replace("\n", " ") + "…")
    return not bad


def cmd_run(live, only, reel=None, run_at=None):
    check_stop()
    cfg = env()
    if run_at:
        if only != "linkedin":
            raise SystemExit("--run-at is for LinkedIn only: add --only linkedin")
        if parse_time(run_at) <= now():
            raise SystemExit(f"--run-at {run_at} is not in the future")
    for platform in ([only] if only else PLATFORMS):
        e, resume = next_entry(platform, reel)
        today = posted_today(platform)
        if today and not resume:     # a resume only finishes a post already started; it never makes a new one
            print(f"\n[{platform}] already posted today: {today[-1]['reel']} — one per day, skipping"); continue
        if not e:
            print(f"\n[{platform}] nothing eligible (all posted, or waiting on ready/recheck)"); continue
        ok = dry(e, platform, resume, run_at)
        if platform == "youtube":
            try:
                miss = [] if yt_client(cfg) else [f"{CLIENT} (0600)"]
            except SystemExit as err:
                miss = [str(err)]
            if not private(TOKEN):
                miss.append(f"{TOKEN} missing or not 0600")
            print(f"  posts as: YouTube channel {YT_CHANNEL} (checked live before the first byte)")
        else:
            miss = ([] if cfg.get("JADEL_API_KEY") else ["JADEL_API_KEY"]) + ([] if private(ENV) else [f"{ENV} missing or not 0600"])
            print(f"  posts as: {LI_AUTHOR} via its JaDel channel (checked live before the first write)")
        print("  secrets:", "present" if not miss else f"MISSING {miss}")
        if not live:
            print("  DRY RUN — nothing sent (add --live)"); continue
        if not ok or miss:
            print("  not sent: fix the above first"); continue
        try:
            if platform == "youtube":
                tok, scope = yt_token(cfg)
                yt_channel(tok)
                vid = yt_upload(e, tok)
                yt_finish(e, vid, tok, scope)
            else:
                li_post(e, cfg, run_at)
        except Stop as s:
            print(f"  stopped: {s} (rerun resumes)"); return


def cmd_status():
    L = ledger()
    print(f"plan {PLAN.relative_to(ROOT)} · state {HOME} · STOP {'ON' if STOP.exists() else 'off'} · "
          f".env {'0600' if private(ENV) else 'missing/open'} · youtube client {'0600' if private(CLIENT) else 'missing'} · "
          f"youtube token {'0600' if private(TOKEN) else 'missing'}\n"
          f"targets: YouTube {YT_CHANNEL} · LinkedIn {LI_AUTHOR}")
    for platform in PLATFORMS:
        donev = [r for r in L if r.get("platform") == platform and r["step"] == "done"]
        print(f"\n{platform}: {len(donev)} done" + "".join(f"\n  {r['ts'][:16]} {r['reel']} {r.get('url')}" for r in donev))
        for e in plan():
            s = steps(platform, e["reel"])
            if "done" in s:
                continue
            why = problems(e, platform)
            state = "in progress: " + ",".join(s) if s else ("eligible" if not why else "waiting: " + "; ".join(why))
            print(f"  #{e['order']:>2} {e['reel']:<16} {state[:150]}")


def cmd_verify():
    cfg = env(); tok = None
    for r in ledger():
        if r["step"] != "done":
            continue
        if r["platform"] == "youtube":
            tok = tok or yt_token(cfg)[0]
            it = yt_get(r["video_id"], tok) or {}
            st = it.get("status", {})
            print(f"youtube {r['reel']}: {r['url']} privacy={st.get('privacyStatus')} upload={st.get('uploadStatus')} "
                  f"kids={st.get('selfDeclaredMadeForKids')}" + ("" if it else "  GONE"))
        else:
            cur = jd(cfg)("GET", f"/ideas/{r['idea_id']}", r["reel"], "get")
            v = next((x for x in cur.get("variants", []) if x.get("id") == r["variant_id"]), {})
            print(f"linkedin {r['reel']}: {v.get('status')} {v.get('external_url')}")


def main():
    a = sys.argv[1:]
    cmd = a[0] if a else "status"
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    only = opt("--only")
    if cmd == "run":
        cmd_run("--live" in a, only, opt("--reel"), opt("--run-at"))
    elif cmd == "status":
        cmd_status()
    elif cmd == "verify":
        cmd_verify()
    elif cmd == "check-youtube":
        tok, scope = yt_token(env())
        cid, title = yt_channel(tok)
        print(f"OK: token refreshes, channel {cid} «{title}», scopes: {scope}")
    elif cmd == "auth-youtube":
        raise SystemExit("sign-in moved to promo/publish/yt_signin.py (run it on air)")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
