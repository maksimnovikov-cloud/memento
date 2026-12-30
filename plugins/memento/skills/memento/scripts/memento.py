#!/usr/bin/env python3
"""Memento: how did this page change over time?"""
import argparse, csv, datetime, difflib, gzip, hashlib, io, json, os, re, shutil, subprocess, sys, time, zlib
import urllib.error, urllib.parse, urllib.request
from html.parser import HTMLParser

WAYBACK = os.getenv("WAYBACK", "https://web.archive.org")
ARQUIVO = os.getenv("ARQUIVO", "https://arquivo.pt")
CC_INDEX = os.getenv("CC_INDEX", "https://index.commoncrawl.org")
CC_DATA = os.getenv("CC_DATA", "https://data.commoncrawl.org")
WORLDBANK = os.getenv("WORLDBANK", "https://api.worldbank.org")
CACHE = os.getenv("MEMENTO_CACHE", os.path.expanduser("~/.cache/memento"))
# seconds between requests to one host
DELAY = {"web.archive.org": 3.0, "arquivo.pt": 0.5, "index.commoncrawl.org": 1.5}
LAST = {}

class RateLimited(Exception):
    pass

def get(url, headers=None, cache=True):
    """Return bytes (b'' for 404). Successful answers are cached."""
    key = os.path.join(CACHE, hashlib.sha256((url + json.dumps(headers or {})).encode()).hexdigest())
    if cache and os.path.exists(key):
        with open(key, "rb") as f:
            return f.read()
    host = urllib.parse.urlsplit(url).hostname
    for attempt in range(3):
        time.sleep(max(0, LAST.get(host, 0) + float(os.getenv("DELAY", DELAY.get(host, 1.0))) - time.time()))
        LAST[host] = time.time()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "memento/0.1 (open source research tool)", **(headers or {})})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            if data[:2] == b"\x1f\x8b" and "Range" not in (headers or {}):
                data = gzip.decompress(data)
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                data = b""
                break
            if e.code == 429:
                raise RateLimited(f"{host} rate limited; try again later")
            if e.code < 500 or attempt == 2:
                raise
        except (urllib.error.URLError, TimeoutError):
            if attempt == 2:
                raise
        time.sleep(2 * (attempt + 1))
    if cache:
        os.makedirs(CACHE, exist_ok=True)
        with open(key + ".tmp", "wb") as f:
            f.write(data)
        os.replace(key + ".tmp", key)
    return data

def jsonl(raw):
    return [json.loads(l) for l in raw.decode("utf-8", "replace").splitlines() if l.startswith("{")]

def wayback(url, a, b, match):
    q = {"url": url, "output": "json", "from": a, "to": b, "matchType": match,
         "filter": "statuscode:200", "limit": 5000,
         "collapse": "timestamp:6" if match == "exact" else "urlkey"}
    raw = get(f"{WAYBACK}/cdx/search/cdx?{urllib.parse.urlencode(q)}")
    rows = json.loads(raw) if raw.strip() else []
    return [dict(zip(rows[0], r), source="wayback", url=r[rows[0].index("original")]) for r in rows[1:]]

def arquivo(url, a, b, match):
    q = {"url": url, "output": "json", "from": a, "to": b, "matchType": match, "limit": 5000}
    rows = jsonl(get(f"{ARQUIVO}/wayback/cdx?{urllib.parse.urlencode(q)}"))
    return [dict(r, source="arquivo") for r in rows if str(r.get("status")) == "200"]

def commoncrawl(url, a, b, match):
    crawls = json.loads(get(CC_INDEX + "/collinfo.json") or b"[]")
    picked = {}
    for c in crawls:
        m = re.match(r"CC-MAIN-(\d{4})", c["id"])
        if m and a <= int(m[1]) <= b:
            picked.setdefault(m[1], c["id"])
    out = []
    for crawl in picked.values():
        q = {"url": url, "output": "json", "matchType": match, "limit": 500}
        rows = jsonl(get(f"{CC_INDEX}/{crawl}-index?{urllib.parse.urlencode(q)}"))
        out += [dict(r, source="commoncrawl") for r in rows if str(r.get("status")) == "200"]
    return out

SOURCES = {"wayback": wayback, "arquivo": arquivo, "commoncrawl": commoncrawl}

def captures(url, a, b, sources, match="exact"):
    rows, errors = [], {}
    for name in sources:
        try:
            rows += SOURCES[name](url, a, b, match)
        except Exception as e:
            errors[name] = str(e)
    return sorted(rows, key=lambda r: r["timestamp"]), errors

