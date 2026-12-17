#!/usr/bin/env python3
"""Fetch full verified product catalog & download authentic logos + product PNGs from goodwinbatteries.in."""
import json
import os
import re
import ssl
import urllib.request
from urllib.parse import quote, unquote, urlparse, parse_qs
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path("GOODWIN-AMAZON-CREATIVE-STUDIO")
AUDIT_PATH = ROOT / "06_CREATIVE_RESEARCH/References/website_audit/audit.json"
LOGO_DIR = ROOT / "01_BRAND_IDENTITY/Logo"
BRAND_ASSETS_DIR = ROOT / "brand-assets"
PROD_IMG_DIR = ROOT / "02_PRODUCT_DATABASE/Product_Images"
PROD_ASSETS_DIR = ROOT / "product-assets"
GALLERY_DIR = ROOT / "brand-assets/authentic-gallery"
OUT_CATALOG = ROOT / "02_PRODUCT_DATABASE/SKU_Master/verified_website_catalog.json"

for d in (LOGO_DIR, BRAND_ASSETS_DIR, PROD_IMG_DIR, PROD_ASSETS_DIR, GALLERY_DIR):
    d.mkdir(parents=True, exist_ok=True)

CTX = ssl.create_default_context()
HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"}

class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.skip = False
        self.chunks = []
        self.imgs = []
    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag in ("script", "style", "noscript"):
            self.skip = True
        if tag == "img" and d.get("src"):
            self.imgs.append({"src": d["src"], "alt": d.get("alt", "")})
    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript"):
            self.skip = False
    def handle_data(self, data):
        if not self.skip:
            t = data.strip()
            if t:
                self.chunks.append(t)

def fetch_bytes(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20, context=CTX) as r:
        return r.read()

def unwrap_next_img(src):
    if src.startswith("/_next/image") or "/_next/image?" in src:
        qs = parse_qs(urlparse(src).query)
        raw = qs.get("url", [""])[0]
        if raw:
            return "https://goodwinbatteries.in" + quote(unquote(raw), safe="/:@!$&'()*+,;=-._~")
    if src.startswith("/"):
        return "https://goodwinbatteries.in" + quote(unquote(src), safe="/:@!$&'()*+,;=-._~")
    return src

def download(url, dest_paths):
    data = fetch_bytes(url)
    for p in dest_paths:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    return len(data)

audit = json.loads(AUDIT_PATH.read_text())
prod_links = sorted({lk for info in audit.values() for lk in info.get("links", []) if "/products/" in lk})

# 1. Download official logos
logos = {
    "Goodwin_Logo_Full.png": "https://goodwinbatteries.in/assets/logo/Goodwin.png",
    "Goodwin_Logo_Mark.png": "https://goodwinbatteries.in/assets/logo/g-logo.png",
}
downloaded_logos = {}
for fname, url in logos.items():
    try:
        sz = download(url, [LOGO_DIR / fname, BRAND_ASSETS_DIR / fname])
        downloaded_logos[fname] = {"url": url, "bytes": sz}
        print(f"LOGO OK: {fname} ({sz} bytes)")
    except Exception as e:
        print(f"LOGO ERR {fname}: {e}")

# 2. Fetch every product page and extract full text + specs + images
catalog = []
for url in prod_links:
    slug = url.rstrip("/").split("/")[-1]
    try:
        html = fetch_bytes(url).decode("utf-8", errors="ignore")
    except Exception as e:
        print(f"PROD ERR {slug}: {e}")
        continue
    te = TextExtractor()
    te.feed(html)
    # Extract clean original image URLs (excluding logo/icon)
    prod_imgs = []
    seen = set()
    for im in te.imgs:
        raw_url = unwrap_next_img(im["src"])
        if "/assets/logo/" in raw_url or raw_url in seen:
            continue
        if "/assets/products/" in raw_url:
            seen.add(raw_url)
            prod_imgs.append({"url": raw_url, "alt": im["alt"]})
    # Also try extracting JSON/RSC product data embedded in Next.js script tags
    rsc_specs = re.findall(r'"(dimensions|weight|capacity|voltage|warranty|sku|model|category|applications|features|mrp|price)"\s*:\s*([^,\}\]]+)', html)
    catalog.append({
        "slug": slug,
        "url": url,
        "text": te.chunks,
        "images": prod_imgs,
        "rsc_hints": rsc_specs[:40],
    })
    print(f"PROD OK: {slug} | text_tokens={len(te.chunks)} | prod_imgs={len(prod_imgs)}")

# Also save About & Gallery text + images
extra_pages = {}
for page_name in ("", "about", "gallery", "upcoming-products"):
    u = "https://goodwinbatteries.in/" + page_name
    try:
        html = fetch_bytes(u).decode("utf-8", errors="ignore")
        te = TextExtractor()
        te.feed(html)
        extra_pages[page_name or "home"] = {
            "url": u,
            "text": te.chunks,
            "images": [{"url": unwrap_next_img(i["src"]), "alt": i["alt"]} for i in te.imgs],
        }
        print(f"PAGE OK: {u} | text_tokens={len(te.chunks)}")
    except Exception as e:
        print(f"PAGE ERR {u}: {e}")

# 3. Download authentic product images for key SKUs (primary + side/angle views for two-wheelers + 1 primary for each other product)
priority_slugs = {"gw-tz4lb", "gw-tz5lb", "gw-xl2-5lc", "gw-xl5lb", "gw-tz4lb-12m", "gw-tz4lb-18m"}
for item in catalog:
    slug = item["slug"]
    imgs = item["images"]
    if not imgs:
        continue
    limit = 6 if slug in priority_slugs else 1
    saved = []
    for idx, im in enumerate(imgs[:limit]):
        ext = Path(urlparse(im["url"]).path).suffix or ".png"
        fname = f"{slug}_{idx+1:02d}{ext}"
        try:
            sz = download(im["url"], [PROD_IMG_DIR / slug / fname, PROD_ASSETS_DIR / slug / fname])
            saved.append({"file": str(PROD_IMG_DIR / slug / fname), "url": im["url"], "alt": im["alt"], "bytes": sz})
        except Exception as e:
            print(f"  IMG ERR {slug} {im['url']}: {e}")
    item["local_images"] = saved

# 4. Download authentic gallery/about/category images from website for reference
gallery_seen = set()
for pname, pinfo in extra_pages.items():
    for im in pinfo["images"]:
        u = im["url"]
        if any(k in u for k in ("/assets/about/", "/assets/categories/", "/assets/gallery/")) and u not in gallery_seen:
            gallery_seen.add(u)
            fname = Path(unquote(urlparse(u).path)).name
            try:
                sz = download(u, [GALLERY_DIR / fname])
                print(f"GALLERY OK: {fname} ({sz} bytes)")
            except Exception as e:
                print(f"GALLERY ERR {fname}: {e}")

OUT_CATALOG.write_text(json.dumps({
    "source": "https://goodwinbatteries.in/",
    "logos": downloaded_logos,
    "extra_pages": extra_pages,
    "products": catalog,
}, indent=2))
print(f"DONE! Saved {len(catalog)} products to {OUT_CATALOG}")
