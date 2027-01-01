"""Offline tests for xpost.py: fake YouTube + JaDel, no network.  promo/.venv/bin/python -m pytest -q promo/publish/test_xpost.py"""
import importlib, json, os, pathlib, sys, types

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).parent))


class Resp:
    def __init__(self, code=200, js=None, headers=None):
        self.status_code, self._js, self.headers = code, js or {}, headers or {}
        self.ok, self.text, self.content = code < 300, json.dumps(js or {}), b"x"

    def json(self):
        return self._js

    def raise_for_status(self):
        assert self.ok


class FakeYT:
    """Resumable session that can 'die' after the first chunk, like a network drop."""
    def __init__(self, size, die_after_first=False):
        self.size, self.got, self.die, self.calls, self.sessions = size, 0, die_after_first, [], 0
        self.channel = "UCpTQzrZ-rUooAcwAAGy4bcw"

    def __call__(self, method, url, **kw):
        self.calls.append((method, url.split("?")[0]))
        h = kw.get("headers", {})
        if "oauth2" in url:
            return Resp(200, {"access_token": "AT", "scope": "youtube.upload youtube.readonly"})
        if method == "POST" and url.endswith("uploadType=resumable&part=snippet,status"):
            self.sessions += 1
            return Resp(200, headers={"Location": "https://up/session1"})
        if method == "PUT" and url == "https://up/session1":
            cr = h["Content-Range"]
            if cr.startswith("bytes */"):
                return Resp(308, headers={"Range": f"bytes=0-{self.got - 1}"} if self.got else {})
            a, b = map(int, cr.split()[1].split("/")[0].split("-"))
            assert a == self.got, f"chunk starts at {a}, server has {self.got}"
            self.got = b + 1
            if self.die:
                self.die = False
                raise ConnectionError("network drop")
            return Resp(200, {"id": "VID1"}) if self.got >= self.size else Resp(308, headers={"Range": f"bytes=0-{b}"})
        if method == "GET" and url.endswith("/channels"):
            return Resp(200, {"items": [{"id": self.channel, "snippet": {"title": "Aktive Ukrainere dk"}}]})
        assert "/captions" not in url, "captions must not be sent without force-ssl"
        if "thumbnails/set" in url:
            return Resp(200, {})
        if method == "GET" and url.endswith("/videos"):
            return Resp(200, {"items": [{"status": {"privacyStatus": "public", "uploadStatus": "processed",
                                                    "selfDeclaredMadeForKids": False},
                                         "snippet": {"title": self.title},
                                         "processingDetails": {"processingStatus": "succeeded"}}]})
        raise AssertionError(f"unexpected {method} {url}")


@pytest.fixture
def x(tmp_path, monkeypatch):
    monkeypatch.setenv("XPOST_HOME", str(tmp_path / "home"))
    monkeypatch.setenv("AU_YOUTUBE_HOME", str(tmp_path / "yt"))
    import xpost
    xp = importlib.reload(xpost)
    root = tmp_path / "repo"; (root / "docs/au-promo-video").mkdir(parents=True); (root / "v").mkdir()
    video = root / "v/a.mp4"; video.write_bytes(os.urandom(xp.CHUNK + 1000))   # 2 chunks
    (root / "v/a-cover.png").write_bytes(b"png"); (root / "v/a.srt").write_text("1\n00:00:00,000 --> 00:00:01,000\nхай\n")
    e = {"order": 1, "reel": "99-test", "ready": True, "recheck": "", "video": "v/a.mp4", "sha256": xp.sha256(video),
         "duration_s": 20, "size": [1080, 1920], "cover": "v/a-cover.png", "srt": "v/a.srt",
         "youtube": {"title": "T", "description": "D", "tags": ["a"], "link": "L", "category_id": "22", "language": "uk",
                     "made_for_kids": False, "privacy": "public"},
         "linkedin": {"text": "LI text https://t.me/x", "link": "https://t.me/x"}}
    (root / "docs/au-promo-video/xpost.json").write_text(json.dumps({"reels": [e]}))
    monkeypatch.setattr(xp, "ROOT", root); monkeypatch.setattr(xp, "PLAN", root / "docs/au-promo-video/xpost.json")
    monkeypatch.setattr(xp, "cover_jpeg", lambda p: b"jpg"); monkeypatch.setattr(xp.time, "sleep", lambda s: None)
    xp.HOME.mkdir(mode=0o700); xp.YTDIR.mkdir(mode=0o700)
    xp.ENV.write_text("JADEL_API_KEY=jd_sk_t\nJADEL_LINKEDIN_CHANNEL_ID=CH\n"); xp.ENV.chmod(0o600)
    xp.CLIENT.write_text(json.dumps({"installed": {"client_id": "c", "client_secret": "s"}})); xp.CLIENT.chmod(0o600)
    xp.TOKEN.write_text(json.dumps({"refresh_token": "R", "scope": "youtube.upload youtube.readonly"})); xp.TOKEN.chmod(0o600)
    return xp, e, video