def link(r):
    if r["source"] == "wayback":
        return f"{WAYBACK}/web/{r['timestamp']}/{r['url']}"
    if r["source"] == "arquivo":
        return f"{ARQUIVO}/wayback/{r['timestamp']}/{r['url']}"
    return f"{CC_DATA}/{r['filename']} offset={r['offset']} length={r['length']}"

def download(r):
    if r["source"] == "wayback":
        return get(f"{WAYBACK}/web/{r['timestamp']}id_/{r['url']}")
    if r["source"] == "arquivo":
        return get(f"{ARQUIVO}/noFrame/replay/{r['timestamp']}id_/{r['url']}")
    start, size = int(r["offset"]), int(r["length"])
    rec = gzip.decompress(get(f"{CC_DATA}/{r['filename']}", {"Range": f"bytes={start}-{start+size-1}"}))
    rec = rec.split(b"\r\n\r\n", 1)[1] if rec.startswith(b"WARC/") else rec.split(b"\n", 1)[1]
    body = rec.partition(b"\r\n\r\n")[2]
    return zlib.decompressobj(31).decompress(body) if body[:2] == b"\x1f\x8b" else body

class Text(HTMLParser):
    """Visible text, one line per block; table cells joined with ' | '."""
    BLOCK = {"p", "div", "tr", "li", "br", "h1", "h2", "h3", "h4", "table", "title", "section"}
    def __init__(self):
        super().__init__()
        self.parts, self.skip = [], 0
    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self.skip += 1
        elif tag in self.BLOCK:
            self.parts.append("\n")
        elif tag in ("td", "th"):
            self.parts.append(" | ")
    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript"):
            self.skip = max(0, self.skip - 1)
        elif tag in self.BLOCK:
            self.parts.append("\n")
    def handle_data(self, data):
        if not self.skip:
            self.parts.append(re.sub(r"\s+", " ", data))

def pdf_text(raw):
    if shutil.which("pdftotext"):
        return subprocess.run(["pdftotext", "-layout", "-", "-"], input=raw, capture_output=True, timeout=60).stdout.decode("utf-8", "replace")
    try:
        from pypdf import PdfReader
        return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(raw)).pages)
    except ImportError:
        return "[PDF: install pdftotext or pypdf to read it]"

def to_text(raw):
    if raw[:5] == b"%PDF-":
        return pdf_text(raw)
    m = re.search(rb"charset=[\"']?([\w-]+)", raw[:3000], re.I)
    for enc in ([m[1].decode()] if m else []) + ["utf-8", "cp1251"]:
        try:
            doc = raw.decode(enc)
            break
        except (LookupError, UnicodeDecodeError):
            doc = raw.decode("utf-8", "replace")
    p = Text()
    p.feed(doc)
    return "\n".join(l.strip() for l in "".join(p.parts).splitlines() if l.strip(" |"))

def excerpt(text, pattern, context, limit):
    lines = text.splitlines()
    if pattern is None:
        return text[:limit]
    keep = set()
    for i, l in enumerate(lines):
        if pattern.search(l):
            keep.update(range(max(0, i - context), min(len(lines), i + context + 1)))
    return "\n".join(lines[i] for i in sorted(keep))[:limit]

def timeline(url, args):
    sources = args.sources.split(",")
    rows, errors = captures(url, args.start, args.end, sources)
    out, previous = [], None
    for year in range(args.start, args.end + 1, args.step):
        found = [r for r in rows if r["timestamp"].startswith(str(year))]
        # nearest to mid-year; other captures are fallbacks if one fails
        found.sort(key=lambda r: abs(int(r["timestamp"][4:6]) - 6))
        item = {"year": year, "status": "no capture"}
        for r in found[:3]:
            try:
                raw = download(r)
                if not raw:
                    continue
                body = excerpt(to_text(raw), args.pattern, args.context, args.chars)
                item = {"year": year, "status": "ok" if body else "no keyword match",
                        "date": r["timestamp"][:8], "source": r["source"], "link": link(r)}
                if body and body == previous and args.command != "compare":
                    item["text"] = "(same as previous)"
                elif body:
                    item["text"] = previous = body
                break
            except RateLimited as e:
                item = {"year": year, "status": "error", "error": str(e)}
                break
            except Exception as e:
                item = {"year": year, "status": "error", "error": str(e)}
        out.append(item)
    if args.live:
        item = {"year": "live", "date": datetime.date.today().strftime("%Y%m%d"), "link": url}
        try:
            body = excerpt(to_text(get(url, cache=False)), args.pattern, args.context, args.chars)
            item.update(status="ok" if body else "no keyword match", text=body)
        except Exception as e:
            item.update(status="error", error=str(e))
        out.append(item)
    return {"url": url, "results": out, "errors": errors}

def complete(result):
    return not result["errors"] and all(i["status"] != "error" for i in result["results"])

