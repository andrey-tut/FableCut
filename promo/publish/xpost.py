"""Post the AU reels to YouTube (Shorts) and LinkedIn (through JaDel) — one video per platform per day. Runs on hub.

DRY RUN BY DEFAULT: nothing leaves the machine without --live.

  promo/.venv/bin/python promo/publish/xpost.py status                 # ledger + what would go next
  promo/.venv/bin/python promo/publish/xpost.py run                    # dry run: every check, the exact payloads, no calls
  promo/.venv/bin/python promo/publish/xpost.py run --live [--only youtube|linkedin]
  promo/.venv/bin/python promo/publish/xpost.py verify                 # read back every posted video (live read, no writes)
  promo/.venv/bin/python promo/publish/xpost.py auth-youtube [--port 8765]   # one-time owner sign-in (opens a URL)

Plan: docs/au-promo-video/xpost.json (built by xpost_texts.py). An entry goes out only when ready is true, its file still
has the sha256 of the plan (reel 12 = v3), and the platform text exists.

State, outside git, in $XPOST_HOME (default ~/.au-xpost, folder 0700):
  youtube-client.json 0600  the Google "Desktop app" OAuth client JSON as downloaded from Cloud Console
                            (or YT_CLIENT_ID / YT_CLIENT_SECRET in .env)
  youtube-token.json  0600  the owner's refresh token (auth-youtube writes it)
  .env                0600  JADEL_API_KEY (jd_sk_…, scopes posts:write posts:read media:write channels:read),
                            JADEL_LINKEDIN_CHANNEL_ID (optional: found by the page URN), JADEL_BASE (optional)

Targets are fixed (owner facts, 1.01.2027): YouTube channel UCpTQzrZ-rUooAcwAAGy4bcw (brand account, @AktiveUkraineredk),
LinkedIn page urn:li:organization:93636544 («Aktive Ukrainere»). Before the first write of every post the uploader
asks YouTube (channels.list mine=true) / JaDel (GET /channels) who it would post as and refuses anything else — a personal
profile, another page, another channel.
  ledger.jsonl              append-only: every step with its ids, so a stop/crash resumes and nothing is posted twice
  STOP                      if this file exists, nothing starts and a running job stops before its next step

YouTube: resumable upload (session URL logged BEFORE bytes move; on restart the session is asked for its offset), then
thumbnail (cover → JPEG ≤ 2 MB), captions (our SRT, language uk; needs the youtube.force-ssl scope, else skipped and
logged), read-back of status/title. Not made for kids, language uk, category 22, public. Quota: upload ~100 units
(own bucket), thumbnail 50, captions 400 of 10 000/day.
LinkedIn: JaDel public API (Bearer jd_sk_…, Idempotency-Key on every write): asset upload → idea → variant on the
LinkedIn channel → attach video → schedule now → poll the variant until published/failed, read back external_url.
"""
import datetime as dt, hashlib, html, http.server, io, json, os, pathlib, secrets, sys, time, urllib.parse
import base64

import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
PLAN = ROOT / "docs" / "au-promo-video" / "xpost.json"
HOME = pathlib.Path(os.environ.get("XPOST_HOME", pathlib.Path.home() / ".au-xpost"))
ENV, TOKEN, LEDGER, STOP = HOME / ".env", HOME / "youtube-token.json", HOME / "ledger.jsonl", HOME / "STOP"
CLIENT = HOME / "youtube-client.json"
YT_CHANNEL = "UCpTQzrZ-rUooAcwAAGy4bcw"           # «Aktive Ukrainere dk», @AktiveUkraineredk (brand account)
LI_AUTHOR = "urn:li:organization:93636544"        # LinkedIn page «Aktive Ukrainere» — never a personal profile
TZ = dt.timezone(dt.timedelta(hours=1))   # Copenhagen winter time; the day boundary only gates "one per day"
YT_API, YT_UP = "https://www.googleapis.com/youtube/v3", "https://www.googleapis.com/upload/youtube/v3"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.force-ssl"]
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


def posted_today(platform):
    today = dt.datetime.now(TZ).date().isoformat()
    return [r for r in ledger() if r.get("platform") == platform and r["step"] in ("uploaded", "scheduled")
            and r["ts"][:10] == today]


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


def problems(e, platform):
    """Why this entry may not go out on this platform now ([] = it may)."""
    out = []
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


def next_entry(platform):
    for e in plan():
        s = steps(platform, e["reel"])
        if "done" in s:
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
        raise SystemExit(f"{TOKEN} missing or not 0600: run auth-youtube first")
    t = json.loads(TOKEN.read_text()); cid, csec = yt_client(cfg)
    r = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
        "client_id": cid, "client_secret": csec,
        "refresh_token": t["refresh_token"], "grant_type": "refresh_token"})
    if r.status_code != 200:
        raise SystemExit(f"YouTube token refresh failed {r.status_code}: {r.text[:300]} — run auth-youtube again")
    j = r.json()
    return j["access_token"], t.get("scope", j.get("scope", ""))


def yt_channel(tok):
    """The channel this token uploads to (the one picked at sign-in). Refuses anything but YT_CHANNEL."""
    r = requests.get(f"{YT_API}/channels", params={"part": "id,snippet", "mine": "true"},
                     headers={"Authorization": f"Bearer {tok}"}, timeout=30)
    items = r.json().get("items", []) if r.status_code == 200 else []
    got = [(i["id"], i.get("snippet", {}).get("title", "")) for i in items]
    if [g[0] for g in got] != [YT_CHANNEL]:
        raise SystemExit(f"YouTube token is for {got or r.status_code}, not {YT_CHANNEL} — run auth-youtube and pick "
                         f"«Aktive Ukrainere dk» at sign-in; nothing sent")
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
            log(platform="youtube", reel=e["reel"], step="captions", ok=False, note="token has no youtube.force-ssl scope")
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


