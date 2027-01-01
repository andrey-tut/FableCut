"""One-time YouTube sign-in for the AU uploader. Runs on air (where the owner's browser is); stdlib only.

  python3 promo/publish/yt_signin.py                 # sign in → check channel → copy token to hub → delete it on air
  python3 promo/publish/yt_signin.py --no-push       # keep the token on air only (~/.config/au-youtube/token.json)

What it does, in order:
 1. Reads the Google «Desktop app» OAuth client (the Cloud Console JSON download) from ~/.config/au-youtube/client.json
    on air if it is there, else from the same path on hub over ssh (into memory; nothing written on air). Either copy
    must be 0600. Its contents are never printed.
 2. Prints ONE sign-in URL: loopback redirect on 127.0.0.1 (free port), PKCE S256, random state, access_type=offline,
    prompt=consent, scopes exactly youtube.upload + youtube.readonly (owner's choice, 1.01.2027: no force-ssl, so no
    captions or comments through the API).
 3. On the callback: checks state, swaps the code for tokens, requires both scopes.
 4. Reads channels?mine=true with the new access token. Anything but UCpTQzrZ-rUooAcwAAGy4bcw («Aktive Ukrainere dk»)
    → the token is revoked at Google and never written.
 5. Writes ~/.config/au-youtube/token.json (0600, folder 0700), copies it to the same path on hub (0600), checks the
    copy (mode + sha256), deletes the air copy, and asks hub's uploader to refresh it and name its channel.
"""
import base64, hashlib, http.server, json, os, pathlib, secrets, subprocess, sys, threading, urllib.error
import urllib.parse, urllib.request

CHANNEL = "UCpTQzrZ-rUooAcwAAGy4bcw"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly"]
DIR = pathlib.Path.home() / ".config" / "au-youtube"
REMOTE_DIR = "~/.config/au-youtube"
HUB = ["ssh", "-4", "-o", "BatchMode=yes", "hub"]
TIMEOUT_S = 900


def die(msg):
    print("STOP: " + msg, file=sys.stderr)
    sys.exit(1)


def private(p):
    return p.exists() and (p.stat().st_mode & 0o077) == 0


def hub(cmd, data=None):
    r = subprocess.run(HUB + [cmd], input=data, capture_output=True, timeout=60)
    if r.returncode:
        die(f"hub command failed ({r.returncode}): {r.stderr.decode(errors='replace').strip()[:300]}")
    return r.stdout


def client():
    local = DIR / "client.json"
    if local.exists():
        if not private(local):
            die(f"{local} must be 0600 (chmod 600 {local})")
        raw, where = local.read_bytes(), f"air:{local}"
    else:
        mode = hub(f"stat -f %Lp {REMOTE_DIR}/client.json 2>/dev/null || echo none").decode().strip()
        if mode == "none":
            die(f"no client JSON at air:{local} or hub:{REMOTE_DIR}/client.json")
        if mode != "600":
            die(f"hub:{REMOTE_DIR}/client.json is mode {mode}, must be 600")
        raw, where = hub(f"cat {REMOTE_DIR}/client.json"), f"hub:{REMOTE_DIR}/client.json"
    j = json.loads(raw)
    if "installed" not in j:
        die(f"{where} is not a «Desktop app» client (no 'installed' key)")
    j = j["installed"]
    return j["client_id"], j["client_secret"], where


