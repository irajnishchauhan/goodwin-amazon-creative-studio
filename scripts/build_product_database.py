#!/usr/bin/env python3
"""Parse verified_website_catalog.json into structured SKU Master Database (JSON, CSV, MD) + Missing Approval Queue."""
import csv
import json
from pathlib import Path
from PIL import Image

ROOT = Path("GOODWIN-AMAZON-CREATIVE-STUDIO")
RAW = json.loads((ROOT / "02_PRODUCT_DATABASE/SKU_Master/verified_website_catalog.json").read_text())
OUT_DIR = ROOT / "02_PRODUCT_DATABASE/SKU_Master"
SPEC_DIR = ROOT / "02_PRODUCT_DATABASE/Specifications"
SPEC_DIR.mkdir(parents=True, exist_ok=True)

def extract_after(tokens, label):
    for i, t in enumerate(tokens):
        if t.strip().lower() == label.lower() and i + 1 < len(tokens):
            return tokens[i + 1].strip()
    return ""

def extract_compat(tokens):
    try:
        idx = tokens.index("Recommended for the following automotive applications:")
        end = tokens.index("Find By Exact Vehicle Model")
        return [t.strip() for t in tokens[idx+1:end] if t.strip()]
    except ValueError:
        return []

def extract_highlights(tokens):
    try:
        idx = tokens.index("Goodwin High-Performance Engineering")
        end = tokens.index("Certified Technical Matrix")
        return [t.strip() for t in tokens[idx+1:end] if t.strip()]
    except ValueError:
        return []

def extract_summary(tokens, model_name):
    # First descriptive sentence right after repeated model title
    for i, t in enumerate(tokens):
        if t.strip() == model_name and i + 1 < len(tokens):
            nxt = tokens[i+1].strip()
            if len(nxt) > 25 and nxt != "Capacity":
                return nxt
    return ""

skus = []
for idx, p in enumerate(RAW["products"], start=1):
    slug = p["slug"]
    toks = p["text"]
    model = extract_after(toks, "Model Number") or slug.upper()
    series = extract_after(toks, "Battery Series")
    tech = extract_after(toks, "Technology")
    capacity = extract_after(toks, "Rated Capacity") or extract_after(toks, "Capacity")
    voltage = extract_after(toks, "Nominal Voltage") or extract_after(toks, "Voltage")
    dimensions = extract_after(toks, "Dimensions (L x W x H)")
    weight = extract_after(toks, "Total Filled Weight")
    terminal = extract_after(toks, "Terminal Layout & Polarity")
    warranty = extract_after(toks, "Warranty Coverage") or extract_after(toks, "Warranty")
    # Category breadcrumb sits right after "Products"
    category = ""
    if "Products" in toks:
        pi = toks.index("Products")
        if pi + 1 < len(toks):
            category = toks[pi + 1]
    compat = extract_compat(toks)
    highlights = extract_highlights(toks)
    summary = extract_summary(toks, model)

    local_imgs = []
    for li in p.get("local_images", []):
        fp = Path(li["file"])
        if fp.exists():
            with Image.open(fp) as im:
                w, h = im.size
                mode = im.mode
            local_imgs.append({
                "path": li["file"],
                "filename": fp.name,
                "width": w,
                "height": h,
                "mode": mode,
                "alt": li.get("alt", ""),
                "source_url": li.get("url", ""),
            })

    missing = []
    if not dimensions: missing.append("Dimensions")
    if not weight: missing.append("Weight")
    if not capacity: missing.append("Capacity")
    if not voltage: missing.append("Voltage")
    if not warranty: missing.append("Warranty")
    if not compat: missing.append("Vehicle Compatibility")
    # Always flag Amazon-specific unverified fields
    missing_for_amazon = [
        "Amazon ASIN (not yet provided / not live on amazon.in)",
        "Warranty Free-Replacement vs. Pro-Rata Split (needed if showing split chart)",
        "Exact CCA (Cold Cranking Amps) value (not listed on product page)",
        "BIS Certificate Number / Formal Certification Proof (required before displaying BIS/ISO badge on Amazon)",
    ]
    if "48" in warranty and "Months" in warranty:
        missing_for_amazon.append("Exact *T&C footnote for 48* Months Warranty printed on battery label")

    sku_code = f"SKU_{idx:03d}"
    record = {
        "sku_id": sku_code,
        "slug": slug,
        "product_name": model,
        "series": series,
        "category": category,
        "technology": tech,
        "voltage": voltage,
        "capacity": capacity,
        "dimensions_mm": dimensions,
        "filled_weight": weight,
        "terminal_layout": terminal,
        "warranty": warranty,
        "applications": compat,
        "verified_selling_points": highlights,
        "verified_summary": summary,
        "source_url": p["url"],
        "amazon_asin": "PENDING_CLIENT_INPUT",
        "primary_image": local_imgs[0]["path"] if local_imgs else "",
        "local_images": local_imgs,
        "missing_core_specs": missing,
        "approval_flags": missing_for_amazon,
        "ready_for_creative_production": bool(local_imgs and voltage and capacity and dimensions and warranty),
        "creative_status": "PILOT_ACTIVE" if slug == "gw-tz4lb" else "QUEUED_VERIFIED",
    }
    skus.append(record)

