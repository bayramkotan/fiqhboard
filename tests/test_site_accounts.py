"""fiqhboard.com's accounts and paragraph translations (site/src/site.php, app/*.php, 0.0.19), run under PHP's own
server against a database in a temporary folder: sign up, translate a paragraph, approve it, read it back as the
reader and the apps do. Skipped where PHP (with SQLite) is not installed."""
import json
import os
import re
import shutil
import socket
import sqlite3
import subprocess
import time
import urllib.parse
import urllib.request
from http.cookiejar import CookieJar
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "site" / "src"
PHP = shutil.which("php")


def _php_ok() -> bool:
    if not PHP:
        return False
    mods = subprocess.run([PHP, "-m"], capture_output=True, text=True).stdout.lower()
    return "pdo_sqlite" in mods and "mbstring" in mods


pytestmark = pytest.mark.skipif(not _php_ok(), reason="PHP with pdo_sqlite and mbstring is not installed")


def test_php_files_parse():
    for f in [SRC / "site.php", *sorted((SRC / "app").glob("*.php"))]:
        r = subprocess.run([PHP, "-l", str(f)], capture_output=True, text=True)
        assert r.returncode == 0, r.stdout + r.stderr


@pytest.fixture()
def site(tmp_path):
    root = tmp_path / "site"
    shutil.copytree(SRC, root)
    (root / "data").mkdir()
    (root / "data" / "books.json").write_text(json.dumps({"schools": {}, "works": [
        {"id": "hidaya", "school": "hanafi", "latin": "al-Marghīnānī, al-Hidāya", "ar": "الهداية", "edition": ""}]}), encoding="utf-8")
    data = tmp_path / "db"
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    env = {**os.environ, "FQB_WEB_DATA": str(data)}
    proc = subprocess.Popen([PHP, "-S", f"127.0.0.1:{port}", "site.php"], cwd=root, env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{port}"
    for _ in range(50):
        try:
            urllib.request.urlopen(base + "/api/me", timeout=1)
            break
        except OSError:
            time.sleep(0.1)
    yield base, root, data, env
    proc.terminate()
    proc.wait(5)


class Browser:
    def __init__(self, base):
        self.base = base
        self.open = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()), _NoRedirect()).open

    def get(self, path):
        try:
            r = self.open(self.base + path, timeout=10)
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()
        return r.status, r.read().decode()

    def post(self, path, fields):
        try:
            r = self.open(self.base + path, urllib.parse.urlencode(fields).encode(), timeout=10)
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()
        return r.status, r.read().decode()


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def test_translate_review_and_export(site):
    base, root, data, env = site
    b = Browser(base)
    assert b.get("/app/config.php")[0] == 403
    code, page = b.get("/join")
    assert code == 200 and "fiqhboard" in page
    token = re.search(r'name="token" value="([0-9a-f]+)"', page).group(1)
    assert b.post("/join", {"token": token, "website_url": "", "username": "ali.k", "email": "ali@example.com"})[0] == 303
    me = json.loads(b.get("/api/me")[1])
    assert me["signed_in"] and me["username"] == "ali.k" and not me["verified"]

    place = {"work": "hidaya", "vol": 1, "page": 16, "para": 2, "hash": "0123456789abcdef", "src": "ومسح الأذنين",
             "lang": "tr", "text": "Kulakları meshetmek sünnettir.", "source": "own", "rights": "1"}
    code, body = b.post("/api/tr/submit", {"token": me["token"], "website_url": "", **place})
    assert code == 403                                          # the e-mail is not verified yet
    with sqlite3.connect(data / "accounts" / "users.db") as db:
        db.execute("UPDATE users SET verified_at = 1 WHERE username = 'ali.k'")
    assert b.post("/api/tr/submit", {"token": me["token"], "website_url": "", **place, "lang": "ar"})[0] == 400
    assert b.post("/api/tr/submit", {"token": "wrong", "website_url": "", **place})[0] == 400
    code, body = b.post("/api/tr/submit", {"token": me["token"], "website_url": "", **place})
    assert code == 200 and json.loads(body)["status"] == "pending"
    again = b.post("/api/tr/submit", {"token": me["token"], "website_url": "", **place, "text": "Kulakları başın suyuyla meshetmek sünnettir."})
    assert json.loads(again[1])["id"] == json.loads(body)["id"]           # one's own waiting one is replaced, not doubled

    stranger = Browser(base)
    assert json.loads(stranger.get("/api/tr/page?work=hidaya&vol=1&page=16")[1])["items"] == []   # unseen until approved
    mine = json.loads(b.get("/api/tr/page?work=hidaya&vol=1&page=16")[1])["items"]
    assert [(x["status"], x["mine"]) for x in mine] == [("pending", True)]

    # the first super admin, over the terminal as the deploy opens it, approves it
    accounts = str(root / "app" / "accounts.php")
    assert subprocess.run([PHP, accounts, "--has-super"], env=env).returncode == 1
    r = subprocess.run([PHP, accounts, "--admin", "bayram", "bayram@example.com", "--super"], input="supersecret123",
                       env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert subprocess.run([PHP, accounts, "--has-super"], env=env).returncode == 0
    approve = ("require 'app/config.php'; require 'app/layout.php'; require 'app/accounts.php'; require 'app/admin.php'; "
               "require 'app/paragraphs.php'; ax('UPDATE users SET totp_on = 1 WHERE username = ?', ['bayram']); "
               "$me = aq1('SELECT * FROM users WHERE username = ?', ['bayram']); $GLOBALS['me'] = $me; "
               "echo json_encode(tr_review($me, 1, 'approve', 'ok'));")
    r = subprocess.run([PHP, "-r", approve], cwd=root, env=env, capture_output=True, text=True)
    assert json.loads(r.stdout)[0] is True, r.stdout + r.stderr

    seen = json.loads(stranger.get("/api/tr/page?work=hidaya&vol=1&page=16")[1])["items"]
    assert [(x["status"], x["credit"], x["reviewer"]) for x in seen] == [("approved", "@ali.k", "@bayram")]
    out = json.loads(stranger.get("/api/tr/export?work=hidaya&lang=tr")[1])
    assert out["license"] == "CC BY-SA 4.0" and out["count"] == 1 and out["items"][0]["para"] == 2
    assert json.loads(stranger.get("/api/tr/langs?work=hidaya")[1])["langs"] == {"tr": 1}
    code, people = stranger.get("/contributors")
    assert code == 200 and "@ali.k" in people