def auth_youtube(port):
    cfg = env(); client = yt_client(cfg)
    if not client:
        raise SystemExit(f"put the Google Desktop-app client JSON at {CLIENT} (chmod 600) first")
    cid, csec = client
    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    state, redirect = secrets.token_urlsafe(16), f"http://127.0.0.1:{port}"
    url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
        "client_id": cid, "redirect_uri": redirect, "response_type": "code", "scope": " ".join(SCOPES),
        "access_type": "offline", "prompt": "consent", "state": state, "code_challenge": challenge,
        "code_challenge_method": "S256"})
    print("Open this in the browser of the Google account that owns the channel:\n\n" + url + "\n")
    got = {}

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            got.update({k: v[0] for k, v in q.items()})
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
            self.wfile.write("<p>Готово, це вікно можна закрити.</p>".encode())

        def log_message(self, *a):
            pass
    srv = http.server.HTTPServer(("127.0.0.1", port), H)
    while "code" not in got and "error" not in got:
        srv.handle_request()
    if got.get("state") != state or "code" not in got:
        raise SystemExit(f"sign-in failed: {html.escape(str(got.get('error', 'state mismatch')))}")
    r = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
        "client_id": cid, "client_secret": csec, "code": got["code"],
        "code_verifier": verifier, "redirect_uri": redirect, "grant_type": "authorization_code"})
    j = r.json()
    if "refresh_token" not in j:
        raise SystemExit(f"no refresh token: {r.status_code} {str(j)[:300]}")
    HOME.mkdir(mode=0o700, exist_ok=True)
    fd = os.open(TOKEN, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump({"refresh_token": j["refresh_token"], "scope": j.get("scope", ""),
                   "created": dt.datetime.now(TZ).isoformat()}, f)
    print(f"saved {TOKEN} (0600), scopes: {j.get('scope')}")
    try:
        print("channel: %s «%s» — OK, the uploader will post here" % yt_channel(j["access_token"]))
    except SystemExit as err:
        TOKEN.unlink()
        raise SystemExit(f"{err}\n(token removed; sign in again and choose the brand channel)")


# ---------- LinkedIn via JaDel ----------

def jd(cfg):
    base = cfg.get("JADEL_BASE", "https://jadel.dk/api/v1").rstrip("/")

    def call(method, path, reel, step, **kw):
        h = {"Authorization": f"Bearer {cfg['JADEL_API_KEY']}"}
        if method != "GET":
            h["Idempotency-Key"] = hashlib.sha256(f"au-xpost:{reel}:{step}".encode()).hexdigest()[:40]
        r = requests.request(method, base + path, headers=h, timeout=300, **kw)
        if r.status_code >= 300:
            raise SystemExit(f"JaDel {method} {path} → {r.status_code}: {r.text[:400]}")
        return r.json() if r.content else {}
    return call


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


def li_post(e, cfg):
    call, reel, s = jd(cfg), e["reel"], steps("linkedin", e["reel"])
    ch, text = li_channel(cfg), e["linkedin"]["text"]
    if "asset" not in s:
        check_stop()
        with open(ROOT / e["video"], "rb") as f:
            a = call("POST", "/assets", reel, "asset", files={"file": (pathlib.Path(e["video"]).name, f, "video/mp4")},
                     data={"folder": "au-reels"})
        s["asset"] = log(platform="linkedin", reel=reel, step="asset", asset_id=a["id"])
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
        call("POST", f"/ideas/{idea}/schedule", reel, "schedule", json={"run_at": None})
        s["scheduled"] = log(platform="linkedin", reel=reel, step="scheduled", idea_id=idea, variant_id=var)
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

def dry(e, platform, resume):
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
              f"captions.insert ← {e['srt'] or 'none (no voice)'} · videos.list read-back"
              + (" · LONG-FORM (16:9): the Shorts link to it as «related video» (set in YouTube Studio)" if e.get("longform") else ""))
    else:
        print("  JaDel: POST /assets (video) → POST /ideas → POST /ideas/{id}/variants {channel_id} → "
              "POST /assets/attach → POST /ideas/{id}/schedule {run_at:null} → GET /ideas/{id} until published")
        print("  text:", e["linkedin"]["text"][:160].replace("\n", " ") + "…")
    return not bad


def cmd_run(live, only):
    check_stop()
    cfg = env()
    for platform in ([only] if only else PLATFORMS):
        today = posted_today(platform)
        if today:
            print(f"\n[{platform}] already posted today: {today[-1]['reel']} — one per day, skipping"); continue
        e, resume = next_entry(platform)
        if not e:
            print(f"\n[{platform}] nothing eligible (all posted, or waiting on ready/recheck)"); continue
        ok = dry(e, platform, resume)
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
                li_post(e, cfg)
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
    only = a[a.index("--only") + 1] if "--only" in a else None
    if cmd == "run":
        cmd_run("--live" in a, only)
    elif cmd == "status":
        cmd_status()
    elif cmd == "verify":
        cmd_verify()
    elif cmd == "auth-youtube":
        auth_youtube(int(a[a.index("--port") + 1]) if "--port" in a else 8765)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