# Prioritize GW-TZ4LB as SKU_001 (flagship Two-Wheeler battery recommended for pilot!)
skus.sort(key=lambda r: (0 if r["slug"] == "gw-tz4lb" else (1 if r["slug"] in ("gw-tz5lb", "gw-xl2-5lc", "gw-xl5lb") else (2 if "inverter" in r["slug"] else 3)), r["slug"]))
for i, r in enumerate(skus, start=1):
    r["sku_id"] = f"SKU_{i:03d}"

# Save JSON
(OUT_DIR / "sku_database.json").write_text(json.dumps({
    "brand": "GOODWIN BATTERIES",
    "source": "https://goodwinbatteries.in/",
    "total_skus": len(skus),
    "ready_skus": sum(1 for s in skus if s["ready_for_creative_production"]),
    "pilot_sku": "SKU_001 (GW-TZ4LB — 48 Months)",
    "skus": skus,
}, indent=2))

# Save CSV
csv_fields = ["sku_id", "slug", "product_name", "category", "technology", "voltage", "capacity", "dimensions_mm", "filled_weight", "terminal_layout", "warranty", "applications", "amazon_asin", "primary_image", "ready_for_creative_production"]
with (OUT_DIR / "sku_database.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=csv_fields)
    w.writeheader()
    for s in skus:
        row = {k: ("; ".join(s[k]) if isinstance(s[k], list) else s[k]) for k in csv_fields}
        w.writerow(row)

# Save Markdown Master Table
md = [
    "# GOODWIN BATTERIES — Verified Master Product Database",
    "",
    f"**Source Audited:** `https://goodwinbatteries.in/`  ",
    f"**Total Verified SKUs:** {len(skus)}  ",
    f"**SKUs Ready for Creative Production (Assets + Verified Core Specs):** {sum(1 for s in skus if s['ready_for_creative_production'])}  ",
    f"**Pilot SKU (First Complete Gallery + A+ Content):** `SKU_001` — **{skus[0]['product_name']}** (`gw-tz4lb`)",
    "",
    "> **Zero Fabrication Notice:** Every specification below was extracted directly from official product pages on `goodwinbatteries.in`. Missing Amazon ASINs, warranty pro-rata splits, CCA values, and 4-wheeler/commercial SKU specs are explicitly logged in `missing_specs_approval_queue.md`.",
    "",
    "| SKU ID | Product Name | Category | Voltage | Capacity | Dimensions (L×W×H) | Weight | Terminal | Warranty | Applications | Amazon ASIN | Status |",
    "|---|---|---|---|---|---|---|---|---|---|---|---|",
]
for s in skus:
    apps = ", ".join(s["applications"][:4]) + ("..." if len(s["applications"]) > 4 else "")
    md.append(f"| `{s['sku_id']}` | {s['product_name']} | {s['category']} | {s['voltage']} | {s['capacity']} | {s['dimensions_mm']} | {s['filled_weight']} | {s['terminal_layout']} | {s['warranty']} | {apps} | {s['amazon_asin']} | {s['creative_status']} |")

(OUT_DIR / "sku_database.md").write_text("\n".join(md) + "\n")

# Save Detailed Spec Sheet for Pilot SKU_001
pilot = skus[0]
spec_md = [
    f"# Verified Product Specification Sheet — {pilot['sku_id']} ({pilot['product_name']})",
    "",
    f"- **Official URL:** {pilot['source_url']}",
    f"- **Category:** {pilot['category']}",
    f"- **Battery Series:** {pilot['series']}",
    f"- **Technology:** {pilot['technology']}",
    f"- **Nominal Voltage:** {pilot['voltage']}",
    f"- **Rated Capacity:** {pilot['capacity']}",
    f"- **Dimensions (L × W × H):** {pilot['dimensions_mm']}",
    f"- **Total Filled Weight:** {pilot['filled_weight']}",
    f"- **Terminal Layout & Polarity:** {pilot['terminal_layout']}",
    f"- **Warranty Coverage:** {pilot['warranty']}",
    f"- **Verified Applications:** {', '.join(pilot['applications'])}",
    f"- **Verified Engineering Highlights:** {', '.join(pilot['verified_selling_points'])}",
    f"- **Verified Summary:** {pilot['verified_summary']}",
    f"- **Visible Physical Label Details (Inspected on `gw-tz4lb_01.png`):**",
    "  - Original `GOODWIN™` logo + `Your Trusted Power Source`",
    "  - `TWO WHEELER BATTERY` / `12V GW-TZ4LB`",
    "  - `48* MONTHS WARRANTY` badge",
    "  - `JAPANESE TECHNOLOGY CALCIUM BATTERY`",
    "  - `Eco Friendly`, `Recycle`, `High Performance`, `MAKE IN INDIA` mark",
    "  - Signature green heavy-duty polymer casing with black (-) left terminal cap and red (+) right terminal cap",
    "",
    "## Authentic Local Product Images",
]
for im in pilot["local_images"]:
    spec_md.append(f"- `{im['path']}` — {im['width']}×{im['height']} px ({im['mode']}) — {im['alt']}")
spec_md += ["", "## Approval Flags (Do Not Fabricate)", ""] + [f"- [ ] {fl}" for fl in pilot["approval_flags"]]
(SPEC_DIR / "SKU_001_GW-TZ4LB_spec.md").write_text("\n".join(spec_md) + "\n")

# Save Missing Specs & Approval Queue
queue_md = [
    "# Missing Product Information & Client Approval Queue",
    "",
    "Per strict **Zero Fabrication** rules, none of the unverified items below have been invented or placed into final Amazon creatives:",
    "",
    "## 1. Account & Amazon Listing Identifiers (Required Before Live Upload)",
    "- [ ] **Amazon India ASINs** for all 30 Goodwin Batteries SKUs (none currently live on `amazon.in` via public search).",
    "- [ ] **Amazon Brand Registry Status** confirmation (required to publish Brand Store & A+ Content on `amazon.in`).",
    "- [ ] **Amazon Storefront Navigation Structure** confirmation (categories currently verified with live SKUs on `goodwinbatteries.in`: **Two-Wheeler**, **Inverter & UPS**, **VRLA & SMF / Gold Series**, **Lithium / Agro**).",
    "",
    "## 2. Unlisted Categories Found on Website Navigation (No Individual SKU Pages Yet)",
    "- [ ] **Four-Wheeler / Car & SUV Batteries** (`GW-AGM60` / `GW-AGM70` referenced on website banner/upcoming sections, but `/products?category=automotive` currently lists 0 active SKUs).",
    "- [ ] **Commercial Vehicle & Tractor Batteries** (`/products?category=commercial` currently lists 0 active SKUs).",
    "- [ ] **E-Rickshaw Batteries** (`GW-ER140` referenced in category visual, but `/products?category=e-rickshaw` currently lists 0 active SKUs).",
    "  - *Creative Action Taken:* Category tiles in Brand Store showcase verified live inventory (`Two-Wheeler Batteries`, `Inverter & Tubular Batteries`, `VRLA & SMF Backup Batteries`, `Lithium & Agro Batteries`) plus verified application lifestyle imagery—without inventing fake 4-wheeler SKU numbers!",
    "",
    "## 3. Technical & Compliance Details Pending Client Sign-Off",
    "- [ ] **Exact Free-Replacement vs. Pro-Rata Split** for the `48* Months` warranty on `GW-TZ4LB`, `GW-TZ5LB`, `GW-XL2.5LC`, `GW-XL5LB` (and `72 Months` on Tubular Inverters). Creatives state `48* Months Warranty` strictly matching the physical battery label and official site, without inventing a pro-rata breakdown.",
    "- [ ] **BIS / ISO Certificate Numbers** — website mentions `BIS Certified`; confirm exact license numbers before adding regulatory compliance marks to Amazon A+ / compliance docs.",
    "- [ ] **Cold Cranking Amps (CCA)** & exact terminal polarity schematic (Left Negative / Right Positive confirmation on `GW-TZ4LB` — visually inspected as Left Black cap, Right Red cap on `gw-tz4lb_01.png`).",
    "- [ ] **Package Contents (What's in the Box)** — confirm whether mounting nuts/bolts and warranty card are included in the Amazon box.",
    "- [ ] **First Deliverables Creative Approval Gate:** Review Brand Store Hero Banner + `SKU_001` (`GW-TZ4LB`) 9-Image Listing Gallery + A+ Content before bulk-producing the remaining 29 SKUs.",
]
(OUT_DIR / "missing_specs_approval_queue.md").write_text("\n".join(queue_md) + "\n")

print(f"Database built successfully! Total SKUs: {len(skus)}")
print(f"Pilot SKU_001: {pilot['product_name']} | {pilot['voltage']} | {pilot['capacity']} | {pilot['dimensions_mm']} | {pilot['filled_weight']} | {pilot['warranty']}")
print(f"Pilot Apps: {pilot['applications']}")
print(f"Pilot Images: {len(pilot['local_images'])}")