def use(monkeypatch, xp, fake):
    monkeypatch.setattr(xp.requests, "request", fake)
    for m in ("get", "post", "put"):
        monkeypatch.setattr(xp.requests, m, (lambda mm: lambda url, **kw: fake(mm.upper(), url, **kw))(m))


def test_dry_run_sends_nothing(x, monkeypatch, capsys):
    xp, e, _ = x
    use(monkeypatch, xp, lambda *a, **k: (_ for _ in ()).throw(AssertionError("network in dry run")))
    xp.cmd_run(False, None)
    assert "DRY RUN" in capsys.readouterr().out and xp.ledger() == []


def test_youtube_resume_after_drop_and_no_second_post(x, monkeypatch):
    xp, e, video = x
    fake = FakeYT(video.stat().st_size, die_after_first=True); fake.title = "T"; use(monkeypatch, xp, fake)
    with pytest.raises(ConnectionError):
        xp.cmd_run(True, "youtube")
    assert [r["step"] for r in xp.ledger()] == ["session"]          # session logged before bytes
    xp.cmd_run(True, "youtube")                                     # resumes at byte CHUNK, same session
    steps = [r["step"] for r in xp.ledger()]
    assert fake.sessions == 1 and steps[-1] == "done" and "thumbnail" in steps and "captions" in steps
    n = len(fake.calls)
    xp.cmd_run(True, "youtube")                                     # same day: one per day
    assert len(fake.calls) == n
    monkeypatch.setattr(xp, "posted_today", lambda p: [])           # next day: already done, nothing left
    xp.cmd_run(True, "youtube")
    assert len(fake.calls) == n


def test_changed_file_is_refused(x, monkeypatch):
    xp, e, video = x
    video.write_bytes(b"other")
    use(monkeypatch, xp, lambda *a, **k: (_ for _ in ()).throw(AssertionError("must not send")))
    xp.cmd_run(True, "youtube")
    assert xp.ledger() == []


def test_stop_file(x, monkeypatch):
    xp, e, _ = x
    xp.STOP.write_text("")
    with pytest.raises(xp.Stop):
        xp.cmd_run(True, None)


CHANNELS = [{"id": "PERSON", "provider": "linkedin", "external_id": "urn:li:person:abc", "status": "active"},
            {"id": "CH", "provider": "linkedin", "external_id": "urn:li:organization:93636544", "status": "active"}]


def test_linkedin_resume_uses_same_ids(x, monkeypatch):
    xp, e, _ = x
    seen, state = [], {"fail_attach": True}

    def fake(method, url, **kw):
        path = url.split("/api/v1")[1]; seen.append((method, path, kw.get("headers", {}).get("Idempotency-Key")))
        if path == "/channels":
            return Resp(200, {"channels": state.get("channels", CHANNELS)})
        if path == "/assets":
            return Resp(200, {"id": "A1"})
        if path == "/ideas":
            return Resp(200, {"id": "I1", "variants": []})
        if path == "/ideas/I1" and method == "GET":
            st = "published" if ("POST", "/ideas/I1/schedule") in [(m, p) for m, p, _ in seen] else "draft"
            return Resp(200, {"variants": [{"id": "V1", "channel_id": "CH", "status": st,
                                            "external_url": "https://linkedin.com/feed/update/1" if st == "published" else None}]})
        if path.startswith("/assets/attach"):
            if state.pop("fail_attach", False):
                return Resp(500, {"error": "boom"})
            return Resp(200, {})
        if path == "/ideas/I1/schedule":
            return Resp(200, {})
        raise AssertionError(path)
    use(monkeypatch, xp, fake)
    with pytest.raises(SystemExit):
        xp.cmd_run(True, "linkedin")
    xp.cmd_run(True, "linkedin")
    assert [m + p for m, p, _ in seen].count("POST/assets") == 1 and [m + p for m, p, _ in seen].count("POST/ideas") == 1
    assert xp.ledger()[-1]["step"] == "done" and xp.ledger()[-1]["url"].startswith("https://linkedin.com")
    assert all(k for m, p, k in seen if m == "POST")                # every write carries an Idempotency-Key


