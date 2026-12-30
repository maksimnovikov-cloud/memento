"""Offline test against a fake archive: python tests/test_memento.py"""
import contextlib, http.server, io, json, os, sys, tempfile, threading, urllib.parse

tmp = tempfile.mkdtemp()
PAGE = "<table><tr><td>Annual fee</td><td>{}</td></tr></table><script>ignore()</script>"

class Fake(http.server.BaseHTTPRequestHandler):
    hits = []
    def log_message(self, *a): pass
    def reply(self, body, code=200):
        self.send_response(code); self.end_headers(); self.wfile.write(body.encode())
    def do_GET(self):
        Fake.hits.append(self.path)
        path = urllib.parse.urlsplit(self.path).path
        if path == "/cdx/search/cdx":
            return self.reply(json.dumps([["timestamp", "original"], ["20120601000000", "https://b.test/card"], ["20260601000000", "https://b.test/card"]]))
        if path.startswith("/web/"):
            return self.reply(PAGE.format("$1" if "/2012" in path else "$5"))
        self.reply("", 404)

server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Fake)
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{server.server_port}"
os.environ.update(WAYBACK=base, ARQUIVO=base, MEMENTO_CACHE=tmp + "/cache", DELAY="0", no_proxy="127.0.0.1", NO_PROXY="127.0.0.1")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "plugins/memento/skills/memento/scripts"))
import memento

def run(*argv):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        memento.main(list(argv))
    return out.getvalue()

args = ["timeline", "b.test/card", "--from", "2012", "--to", "2026", "--step", "14", "--grep", "annual fee"]
r = json.loads(run(*args))["results"]
assert [x["status"] for x in r] == ["ok", "ok"], r
assert "$1" in r[0]["text"] and "$5" in r[1]["text"] and "ignore" not in r[0]["text"], r
before = len(Fake.hits); run(*args)
assert len(Fake.hits) == before, "second run must be served from cache"

with open(tmp + "/t.csv", "w") as f:
    f.write("id,url\nbank1,b.test/card\n")
batch = ["batch", tmp + "/t.csv", "--out", tmp + "/r.jsonl", "--from", "2012", "--to", "2012"]
run(*batch); run(*batch)
assert len(open(tmp + "/r.jsonl").readlines()) == 1, "batch must resume"
d = run("compare", "b.test/card", "--from", "2012", "--to", "2026")
assert "-" in d and "$1" in d and "$5" in d, d
c = json.loads(run("changes", "b.test/card", "--sources", "wayback"))
assert c["versions"] >= 1, c
print("all tests passed")
