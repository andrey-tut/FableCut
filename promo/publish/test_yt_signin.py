"""Offline tests for yt_signin.py: fake Google, real loopback server.  promo/.venv/bin/python -m pytest -q promo/publish/test_yt_signin.py"""
import importlib, json, pathlib, sys, threading, urllib.parse, urllib.request

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).parent))
GOOD = "UCpTQzrZ-rUooAcwAAGy4bcw"
BOTH = "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.readonly"


@pytest.fixture
def s(tmp_path, monkeypatch, capsys):
    import yt_signin
    ys = importlib.reload(yt_signin)
    monkeypatch.setattr(ys, "DIR", tmp_path / "au-youtube"); ys.DIR.mkdir(mode=0o700)
    c = ys.DIR / "client.json"; c.write_text(json.dumps({"installed": {"client_id": "cid", "client_secret": "SECRET"}}))
    c.chmod(0o600)
    state = {"channel": GOOD, "scope": BOTH, "revoked": [], "hub": []}

    def post(url, fields):
        if url.endswith("/revoke"):
            state["revoked"].append(fields["token"]); return 200, {}
        assert fields["code_verifier"] and fields["code"] == "CODE"
        return 200, {"access_token": "AT", "refresh_token": "RT", "scope": state["scope"]}
    monkeypatch.setattr(ys, "post", post)
    monkeypatch.setattr(ys, "channels", lambda at: [(state["channel"], "Aktive Ukrainere dk")])
    monkeypatch.setattr(ys, "hub", lambda cmd, data=None: state["hub"].append(cmd) or b"")

    def run(args, answer=None):
        monkeypatch.setattr(sys, "argv", ["yt_signin.py"] + args)
        import builtins
        real = builtins.print

        def spy(*a, **k):          # the one stdout line is the URL: answer it like the browser would
            real(*a, **k)
            if a and str(a[0]).startswith("https://accounts.google.com/") and k.get("file") is None:
                q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(a[0]).query))
                state["url"] = q
                cb = q["redirect_uri"] + "?" + urllib.parse.urlencode(answer(q) if answer else {"code": "CODE", "state": q["state"]})
                threading.Timer(0.2, lambda: urllib.request.urlopen(cb, timeout=5).read()).start()
        monkeypatch.setattr(builtins, "print", spy)
        try:
            ys.main()
        finally:
            monkeypatch.setattr(builtins, "print", real)
    return ys, state, run


def test_good_channel_saves_token_0600_and_url_is_right(s, capsys):
    ys, st, run = s
    run(["--no-push"])
    tok = ys.DIR / "token.json"
    assert tok.exists() and (tok.stat().st_mode & 0o777) == 0o600
    j = json.loads(tok.read_text()); assert j["refresh_token"] == "RT" and j["channel_id"] == GOOD
    q = st["url"]
    assert q["scope"] == BOTH and q["access_type"] == "offline" and q["prompt"] == "consent"
    assert q["code_challenge_method"] == "S256" and q["redirect_uri"].startswith("http://127.0.0.1:")
    out = capsys.readouterr()
    assert "SECRET" not in out.out + out.err and "RT" not in out.out + out.err


def test_wrong_channel_revokes_and_saves_nothing(s):
    ys, st, run = s
    st["channel"] = "UCpersonal"
    with pytest.raises(SystemExit):
        run(["--no-push"])
    assert st["revoked"] == ["RT"] and not (ys.DIR / "token.json").exists()


def test_missing_scope_revokes(s):
    ys, st, run = s
    st["scope"] = "https://www.googleapis.com/auth/youtube.upload"
    with pytest.raises(SystemExit):
        run(["--no-push"])
    assert st["revoked"] == ["RT"] and not (ys.DIR / "token.json").exists()


def test_state_mismatch_is_refused(s):
    ys, st, run = s
    with pytest.raises(SystemExit):
        run(["--no-push"], answer=lambda q: {"code": "CODE", "state": "forged"})
    assert not (ys.DIR / "token.json").exists()


def test_open_client_file_is_refused(s):
    ys, st, run = s
    (ys.DIR / "client.json").chmod(0o644)
    with pytest.raises(SystemExit):
        run(["--no-push"])


def test_push_keeps_air_copy_when_hub_check_fails(s):
    ys, st, run = s
    with pytest.raises(SystemExit):            # fake hub answers nothing → mode/sha256 check fails
        run([])
    assert (ys.DIR / "token.json").exists()    # not deleted on air


def test_push_ok_deletes_air_copy(s, monkeypatch):
    ys, st, run = s
    import hashlib, types
    sent = {}

    def hub(cmd, data=None):
        sent["data"] = data
        return f"600\n{hashlib.sha256(data).hexdigest()}\n".encode()
    monkeypatch.setattr(ys, "hub", hub)
    monkeypatch.setattr(ys.subprocess, "run", lambda *a, **k: types.SimpleNamespace(stdout="OK: channel", stderr="", returncode=0))
    run([])
    assert json.loads(sent["data"])["channel_id"] == GOOD and not (ys.DIR / "token.json").exists()