def test_youtube_refuses_another_channel(x, monkeypatch):
    xp, e, video = x
    fake = FakeYT(video.stat().st_size); fake.title = "T"; fake.channel = "UCpersonal"; use(monkeypatch, xp, fake)
    with pytest.raises(SystemExit, match="not UCpTQzrZ"):
        xp.cmd_run(True, "youtube")
    assert xp.ledger() == [] and fake.sessions == 0


def test_client_json_must_be_private(x, monkeypatch):
    xp, e, _ = x
    xp.CLIENT.chmod(0o644)
    with pytest.raises(SystemExit, match="0600"):
        xp.yt_client(xp.env())


@pytest.mark.parametrize("rows", [
    [CHANNELS[0]],                                                             # only the personal profile
    [dict(CHANNELS[1], id="OTHER")],                                           # the page, but not the configured id
    [dict(CHANNELS[1], status="needs_reconnect")],                             # the page, unhealthy
])
def test_linkedin_refuses_anything_but_the_page(x, monkeypatch, rows):
    xp, e, _ = x
    writes = []

    def fake(method, url, **kw):
        if url.endswith("/channels"):
            return Resp(200, {"channels": rows})
        writes.append(url); return Resp(200, {"id": "X"})
    use(monkeypatch, xp, fake)
    with pytest.raises(SystemExit):
        xp.cmd_run(True, "linkedin")
    assert writes == [] and xp.ledger() == []


class FakeJaDel:
    """JaDel as it really answers: POST /assets → {"deduplicated", "asset": {"id"}}; a key reused with another body → 422."""
    def __init__(self, reuse_first_asset_key=False):
        self.seen, self.keys, self.reuse, self.status = [], {}, reuse_first_asset_key, "scheduled"

    def __call__(self, method, url, **kw):
        path = url.split("/api/v1")[1]; h = kw.get("headers", {}); key = h.get("Idempotency-Key")
        self.seen.append((method, path, key, kw.get("json"), kw.get("data")))
        if path == "/channels":
            return Resp(200, {"channels": CHANNELS})
        if path == "/assets":
            if self.reuse:                              # first key was used before by an older, different body
                self.reuse = False; self.keys[key] = b"older body"
            if key in self.keys and self.keys[key] != kw["data"]:
                return Resp(422, {"error": "idempotency_key_reused"})
            self.keys[key] = kw["data"]
            assert h["Content-Type"].startswith("multipart/form-data; boundary=au-xpost-")
            return Resp(200, {"deduplicated": False, "asset": {"id": "A1", "kind": "video"}})
        if path == "/ideas":
            return Resp(200, {"id": "I1", "variants": []})
        if path == "/ideas/I1" and method == "GET":
            return Resp(200, {"variants": [{"id": "V1", "channel_id": "CH", "status": self.status,
                                            "external_url": "https://linkedin.com/feed/update/9" if self.status == "published" else None}]})
        if path == "/ideas/I1/variants":
            return Resp(200, {"id": "V1"})
        if path.startswith("/assets/attach") or path == "/ideas/I1/schedule":
            return Resp(200, {})
        raise AssertionError(path)

    def posts(self, path):
        return [s for s in self.seen if s[0] == "POST" and s[1] == path]


def test_linkedin_nested_asset_answer_and_reused_key(x, monkeypatch):
    xp, e, _ = x
    fake = FakeJaDel(reuse_first_asset_key=True); fake.status = "published"; use(monkeypatch, xp, fake)
    xp.cmd_run(True, "linkedin")
    a = fake.posts("/assets")
    assert len(a) == 2 and a[0][2] != a[1][2] and a[0][4] == a[1][4]     # 422 → one retry, fresh key, same bytes
    assert xp.steps("linkedin", "99-test")["asset"]["asset_id"] == "A1"   # read from {"asset": {"id"}}
    att = [s for s in fake.seen if s[1].startswith("/assets/attach")][0]
    assert att[3] == {"asset_ids": ["A1"]} and xp.ledger()[-1]["step"] == "done"


def test_linkedin_asset_body_is_byte_identical(x):
    xp, e, video = x
    assert xp.li_asset_body(video, e["sha256"]) == xp.li_asset_body(video, e["sha256"])