def post(url, fields):
    req = urllib.request.Request(url, data=urllib.parse.urlencode(fields).encode(), method="POST",
                                 headers={"Content-Type": "application/x-www-form-urlencoded"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        body = e.read()
        try:
            return e.code, json.loads(body)
        except ValueError:
            return e.code, {"error": body[:200].decode(errors="replace")}


def channels(access):
    req = urllib.request.Request("https://www.googleapis.com/youtube/v3/channels?part=id,snippet&mine=true",
                                 headers={"Authorization": f"Bearer {access}"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return [(i["id"], i.get("snippet", {}).get("title", "")) for i in json.loads(r.read()).get("items", [])]
    except urllib.error.HTTPError as e:
        return [("HTTP %s" % e.code, "")]


def sign_in(cid, csec):
    got, done = {}, threading.Event()

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            if "code" not in q and "error" not in q:        # favicon etc.
                self.send_response(404); self.end_headers(); return
            got.update({k: v[0] for k, v in q.items()})
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
            self.wfile.write("<p>Готово. Вікно можна закрити й повернутися в Claude.</p>".encode())
            done.set()

        def log_message(self, *a):
            pass

    srv = http.server.HTTPServer(("127.0.0.1", 0), H)
    redirect = f"http://127.0.0.1:{srv.server_port}"
    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    state = secrets.token_urlsafe(24)
    url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({
        "client_id": cid, "redirect_uri": redirect, "response_type": "code", "scope": " ".join(SCOPES),
        "access_type": "offline", "prompt": "consent", "include_granted_scopes": "false", "state": state,
        "code_challenge": challenge, "code_challenge_method": "S256"})
    print(url, flush=True)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    if not done.wait(TIMEOUT_S):
        srv.shutdown(); die(f"no answer from Google within {TIMEOUT_S // 60} min")
    srv.shutdown()
    if got.get("state") != state:
        die("state mismatch — ignored this answer")
    if "error" in got:
        die(f"Google said: {got['error']}")
    code, j = post("https://oauth2.googleapis.com/token", {
        "client_id": cid, "client_secret": csec, "code": got["code"], "code_verifier": verifier,
        "redirect_uri": redirect, "grant_type": "authorization_code"})
    if code != 200 or "refresh_token" not in j:
        die(f"token exchange failed: HTTP {code} {j.get('error')} {j.get('error_description', '')}")
    return j


def main():
    push = "--no-push" not in sys.argv
    cid, csec, where = client()
    print(f"client: {where} · scopes: youtube.upload youtube.readonly · open this URL in the owner's browser:",
          file=sys.stderr)
    j = sign_in(cid, csec)
    granted = set(j.get("scope", "").split())
    if not set(SCOPES) <= granted:
        post("https://oauth2.googleapis.com/revoke", {"token": j["refresh_token"]})
        die(f"both permissions are needed; granted only {sorted(granted)} — revoked, sign in again and tick both")
    got = channels(j["access_token"])
    if [g[0] for g in got] != [CHANNEL]:
        post("https://oauth2.googleapis.com/revoke", {"token": j["refresh_token"]})
        die(f"signed in to {got or 'no channel'}, not {CHANNEL} «Aktive Ukrainere dk» — token revoked and not saved. "
            f"Sign in again and choose the brand account «Aktive Ukrainere dk».")
    data = json.dumps({"refresh_token": j["refresh_token"], "scope": j.get("scope", ""), "channel_id": CHANNEL,
                       "channel_title": got[0][1], "client_id": cid,
                       "created": __import__("datetime").datetime.now().astimezone().isoformat()}).encode()
    DIR.mkdir(mode=0o700, parents=True, exist_ok=True); os.chmod(DIR, 0o700)
    tok = DIR / "token.json"; tmp = DIR / "token.json.tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(data)
    os.replace(tmp, tok)
    print(f"channel OK: {CHANNEL} «{got[0][1]}» · token saved air:{tok} (0600)")
    if not push:
        return
    out = hub(f"umask 077 && mkdir -p {REMOTE_DIR} && chmod 700 {REMOTE_DIR} && cat > {REMOTE_DIR}/token.json.tmp && "
              f"mv {REMOTE_DIR}/token.json.tmp {REMOTE_DIR}/token.json && stat -f %Lp {REMOTE_DIR}/token.json && "
              f"shasum -a 256 {REMOTE_DIR}/token.json | cut -d' ' -f1", data=data).decode().split()
    if out != ["600", hashlib.sha256(data).hexdigest()]:
        die(f"hub copy check failed (mode/sha256: {out}) — air copy kept at {tok}")
    tok.unlink()
    print(f"token copied to hub:{REMOTE_DIR}/token.json (0600, sha256 matches) · air copy deleted")
    r = subprocess.run(HUB + ["cd ~/Developer/FableCut && promo/.venv/bin/python promo/publish/xpost.py check-youtube"],
                       capture_output=True, timeout=90, text=True)
    print("hub check:", (r.stdout or r.stderr).strip()[-300:])


if __name__ == "__main__":
    main()
