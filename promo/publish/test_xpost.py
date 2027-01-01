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