def test_linkedin_run_at_schedules_then_reads_back(x, monkeypatch):
    xp, e, _ = x
    fake = FakeJaDel(); use(monkeypatch, xp, fake)
    t0 = xp.dt.datetime(2027, 1, 1, 22, 0, tzinfo=xp.TZ)
    monkeypatch.setattr(xp, "now", lambda: t0)
    with pytest.raises(SystemExit, match="LinkedIn only"):
        xp.cmd_run(True, None, run_at="2027-01-02T08:00Z")
    with pytest.raises(SystemExit, match="not in the future"):
        xp.cmd_run(True, "linkedin", run_at="2027-01-01T08:00Z")
    xp.cmd_run(True, "linkedin", run_at="2027-01-02T08:00Z")
    sch = fake.posts("/ideas/I1/schedule")
    assert [s[3] for s in sch] == [{"run_at": "2027-01-02T08:00Z"}]
    assert not [s for s in fake.seen if s[:2] == ("GET", "/ideas/I1") and fake.seen.index(s) > fake.seen.index(sch[0])]
    assert xp.ledger()[-1]["step"] == "scheduled" and xp.waiting_for_run_at("linkedin") == {"99-test"}
    assert xp.posted_today("linkedin") == []                  # counts for 2.01, the day it goes out
    n = len(fake.seen)
    xp.cmd_run(True, "linkedin")                              # before 09:00: not due, nothing sent
    assert len(fake.seen) == n
    monkeypatch.setattr(xp, "now", lambda: t0 + xp.dt.timedelta(hours=11, minutes=10))
    fake.status = "published"
    xp.cmd_run(True, "linkedin")                              # 2.01 09:10: reads back, no new writes
    assert len(fake.posts("/ideas/I1/schedule")) == 1 and xp.ledger()[-1]["step"] == "done"
    assert xp.waiting_for_run_at("linkedin") == set()


def test_reel_option_picks_that_reel(x, monkeypatch):
    xp, e, _ = x
    plan = json.loads(xp.PLAN.read_text()); e2 = dict(e, order=2, reel="98-other"); plan["reels"].append(e2)
    xp.PLAN.write_text(json.dumps(plan))
    fake = FakeJaDel(); fake.status = "published"; use(monkeypatch, xp, fake)
    with pytest.raises(SystemExit, match="not in"):
        xp.cmd_run(True, "linkedin", reel="00-missing")
    xp.cmd_run(True, "linkedin", reel="98-other")
    assert {r["reel"] for r in xp.ledger()} == {"98-other"}


def test_related_version_done_is_refused(x, monkeypatch, capsys):
    """Owner 01.01.2027: no repeats per platform — a replaced or replacing version (video_families) counts as done."""
    xp, e, _ = x
    plan = json.loads(xp.PLAN.read_text())
    plan["reels"] = [dict(e, reel="53-ad-ukrbiz"), dict(e, order=2, reel="43-ad-jobs")]
    xp.PLAN.write_text(json.dumps(plan))
    xp.log(platform="youtube", reel="34-ukrbiz", step="done", url="u")          # old version already on YouTube
    xp.log(platform="linkedin", reel="54-ad-work-home", step="done", url="u")   # the combo that reuses 43
    e53, _ = xp.next_entry("youtube")
    assert e53["reel"] == "43-ad-jobs"                                        # 53 skipped: YouTube has 34
    assert "already has 34-ukrbiz" in xp.problems(plan["reels"][0], "youtube")[0]
    e_li, _ = xp.next_entry("linkedin")
    assert e_li["reel"] == "53-ad-ukrbiz"                                     # LinkedIn has neither 34 nor 53; 43 blocked by 54
    assert xp.next_entry("linkedin", reel="43-ad-jobs") == (None, False)
    fake = FakeJaDel(); fake.status = "published"; use(monkeypatch, xp, fake)
    xp.cmd_run(True, "youtube", reel="53-ad-ukrbiz")
    assert not any(r["reel"] == "53-ad-ukrbiz" for r in xp.ledger())
    import video_families as vf
    assert vf.related("34-ukrbiz") == ["53-ad-ukrbiz"] and "43-ad-jobs" in vf.related("54-ad-work-home")


def test_linkedin_keeps_its_own_order(x, monkeypatch):
    xp, e, _ = x
    plan = json.loads(xp.PLAN.read_text())
    a = dict(e, order=1, reel="22-lapse", linkedin=dict(e["linkedin"], order=8))
    b = dict(e, order=2, reel="11-igu", linkedin=dict(e["linkedin"], order=0))
    plan["reels"] = [a, b]; xp.PLAN.write_text(json.dumps(plan))
    assert xp.next_entry("youtube")[0]["reel"] == "22-lapse"
    assert xp.next_entry("linkedin")[0]["reel"] == "11-igu"