def main(argv=None):
    ap = argparse.ArgumentParser(prog="memento")
    ap.add_argument("command", choices=["captures", "changes", "timeline", "compare", "batch", "inflation"])
    ap.add_argument("target", help="URL, CSV file (batch) or country code (inflation)")
    ap.add_argument("--from", dest="start", type=int, default=2008)
    ap.add_argument("--to", dest="end", type=int, default=datetime.date.today().year)
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--sources", default="wayback,arquivo")
    ap.add_argument("--match", choices=["exact", "prefix", "domain"], default="exact")
    ap.add_argument("--filter", help="regex on URLs (captures)")
    ap.add_argument("--grep", help="regex; print only matching lines with context")
    ap.add_argument("--context", type=int, default=2)
    ap.add_argument("--chars", type=int, default=1200, help="max characters per snapshot")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--live", action="store_true", help="also read the page as it is now")
    ap.add_argument("--out", default="results.jsonl")
    args = ap.parse_args(argv)
    unknown = set(args.sources.split(",")) - set(SOURCES)
    if unknown:
        ap.error("unknown sources: " + ", ".join(unknown))
    args.pattern = re.compile(args.grep, re.I) if args.grep else None
    if args.full:
        args.pattern, args.chars = None, 20000
    web = lambda u: u if re.match(r"https?://", u) else "https://" + u

    if args.command == "inflation":
        raw = get(f"{WORLDBANK}/v2/country/{urllib.parse.quote(args.target)}/indicator/FP.CPI.TOTL?format=json&per_page=200")
        data = json.loads(raw)
        rows = data[1] if len(data) > 1 else []
        print(json.dumps({r["date"]: r["value"] for r in reversed(rows or []) if args.start <= int(r["date"]) <= args.end}))
    elif args.command == "captures":
        rows, errors = captures(args.target, args.start, args.end, args.sources.split(","), args.match)
        if args.filter:
            rows = [r for r in rows if re.search(args.filter, urllib.parse.unquote(r["url"]), re.I)]
        by_url = {}
        for r in rows:
            by_url.setdefault(r["url"], []).append(r["timestamp"][:4])
        for u, years in list(by_url.items())[:100]:
            print(f"{min(years)}-{max(years)}  {u}")
        print(json.dumps({"urls": len(by_url), "shown": min(len(by_url), 100), "errors": errors}))
    elif args.command == "changes":
        rows, errors = captures(web(args.target), args.start, args.end, args.sources.split(","))
        last, versions = {}, []
        for r in rows:  # index only: a new content hash means the page file changed
            if r.get("digest") != last.get(r["source"]):
                versions.append({"date": r["timestamp"][:8], "link": link(r)})
                last[r["source"]] = r.get("digest")
        print(json.dumps({"versions": len(versions), "shown": versions[-100:], "errors": errors}, indent=1))
    elif args.command == "compare":
        args.step, args.live_only = max(1, args.end - args.start), False
        args.chars = 10**7
        result = timeline(web(args.target), args)
        items = [i for i in result["results"] if i["year"] in (args.start, args.end, "live")]
        old, new = items[0], items[-1]
        if old is new or old["status"] != "ok" or new["status"] != "ok":
            print(json.dumps(result, ensure_ascii=False, indent=1))
        else:
            diff = difflib.unified_diff(old["text"].splitlines(), new["text"].splitlines(),
                                        old["link"], new["link"], n=args.context, lineterm="")
            print("\n".join(diff)[:12000] or "No text difference")
    elif args.command == "timeline":
        args.pattern or args.full or print("Tip: pass --grep to save tokens", file=sys.stderr)
        print(json.dumps(timeline(web(args.target), args), ensure_ascii=False, indent=1))
    else:
        settings = [args.start, args.end, args.step, args.grep, args.sources, args.live, args.full]
        done = set()
        if os.path.exists(args.out):
            with open(args.out, encoding="utf-8") as f:
                for line in f:
                    r = json.loads(line)
                    if r["settings"] == settings and complete(r):
                        done.add((r["id"], r["url"]))
        with open(args.target, encoding="utf-8-sig") as f:
            targets = list(csv.DictReader(f))
        with open(args.out, "a", encoding="utf-8") as out:
            for n, t in enumerate(targets, 1):
                url = web(t["url"].strip())
                if (t["id"], url) in done:
                    continue
                result = {"id": t["id"], "settings": settings, **timeline(url, args)}
                out.write(json.dumps(result, ensure_ascii=False) + "\n")
                out.flush()
                print(f"{n}/{len(targets)} {t['id']} {'ok' if complete(result) else 'with errors'}", flush=True)
                if "rate limited" in json.dumps(result):
                    sys.exit("Rate limited. Run the same command later to resume.")

if __name__ == "__main__":
    main()
