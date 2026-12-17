#!/usr/bin/env python3
"""Audit https://goodwinbatteries.in/ to collect authentic brand copy, logos, product URLs, specs, and images."""
import json
import re
import ssl
import urllib.request
from urllib.parse import urljoin, urlparse
from html.parser import HTMLParser
from pathlib import Path

BASE_URL = "https://goodwinbatteries.in/"
OUT_DIR = Path("GOODWIN-AMAZON-CREATIVE-STUDIO/06_CREATIVE_RESEARCH/References/website_audit")
OUT_DIR.mkdir(parents=True, exist_ok=True)

CTX = ssl.create_default_context()
HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"}

class LinkImageParser(HTMLParser):
    def __init__(self, base):
        super().__init__()
        self.base = base
        self.links = set()
        self.images = []
        self.title = ""
        self._in_title = False
        self.text_chunks = []
        self._skip = False
    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag in ("script", "style", "noscript"):
            self._skip = True
        if tag == "title":
            self._in_title = True
        if tag == "a" and d.get("href"):
            u = urljoin(self.base, d["href"]).split("#")[0]
            if urlparse(u).netloc in ("goodwinbatteries.in", "www.goodwinbatteries.in"):
                self.links.add(u)
        if tag == "img":
            src = d.get("src") or d.get("data-src") or ""
            if src:
                self.images.append({"src": urljoin(self.base, src), "alt": d.get("alt", ""), "class": d.get("class", "")})
        if tag == "link" and d.get("href") and "icon" in (d.get("rel") or ""):
            self.images.append({"src": urljoin(self.base, d["href"]), "alt": "favicon", "class": "icon"})
    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript"):
            self._skip = False
        if tag == "title":
            self._in_title = False
    def handle_data(self, data):
        t = data.strip()
        if not t:
            return
        if self._in_title:
            self.title += t + " "
        elif not self._skip:
            self.text_chunks.append(t)

def fetch(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15, context=CTX) as r:
        return r.read().decode("utf-8", errors="ignore")

visited = set()
queue = [BASE_URL, urljoin(BASE_URL, "sitemap.xml"), urljoin(BASE_URL, "sitemap_index.xml"), urljoin(BASE_URL, "products"), urljoin(BASE_URL, "about")]
pages = {}

# First check homepage + sitemaps
for u in list(queue):
    if u in visited:
        continue
    visited.add(u)
    try:
        html = fetch(u)
    except Exception as e:
        print(f"ERR {u}: {e}")
        continue
    if u.endswith(".xml"):
        locs = re.findall(r"<loc>(.*?)</loc>", html)
        print(f"XML {u}: {len(locs)} locs")
        for loc in locs[:40]:
            if loc not in visited:
                queue.append(loc)
        continue
    p = LinkImageParser(u)
    p.feed(html)
    pages[u] = {
        "title": p.title.strip(),
        "images": p.images,
        "links": sorted(p.links),
        "text_sample": " | ".join(p.text_chunks[:120]),
        "html_len": len(html),
    }
    print(f"OK {u} | title={p.title.strip()!r} | imgs={len(p.images)} | links={len(p.links)}")
    # Also detect JS bundles if SPA (React/Vite/Next)
    js_files = re.findall(r'src="([^"]+\.js[^"]*)"', html)
    if js_files:
        pages[u]["js_files"] = [urljoin(u, j) for j in js_files[:10]]
    for lk in sorted(p.links):
        if lk not in visited and len(visited) < 35 and not any(lk.lower().endswith(ext) for ext in (".pdf",".jpg",".png",".webp",".svg",".zip")):
            queue.append(lk)

# Crawl queued pages
while queue and len(pages) < 30:
    u = queue.pop(0)
    if u in visited:
        continue
    visited.add(u)
    try:
        html = fetch(u)
    except Exception as e:
        print(f"ERR {u}: {e}")
        continue
    if u.endswith(".xml"):
        locs = re.findall(r"<loc>(.*?)</loc>", html)
        print(f"XML {u}: {len(locs)} locs")
        for loc in locs[:30]:
            if loc not in visited:
                queue.append(loc)
        continue
    p = LinkImageParser(u)
    p.feed(html)
    pages[u] = {
        "title": p.title.strip(),
        "images": p.images,
        "links": sorted(p.links),
        "text_sample": " | ".join(p.text_chunks[:120]),
        "html_len": len(html),
    }
    print(f"OK {u} | title={p.title.strip()!r} | imgs={len(p.images)} | links={len(p.links)}")

(OUT_DIR / "audit.json").write_text(json.dumps(pages, indent=2))
print(f"Saved {len(pages)} pages to {OUT_DIR / 'audit.json'}")
