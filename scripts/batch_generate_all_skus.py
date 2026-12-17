#!/usr/bin/env python3
"""
GOODWIN BATTERIES — High-Speed Multi-SKU Creative Production Engine (SKU_002 through SKU_030)
Renders 9 Listing Images (2000x2000) + 7 A+ Content Modules (1464x625 & 1464x600) for each of the
remaining 29 verified SKUs (464 creatives total) using 100% authentic Goodwin product cutouts,
authentic Goodwin logo, verified specifications from sku_database.json, and a 6-worker Chrome pool.
"""
import collections
import concurrent.futures
import html as html_esc
import json
import re
import subprocess
import threading
import time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path("/Users/rajnishsinghchauhan/Downloads/GCP Projects/GOODWIN-AMAZON-CREATIVE-STUDIO")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SKU_DB_PATH = ROOT / "02_PRODUCT_DATABASE/SKU_Master/sku_database.json"
SPEC_DIR = ROOT / "02_PRODUCT_DATABASE/Specifications"

def uri(rel_or_abs) -> str:
    p = Path(rel_or_abs)
    if not p.is_absolute():
        p = ROOT / p
    return p.resolve().as_uri()

LOGO_FULL = uri("01_BRAND_IDENTITY/Logo/Goodwin_Logo_Full.png")
BG_HERO = uri("templates/bg_hero_automotive_stage.jpg")
BG_PEDESTAL = uri("templates/bg_studio_pedestal_square.jpg")
BG_MOTO = uri("templates/bg_motorcycle_indian_dusk.jpg")
BG_HIGHWAY = uri("templates/bg_indian_highway_motion.jpg")
GAL_INDUSTRIAL = uri("brand-assets/authentic-gallery/industrial.jpg")
GAL_TWO_WHEELER = uri("brand-assets/authentic-gallery/two-wheelers.jpg")
GAL_AGRO = uri("brand-assets/authentic-gallery/agricultural-tractors.jpg")
GAL_ABOUT_HERO = uri("brand-assets/authentic-gallery/about-hero.jpg")

COMMON_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: 100%; height: 100%; overflow: hidden;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Helvetica Neue', Arial, sans-serif;
  color: #FFFFFF; -webkit-font-smoothing: antialiased;
}
.logo-pill {
  display: inline-flex; align-items: center;
  background: rgba(255,255,255,0.96); border-radius: 14px; padding: 10px 22px;
  box-shadow: 0 10px 28px rgba(0,0,0,0.38);
}
.logo-pill img { display: block; height: 46px; width: auto; }
.kicker {
  font-size: 23px; font-weight: 800; letter-spacing: 0.2em; text-transform: uppercase;
  color: #38BDF8; display: inline-flex; align-items: center; gap: 14px;
}
.kicker::before { content:''; width: 38px; height: 4px; background: linear-gradient(90deg,#1E88FF,#38BDF8); display:inline-block; }
.glass-panel {
  background: linear-gradient(180deg, rgba(11, 31, 58, 0.84) 0%, rgba(5, 12, 24, 0.92) 100%);
  border: 1px solid rgba(203, 213, 225, 0.24);
  border-radius: 24px;
  box-shadow: 0 22px 50px rgba(0,0,0,0.45);
}
.floor-shadow {
  position: absolute; border-radius: 50%;
  background: radial-gradient(ellipse at center, rgba(0,0,0,0.85) 0%, rgba(0,0,0,0.4) 50%, rgba(0,0,0,0) 76%);
  filter: blur(10px);
}
"""

def classify_category(slug: str, apps: list[str]) -> str:
    sl = slug.lower()
    if any(k in sl for k in ("tz4lb", "tz5lb", "xl2-5lc", "xl5lb")):
        return "Two-Wheeler VRLA"
    if "inverter" in sl or "tubular" in sl:
        return "Inverter & Tubular"
    if "lithium" in sl:
        return "Lithium Series"
    if "gold" in sl:
        return "Gold Series VRLA"
    if "agro" in sl:
        return "Agro & Utility VRLA"
    return "VRLA & SMF Backup"

def ensure_transparent_cutout(img_path: Path) -> Path:
    """If an authentic product image has a solid pure-black border (like SKU_013), cleanly key only outer black."""
    with Image.open(img_path) as im:
        if im.mode in ("RGBA", "LA"):
            return img_path
        rgba = im.convert("RGBA")
        w, h = rgba.size
        px = rgba.load()
        # Only flood-fill outer connected pure-black pixels (r,g,b <= 8)
        visited = bytearray(w * h)
        q = collections.deque()
        for x, y in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
            r, g, b, a = px[x, y]
            if r <= 10 and g <= 10 and b <= 10:
                q.append((x, y))
                visited[y * w + x] = 1
        while q:
            cx, cy = q.popleft()
            px[cx, cy] = (0, 0, 0, 0)
            for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                if 0 <= nx < w and 0 <= ny < h:
                    idx = ny * w + nx
                    if not visited[idx]:
                        r, g, b, a = px[nx, ny]
                        if r <= 12 and g <= 12 and b <= 12:
                            visited[idx] = 1
                            q.append((nx, ny))
        out = img_path.with_name(img_path.stem + "_cutout.png")
        rgba.save(out, "PNG")
        print(f"CUTOUT CLEANED: {img_path.name} -> {out.name}")
        return out

def pick_best_product_image(sku: dict) -> Path:
    slug = sku["slug"]
    side = ROOT / "02_PRODUCT_DATABASE/Product_Images" / slug / f"{slug}_side_48m.png"
    if side.exists():
        return side
    p0 = ROOT.parent / sku["primary_image"] if not Path(sku["primary_image"]).is_absolute() else Path(sku["primary_image"])
    if not p0.exists():
        p0 = ROOT / sku["primary_image"].replace("GOODWIN-AMAZON-CREATIVE-STUDIO/", "")
    return ensure_transparent_cutout(p0)

def parse_dims(dim_str: str):
    nums = re.findall(r"(\d+(?:\.\d+)?)", dim_str or "")
    if len(nums) >= 3:
        return nums[0], nums[1], nums[2]
    return "—", "—", "—"

def short_ah(cap: str) -> str:
    m = re.search(r"(\d+(?:\.\d+)?\s*Ah)", cap or "", re.I)
    return m.group(1).replace(" ", "") if m else (cap or "—")

def short_warr(w: str) -> str:
    m = re.search(r"(\d+)\s*Months?", w or "", re.I)
    return f"{m.group(1)}M*" if m else (w or "—")

def esc(s: str) -> str:
    return html_esc.escape(str(s or ""))

def get_theme_and_copy(sku: dict):
    cat = sku["category"]
    slug = sku["slug"].lower()
    apps = sku.get("applications") or ["Automotive & Backup Power"]
    highlights = sku.get("verified_selling_points") or []
    summary = sku.get("verified_summary") or f"Dependable {sku['voltage']} {short_ah(sku['capacity'])} Goodwin battery engineered for reliable performance."

    if cat == "Two-Wheeler VRLA":
        app_bg = BG_MOTO
        story_bg2 = GAL_TWO_WHEELER
        headline_app = "BUILT FOR DAILY<br><span style='color:#38BDF8;'>TWO-WHEELERS</span>"
        hero_hook = "INSTANT START.<br><span style='color:#38BDF8;'>EVERY RIDE.</span>"
        usage_kicker = "DESIGNED FOR DAILY RIDERS"
        features = [
            ("High Starting Power", "Dependable self-start cranking torque for quick everyday ignition."),
            ("Sealed Maintenance-Free", "Spill-proof VRLA AGM construction requires no regular water top-ups."),
            ("Vibration & Heat Resistant", "Reinforced heavy-duty casing built for Indian roads and summers."),
            (f"{sku['warranty']}* Warranty", "Backed by Goodwin warranty coverage (*T&C apply) and serial lookup."),
        ]
        build_cards = [
            ("REINFORCED CASING", "Shock-Resistant Polymer", "Heavy-duty molded walls built to withstand Indian road vibrations."),
            ("SEALED TOP COVER", "Spill-Proof VRLA Housing", "Factory-sealed maintenance-free enclosure prevents acid leakage."),
            ("GENUINE MARKINGS", "Clear Model Identification", f"Authentic label displays {sku['voltage']} {sku['product_name']} specs."),
        ]
        care_step1 = f"Clean the battery tray and confirm {sku['dimensions_mm']} fitment with {sku['terminal_layout']} alignment."
    elif cat == "Inverter & Tubular":
        app_bg = BG_HIGHWAY
        story_bg2 = GAL_ABOUT_HERO
        headline_app = "UNINTERRUPTED POWER<br><span style='color:#38BDF8;'>HOMES &amp; OFFICES</span>"
        hero_hook = "LONG BACKUP.<br><span style='color:#38BDF8;'>ZERO WORRY.</span>"
        usage_kicker = "BUILT FOR INDIAN POWER CUTS"
        features = [
            ("Tall Tubular Architecture", f"High-capacity {short_ah(sku['capacity'])} design engineered for deep-cycle backup."),
            ("Low Maintenance Design", "Reduced water loss and float-level indicators simplify routine checks."),
            ("Heavy-Duty Plate Life", "Built to handle frequent power outages and steady daily recharge cycles."),
            (f"{sku['warranty']}* Warranty", "72* Months coverage (36M Flat + 36M Pro-rata, *T&C apply)."),
        ]
        build_cards = [
            ("LEVEL INDICATORS", "6 Visual Float Plugs", "Top electrolyte level indicators let you check fluid levels at a glance."),
            ("HEAVY-DUTY HANDLES", "Safe Carrying Straps", "Integrated side lifting ropes support secure home & office installation."),
            ("TUBULAR CONTAINER", "Reinforced Ribbed Body", "Heat-dissipating ribbed polymer body engineered for long backup life."),
        ]
        care_step1 = f"Place on a ventilated, level inverter trolley matching {sku['dimensions_mm']} footprint ({sku['filled_weight']})."
    elif "agro" in slug or any("agro" in a.lower() or "sprayer" in a.lower() for a in apps):
        app_bg = GAL_AGRO
        story_bg2 = GAL_INDUSTRIAL
        headline_app = "FIELD-READY POWER<br><span style='color:#38BDF8;'>AGRO &amp; E-MOBILITY</span>"
        hero_hook = "RUGGED POWER.<br><span style='color:#38BDF8;'>ALL DAY FIELD USE.</span>"
        usage_kicker = "ENGINEERED FOR FIELD DEMANDS"
        features = [
            ("Deep Discharge Recovery", f"{sku['voltage']} {short_ah(sku['capacity'])} engineered for sustained agricultural sprayer & utility cycles."),
            ("Sealed & Spill-Proof", f"{sku['technology']} construction operates cleanly in rugged field environments."),
            ("Consistent Cycle Output", "Built for dependable daily charging and extended operating sessions."),
            (f"{sku['warranty']}* Warranty", "Genuine factory-sealed Goodwin unit backed by warranty support (*T&C apply)."),
        ]
        build_cards = [
            ("PROTECTED TERMINALS", f"{sku['terminal_layout']} Fitment", "Precision faston terminals ensure tight, vibration-resistant electrical contact."),
            ("SEALED ENCLOSURE", "Maintenance-Free Housing", "Factory-sealed casing keeps dust, moisture, and field debris out."),
            ("GENUINE MARKINGS", "Clear Spec & Warranty Label", f"Authentic front label displays {sku['voltage']} {short_ah(sku['capacity'])} & warranty tier."),
        ]
        care_step1 = f"Confirm compartment size ({sku['dimensions_mm']}) and {sku['terminal_layout']} connectors before fitting."
    else:
        app_bg = GAL_INDUSTRIAL
        story_bg2 = GAL_ABOUT_HERO
        headline_app = "DEPENDABLE BACKUP<br><span style='color:#38BDF8;'>UPS &amp; STANDBY</span>"
        hero_hook = "STEADY STANDBY.<br><span style='color:#38BDF8;'>ALWAYS READY.</span>"
        usage_kicker = "RELIABLE STANDBY & BACKUP POWER"
        features = [
            ("Steady Standby Output", f"{sku['voltage']} {short_ah(sku['capacity'])} {sku['technology']} engineered for clean backup transitions."),
            ("Zero-Maintenance Sealed", "Completely sealed spill-proof construction—no acid checks or water top-ups."),
            ("Compact Precision Fit", f"Standard {sku['dimensions_mm']} housing ({sku['filled_weight']}) for easy drop-in replacement."),
            (f"{sku['warranty']}* Warranty", "Backed by Goodwin warranty coverage (*T&C apply) and serial verification."),
        ]
        build_cards = [
            ("PRECISION TERMINALS", f"{sku['terminal_layout']} Layout", "Clean terminal caps protect against accidental shorts during shipping & install."),
            ("SEALED CASING", "Leak-Proof VRLA Body", "Impact-resistant sealed enclosure supports safe indoor UPS & lighting use."),
            ("GENUINE LABELING", "Verified Technical Details", f"Authentic Goodwin label prints exact {sku['voltage']} {short_ah(sku['capacity'])} rating."),
        ]
        care_step1 = f"Check UPS/device bay size ({sku['dimensions_mm']}) and {sku['terminal_layout']} polarity before connecting."

    # Also incorporate verified website highlights if available
    if highlights:
        features[0] = (highlights[0], features[0][1])

    return {
        "app_bg": app_bg,
        "story_bg2": story_bg2,
        "headline_app": headline_app,
        "hero_hook": hero_hook,
        "usage_kicker": usage_kicker,
        "features": features,
        "build_cards": build_cards,
        "care_step1": care_step1,
        "summary": summary,
        "apps": apps,
    }

def build_main_image(prod_path: Path, dest_paths: list[Path]):
    canvas = Image.new("RGBA", (2000, 2000), (255, 255, 255, 255))
    prod = Image.open(prod_path).convert("RGBA")
    bbox = prod.getbbox()
    if bbox:
        prod = prod.crop(bbox)
    scale = min(1700 / prod.width, 1680 / prod.height)
    new_w, new_h = int(prod.width * scale), int(prod.height * scale)
    prod_resized = prod.resize((new_w, new_h), Image.LANCZOS)

    shadow = Image.new("RGBA", (2000, 2000), (0, 0, 0, 0))
    draw = ImageDraw.Draw(shadow)
    cx = 1000
    py = (2000 - new_h) // 2 - 20
    base_y = py + new_h
    draw.ellipse((cx - int(new_w * 0.44), base_y - 34, cx + int(new_w * 0.44), base_y + 40), fill=(15, 23, 42, 65))
    shadow = shadow.filter(ImageFilter.GaussianBlur(26))

    canvas = Image.alpha_composite(canvas, shadow)
    px = (2000 - new_w) // 2
    canvas.paste(prod_resized, (px, py), prod_resized)
    final_rgb = canvas.convert("RGB")
    for p in dest_paths:
        p.parent.mkdir(parents=True, exist_ok=True)
        final_rgb.save(p, "JPEG", quality=94, subsampling=0, optimize=True)

def pick_comparison_peers(sku: dict, all_skus: list[dict]) -> list[dict]:
    cat = sku["category"]
    peers = [s for s in all_skus if s["category"] == cat and s["sku_id"] != sku["sku_id"]]
    # Prefer distinct capacities/models rather than duplicate warranty variants where possible
    selected = [sku]
    seen_base = {re.sub(r"-(12m|18m)$", "", sku["slug"])}
    for p in peers:
        base = re.sub(r"-(12m|18m)$", "", p["slug"])
        if base not in seen_base and len(selected) < 4:
            selected.append(p)
            seen_base.add(base)
    for p in peers:
        if p not in selected and len(selected) < 4:
            selected.append(p)
    # If fewer than 4 in category (e.g. 3 Inverter Tubulars), keep exact verified peers (3 columns cleanly!)
    return selected

def build_sku_html_jobs(sku: dict, all_skus: list[dict], prod_uri_map: dict):
    sku_id = sku["sku_id"]
    tag = sku_id.replace("_", "")  # SKU002
    name = sku["product_name"]
    short_name = re.sub(r"\s*\([^)]*\)\s*", "", name).strip()
    cat = sku["category"]
    volt = sku["voltage"]
    cap = sku["capacity"]
    cap_s = short_ah(cap)
    dims = sku["dimensions_mm"]
    L, W, H = parse_dims(dims)
    wt = sku["filled_weight"]
    term = sku["terminal_layout"]
    warr = sku["warranty"]
    warr_s = short_warr(warr)
    tech = sku["technology"]
    prod_uri = prod_uri_map[sku_id]
    theme = get_theme_and_copy(sku)

    html_dir = ROOT / f"templates/html_sources/{sku_id.lower()}"
    sku_list_dir = ROOT / f"04_LISTING_IMAGES/{sku_id}"
    exp_list_dir = ROOT / f"08_FINAL_EXPORTS/Listing_Images/{sku_id}"
    sku_aplus_dir = ROOT / f"05_A_PLUS_CONTENT/{sku_id}"
    exp_aplus_dir = ROOT / f"08_FINAL_EXPORTS/A_Plus_Content/{sku_id}"
    pend_dir = ROOT / f"07_APPROVAL/Pending/{sku_id}"

    jobs = []

    # --- LISTING IMAGE 02: KEY FEATURES ---
    feat_icons = [
        '<svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="2.2"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>',
        '<svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="2.2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/></svg>',
        '<svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="2.2"><path d="M14 14.76V3.5a2.5 2.5 0 0 0-5 0v11.26a4.5 4.5 0 1 0 5 0z"/></svg>',
        '<svg width="44" height="44" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="2.2"><circle cx="12" cy="8" r="7"/><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"/></svg>',
    ]
    feat_cards = "".join(f"""
    <div class="glass-panel" style="padding:38px 42px;display:flex;gap:26px;align-items:flex-start;">
      <div style="width:82px;height:82px;flex-shrink:0;border-radius:20px;background:rgba(30,136,255,0.22);border:1px solid rgba(56,189,248,0.5);display:flex;align-items:center;justify-content:center;">{ic}</div>
      <div>
        <div style="font-size:34px;font-weight:800;margin-bottom:10px;">{esc(ft)}</div>
        <div style="font-size:25px;color:#CBD5E1;line-height:1.38;">{esc(fd)}</div>
      </div>
    </div>""" for (ft, fd), ic in zip(theme["features"], feat_icons))

    img2 = f"""
    <div style="position:relative;width:2000px;height:2000px;overflow:hidden;">
      <img src="{BG_PEDESTAL}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;">
      <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(5,8,15,0.92) 0%,rgba(7,20,38,0.62) 48%,rgba(5,8,15,0.96) 100%);"></div>
      <div style="position:absolute;top:0;left:0;right:0;height:10px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8);"></div>
      <div style="position:absolute;top:76px;left:96px;right:96px;display:flex;justify-content:space-between;align-items:center;">
        <div style="max-width:1420px;">
          <div class="kicker" style="margin-bottom:14px;">{esc(cat)} · {esc(volt)} {esc(cap_s)}</div>
          <h1 style="font-size:74px;font-weight:900;letter-spacing:-0.02em;line-height:1.05;text-transform:uppercase;">{esc(short_name)} <span style="color:#38BDF8;">KEY FEATURES</span></h1>
        </div>
        <div class="logo-pill"><img src="{LOGO_FULL}" style="height:48px;"></div>
      </div>
      <div style="position:absolute;top:315px;left:0;right:0;height:770px;display:flex;align-items:center;justify-content:center;">
        <div class="floor-shadow" style="width:900px;height:105px;bottom:24px;"></div>
        <img src="{prod_uri}" style="position:relative;z-index:2;max-height:700px;max-width:1280px;object-fit:contain;filter:drop-shadow(0 38px 60px rgba(0,0,0,0.92));">
      </div>
      <div style="position:absolute;left:96px;right:96px;bottom:86px;display:grid;grid-template-columns:1fr 1fr;gap:34px;">{feat_cards}</div>
    </div>"""
    jobs.append((f"GOODWIN_{tag}_02_KEY_FEATURES", img2, 2000, 2000, html_dir, [sku_list_dir/f"GOODWIN_{tag}_02_KEY_FEATURES.jpg", exp_list_dir/f"GOODWIN_{tag}_02_KEY_FEATURES.jpg", pend_dir/f"GOODWIN_{tag}_02_KEY_FEATURES.jpg"], 92))

    # --- LISTING IMAGE 03: TECHNICAL SPECIFICATIONS ---
    spec_rows = [
        ("MODEL NUMBER", name),
        ("CATEGORY", cat),
        ("NOMINAL VOLTAGE", volt),
        ("RATED CAPACITY", cap),
        ("TECHNOLOGY", tech),
        ("DIMENSIONS (L × W × H)", dims),
        ("TOTAL FILLED WEIGHT", wt),
        ("TERMINAL LAYOUT", term),
        ("WARRANTY COVERAGE", f"{warr} (*T&C Apply)"),
    ]
    spec_html = "".join(f"""
    <div style="display:flex;justify-content:space-between;align-items:center;padding:24px 36px;border-bottom:1px solid rgba(203,213,225,0.16);">
      <div style="font-size:23px;font-weight:700;letter-spacing:0.12em;color:#94A3B8;">{k}</div>
      <div style="font-size:30px;font-weight:800;color:#FFFFFF;text-align:right;max-width:65%;">{esc(v)}</div>
    </div>""" for k, v in spec_rows)

    img3 = f"""
    <div style="position:relative;width:2000px;height:2000px;background:linear-gradient(145deg,#05080F 0%,#071426 55%,#0F3D91 130%);padding:86px 96px;display:flex;flex-direction:column;justify-content:space-between;">
      <div style="position:absolute;top:0;left:0;right:0;height:10px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8);"></div>
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <div>
          <div class="kicker" style="margin-bottom:14px;">VERIFIED TECHNICAL MATRIX</div>
          <h1 style="font-size:82px;font-weight:900;letter-spacing:-0.02em;text-transform:uppercase;">TECHNICAL <span style="color:#38BDF8;">SPECIFICATIONS</span></h1>
        </div>
        <div class="logo-pill"><img src="{LOGO_FULL}" style="height:48px;"></div>
      </div>
      <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:24px;margin:24px 0;">
        <div class="glass-panel" style="padding:28px;text-align:center;border-top:4px solid #38BDF8;"><div style="font-size:62px;font-weight:900;">{esc(volt)}</div><div style="font-size:21px;font-weight:700;color:#38BDF8;letter-spacing:0.14em;margin-top:6px;">VOLTAGE</div></div>
        <div class="glass-panel" style="padding:28px;text-align:center;border-top:4px solid #38BDF8;"><div style="font-size:62px;font-weight:900;">{esc(cap_s)}</div><div style="font-size:21px;font-weight:700;color:#38BDF8;letter-spacing:0.14em;margin-top:6px;">CAPACITY</div></div>
        <div class="glass-panel" style="padding:28px;text-align:center;border-top:4px solid #38BDF8;"><div style="font-size:56px;font-weight:900;">{esc(wt)}</div><div style="font-size:21px;font-weight:700;color:#38BDF8;letter-spacing:0.14em;margin-top:6px;">FILLED WEIGHT</div></div>
        <div class="glass-panel" style="padding:28px;text-align:center;border-top:4px solid #38BDF8;"><div style="font-size:62px;font-weight:900;">{esc(warr_s)}</div><div style="font-size:21px;font-weight:700;color:#38BDF8;letter-spacing:0.14em;margin-top:6px;">WARRANTY</div></div>
      </div>
      <div style="display:grid;grid-template-columns:0.75fr 1.25fr;gap:46px;align-items:center;flex:1;">
        <div class="glass-panel" style="height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:42px;position:relative;">
          <div class="floor-shadow" style="width:500px;height:64px;bottom:145px;"></div>
          <img src="{prod_uri}" style="position:relative;z-index:2;max-width:96%;max-height:700px;object-fit:contain;filter:drop-shadow(0 28px 46px rgba(0,0,0,0.88));">
          <div style="margin-top:32px;font-size:28px;font-weight:800;letter-spacing:0.06em;color:#38BDF8;text-align:center;">{esc(short_name)}</div>
          <div style="font-size:22px;color:#CBD5E1;margin-top:6px;text-align:center;">{esc(tech)}</div>
        </div>
        <div class="glass-panel" style="overflow:hidden;padding:8px 0;">{spec_html}</div>
      </div>
    </div>"""
    jobs.append((f"GOODWIN_{tag}_03_TECH_SPECS", img3, 2000, 2000, html_dir, [sku_list_dir/f"GOODWIN_{tag}_03_TECH_SPECS.jpg", exp_list_dir/f"GOODWIN_{tag}_03_TECH_SPECS.jpg", pend_dir/f"GOODWIN_{tag}_03_TECH_SPECS.jpg"], 92))

    # --- LISTING IMAGE 04: APPLICATION & COMPATIBILITY ---
    apps_cards = "".join(f"""
    <div class="glass-panel" style="padding:36px 40px;display:flex;align-items:center;gap:24px;border-left:5px solid #38BDF8;">
      <div style="width:64px;height:64px;border-radius:16px;background:rgba(30,136,255,0.25);border:1px solid rgba(56,189,248,0.5);display:flex;align-items:center;justify-content:center;font-size:28px;font-weight:900;color:#38BDF8;">{i+1:02d}</div>
      <div>
        <div style="font-size:34px;font-weight:900;color:#FFFFFF;">{esc(app)}</div>
        <div style="font-size:23px;color:#CBD5E1;margin-top:6px;">Verified recommended application for {esc(short_name)} ({esc(volt)} {esc(cap_s)}).</div>
      </div>
    </div>""" for i, app in enumerate(theme["apps"][:4]))

    img4 = f"""
    <div style="position:relative;width:2000px;height:2000px;overflow:hidden;background:#05080F;">
      <div style="position:relative;width:2000px;height:980px;overflow:hidden;">
        <img src="{theme['app_bg']}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 45%;">
        <div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(5,8,15,0.94) 0%,rgba(7,20,38,0.72) 48%,rgba(5,8,15,0.18) 100%),linear-gradient(180deg,rgba(5,8,15,0.45) 0%,transparent 35%,rgba(5,8,15,1) 100%);"></div>
        <div style="position:absolute;top:0;left:0;right:0;height:10px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8);"></div>
        <div style="position:absolute;top:72px;left:96px;max-width:1040px;">
          <div style="margin-bottom:28px;"><div class="logo-pill"><img src="{LOGO_FULL}" style="height:44px;"></div></div>
          <div class="kicker" style="margin-bottom:18px;">VERIFIED APPLICATION</div>
          <h1 style="font-size:82px;font-weight:900;line-height:1.02;letter-spacing:-0.02em;text-transform:uppercase;">{theme['headline_app']}</h1>
          <p style="margin-top:22px;font-size:30px;color:#E2E8F0;line-height:1.4;max-width:860px;">{esc(theme['summary'])}</p>
        </div>
        <div style="position:absolute;left:96px;bottom:34px;display:flex;align-items:center;gap:28px;background:rgba(7,20,38,0.88);border:1px solid rgba(56,189,248,0.45);border-radius:20px;padding:18px 30px;">
          <img src="{prod_uri}" style="height:145px;max-width:220px;object-fit:contain;">
          <div>
            <div style="font-size:20px;font-weight:800;color:#38BDF8;letter-spacing:0.14em;">MATCHED BATTERY</div>
            <div style="font-size:32px;font-weight:900;">{esc(short_name)}</div>
            <div style="font-size:22px;color:#CBD5E1;">{esc(volt)} · {esc(cap_s)} · {esc(dims)}</div>
          </div>
        </div>
      </div>
      <div style="padding:36px 96px 64px;height:1020px;display:flex;flex-direction:column;justify-content:space-between;">
        <div style="font-size:32px;font-weight:800;letter-spacing:0.1em;text-transform:uppercase;margin-bottom:18px;">RECOMMENDED APPLICATIONS <span style="color:#38BDF8;font-size:23px;margin-left:14px;">(VERIFIED FITMENT)</span></div>
        <div style="display:flex;flex-direction:column;gap:24px;flex:1;justify-content:center;">{apps_cards}</div>
        <div style="font-size:22px;color:#94A3B8;margin-top:18px;">*Please verify physical dimensions ({esc(dims)}), terminal layout ({esc(term)}), and your equipment manual before ordering.</div>
      </div>
    </div>"""
    jobs.append((f"GOODWIN_{tag}_04_APPLICATION", img4, 2000, 2000, html_dir, [sku_list_dir/f"GOODWIN_{tag}_04_APPLICATION.jpg", exp_list_dir/f"GOODWIN_{tag}_04_APPLICATION.jpg", pend_dir/f"GOODWIN_{tag}_04_APPLICATION.jpg"], 92))

    # --- LISTING IMAGE 05: BUILD & PHYSICAL DESIGN ---
    bc = theme["build_cards"]
    bc_html = "".join(f"""
    <div class="glass-panel" style="padding:36px 38px;border-top:4px solid #38BDF8;">
      <div style="font-size:21px;font-weight:800;color:#38BDF8;letter-spacing:0.14em;">{esc(t1)}</div>
      <div style="font-size:32px;font-weight:800;margin-top:8px;">{esc(t2)}</div>
      <div style="font-size:23px;color:#CBD5E1;margin-top:10px;line-height:1.38;">{esc(t3)}</div>
    </div>""" for t1, t2, t3 in bc)

    img5 = f"""
    <div style="position:relative;width:2000px;height:2000px;background:linear-gradient(155deg,#05080F 0%,#071426 55%,#0B1F3A 100%);overflow:hidden;">
      <div style="position:absolute;top:0;left:0;right:0;height:10px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8);"></div>
      <div style="position:absolute;top:76px;left:96px;right:96px;display:flex;justify-content:space-between;align-items:center;">
        <div>
          <div class="kicker" style="margin-bottom:14px;">PHYSICAL ARCHITECTURE</div>
          <h1 style="font-size:84px;font-weight:900;letter-spacing:-0.02em;text-transform:uppercase;">PRECISION <span style="color:#38BDF8;">BUILD &amp; DESIGN</span></h1>
        </div>
        <div class="logo-pill"><img src="{LOGO_FULL}" style="height:48px;"></div>
      </div>
      <div style="position:absolute;top:350px;left:0;right:0;height:1040px;display:flex;align-items:center;justify-content:center;">
        <div style="position:absolute;width:1080px;height:1080px;border-radius:50%;background:radial-gradient(circle,rgba(30,136,255,0.2) 0%,rgba(7,20,38,0) 68%);"></div>
        <div class="floor-shadow" style="width:900px;height:110px;bottom:110px;"></div>
        <img src="{prod_uri}" style="position:relative;z-index:2;max-height:760px;max-width:1280px;object-fit:contain;filter:drop-shadow(0 38px 65px rgba(0,0,0,0.92));">
      </div>
      <div style="position:absolute;top:370px;left:82px;width:430px;padding:26px 28px;z-index:6;border-left:5px solid #38BDF8;" class="glass-panel">
        <div style="font-size:19px;font-weight:800;color:#38BDF8;letter-spacing:0.12em;">TERMINAL SPEC</div>
        <div style="font-size:29px;font-weight:800;margin-top:6px;">{esc(term)}</div>
        <div style="font-size:21px;color:#CBD5E1;margin-top:8px;">Precision terminal layout engineered for clean, secure connection.</div>
      </div>
      <div style="position:absolute;top:370px;right:82px;width:430px;padding:26px 28px;z-index:6;border-right:5px solid #38BDF8;text-align:right;" class="glass-panel">
        <div style="font-size:19px;font-weight:800;color:#38BDF8;letter-spacing:0.12em;">TECHNOLOGY</div>
        <div style="font-size:29px;font-weight:800;margin-top:6px;">{esc(tech)}</div>
        <div style="font-size:21px;color:#CBD5E1;margin-top:8px;">Factory-sealed authentic Goodwin build weighing {esc(wt)}.</div>
      </div>
      <div style="position:absolute;left:96px;right:96px;bottom:84px;display:grid;grid-template-columns:1fr 1fr 1fr;gap:30px;z-index:6;">{bc_html}</div>
    </div>"""
    jobs.append((f"GOODWIN_{tag}_05_BUILD_DESIGN", img5, 2000, 2000, html_dir, [sku_list_dir/f"GOODWIN_{tag}_05_BUILD_DESIGN.jpg", exp_list_dir/f"GOODWIN_{tag}_05_BUILD_DESIGN.jpg", pend_dir/f"GOODWIN_{tag}_05_BUILD_DESIGN.jpg"], 92))

    # --- LISTING IMAGE 06: BENEFITS & USAGE ---
    ben_html = "".join(f"""
    <div class="glass-panel" style="padding:38px 42px;display:flex;gap:28px;align-items:center;">
      <div style="font-size:52px;font-weight:900;color:#38BDF8;min-width:84px;">{i+1:02d}</div>
      <div>
        <div style="font-size:32px;font-weight:900;letter-spacing:0.02em;margin-bottom:8px;">{esc(ft)}</div>
        <div style="font-size:25px;color:#CBD5E1;line-height:1.38;">{esc(fd)}</div>
      </div>
    </div>""" for i, (ft, fd) in enumerate(theme["features"]))

    img6 = f"""
    <div style="position:relative;width:2000px;height:2000px;overflow:hidden;background:#05080F;">
      <img src="{BG_HIGHWAY}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0.4;">
      <div style="position:absolute;inset:0;background:linear-gradient(135deg,rgba(5,8,15,0.95) 0%,rgba(7,20,38,0.88) 55%,rgba(15,61,145,0.72) 100%);"></div>
      <div style="position:absolute;top:0;left:0;right:0;height:10px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8);"></div>
      <div style="position:relative;z-index:2;padding:86px 96px;height:100%;display:flex;flex-direction:column;justify-content:space-between;">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <div>
            <div class="kicker" style="margin-bottom:14px;">{esc(theme['usage_kicker'])}</div>
            <h1 style="font-size:82px;font-weight:900;line-height:1.02;letter-spacing:-0.02em;text-transform:uppercase;">EVERYDAY <span style="color:#38BDF8;">BENEFITS</span></h1>
          </div>
          <div class="logo-pill"><img src="{LOGO_FULL}" style="height:48px;"></div>
        </div>
        <div style="display:grid;grid-template-columns:1.15fr 0.85fr;gap:52px;align-items:center;flex:1;margin-top:44px;">
          <div style="display:flex;flex-direction:column;gap:26px;">{ben_html}</div>
          <div class="glass-panel" style="height:100%;padding:46px 38px;display:flex;flex-direction:column;align-items:center;justify-content:space-between;text-align:center;">
            <div style="font-size:22px;font-weight:800;letter-spacing:0.16em;color:#38BDF8;text-transform:uppercase;">{esc(volt)} · {esc(cap_s)} · {esc(tech)}</div>
            <div style="position:relative;width:100%;height:740px;display:flex;align-items:center;justify-content:center;">
              <div class="floor-shadow" style="width:500px;height:68px;bottom:68px;"></div>
              <img src="{prod_uri}" style="position:relative;z-index:2;max-width:94%;max-height:660px;object-fit:contain;filter:drop-shadow(0 32px 52px rgba(0,0,0,0.92));">
            </div>
            <div>
              <div style="font-size:38px;font-weight:900;">{esc(short_name)}</div>
              <div style="font-size:24px;color:#CBD5E1;margin-top:8px;">Your Trusted Power Source.</div>
            </div>
          </div>
        </div>
      </div>
    </div>"""
    jobs.append((f"GOODWIN_{tag}_06_BENEFITS_USAGE", img6, 2000, 2000, html_dir, [sku_list_dir/f"GOODWIN_{tag}_06_BENEFITS_USAGE.jpg", exp_list_dir/f"GOODWIN_{tag}_06_BENEFITS_USAGE.jpg", pend_dir/f"GOODWIN_{tag}_06_BENEFITS_USAGE.jpg"], 92))

    # --- LISTING IMAGE 07: PRECISION PRODUCT DIMENSIONS (v1.1 NON-OVERLAPPING BLUEPRINT) ---
    img7 = f"""
    <div style="position:relative;width:2000px;height:2000px;background:linear-gradient(180deg,#FFFFFF 0%,#F1F5F9 100%);color:#071426;padding:86px 96px;display:flex;flex-direction:column;justify-content:space-between;">
      <div style="position:absolute;top:0;left:0;right:0;height:12px;background:linear-gradient(90deg,#071426,#0F3D91,#1E88FF);"></div>
      <div style="position:absolute;inset:0;background-image:linear-gradient(rgba(15,61,145,0.05) 1px,transparent 1px),linear-gradient(90deg,rgba(15,61,145,0.05) 1px,transparent 1px);background-size:64px 64px;pointer-events:none;"></div>
      <div style="position:relative;z-index:2;display:flex;justify-content:space-between;align-items:center;">
        <div>
          <div style="font-size:23px;font-weight:800;letter-spacing:0.2em;color:#0F3D91;text-transform:uppercase;margin-bottom:14px;">EXACT FITMENT CHECK · {esc(short_name)}</div>
          <h1 style="font-size:84px;font-weight:900;letter-spacing:-0.02em;color:#071426;text-transform:uppercase;">PRODUCT <span style="color:#0F3D91;">DIMENSIONS</span></h1>
        </div>
        <img src="{LOGO_FULL}" style="height:64px;">
      </div>
      <div style="position:relative;z-index:2;height:1320px;width:1808px;display:flex;align-items:center;justify-content:center;">
        <img src="{prod_uri}" style="max-height:740px;max-width:960px;object-fit:contain;margin-bottom:40px;filter:drop-shadow(0 28px 42px rgba(7,20,38,0.22));">
        <svg width="1808" height="1320" viewBox="0 0 1808 1320" style="position:absolute;inset:0;pointer-events:none;">
          <rect x="644" y="108" width="520" height="66" rx="14" fill="#0F3D91"/>
          <text x="904" y="151" fill="#FFFFFF" font-size="26" font-weight="800" text-anchor="middle">TERMINAL: {esc(term)}</text>

          <line x1="428" y1="1125" x2="1380" y2="1125" stroke="#0F3D91" stroke-width="5"/>
          <line x1="428" y1="1080" x2="428" y2="1165" stroke="#0F3D91" stroke-width="4"/>
          <line x1="1380" y1="1080" x2="1380" y2="1165" stroke="#0F3D91" stroke-width="4"/>
          <rect x="724" y="1088" width="360" height="74" rx="14" fill="#071426"/>
          <text x="904" y="1136" fill="#FFFFFF" font-size="34" font-weight="800" text-anchor="middle">LENGTH: {esc(L)} mm</text>

          <line x1="1540" y1="275" x2="1540" y2="1020" stroke="#0F3D91" stroke-width="5"/>
          <line x1="1495" y1="275" x2="1585" y2="275" stroke="#0F3D91" stroke-width="4"/>
          <line x1="1495" y1="1020" x2="1585" y2="1020" stroke="#0F3D91" stroke-width="4"/>
          <rect x="1395" y="600" width="290" height="92" rx="14" fill="#071426"/>
          <text x="1540" y="638" fill="#38BDF8" font-size="22" font-weight="800" text-anchor="middle">HEIGHT</text>
          <text x="1540" y="676" fill="#FFFFFF" font-size="38" font-weight="900" text-anchor="middle">{esc(H)} mm</text>
        </svg>
      </div>
      <div style="position:relative;z-index:2;display:grid;grid-template-columns:repeat(4,1fr);gap:26px;">
        <div style="background:#071426;color:#FFFFFF;border-radius:20px;padding:32px;text-align:center;"><div style="font-size:21px;font-weight:700;letter-spacing:0.14em;color:#38BDF8;">LENGTH</div><div style="font-size:50px;font-weight:900;margin-top:8px;">{esc(L)} mm</div></div>
        <div style="background:#071426;color:#FFFFFF;border-radius:20px;padding:32px;text-align:center;"><div style="font-size:21px;font-weight:700;letter-spacing:0.14em;color:#38BDF8;">WIDTH (DEPTH)</div><div style="font-size:50px;font-weight:900;margin-top:8px;">{esc(W)} mm</div></div>
        <div style="background:#071426;color:#FFFFFF;border-radius:20px;padding:32px;text-align:center;"><div style="font-size:21px;font-weight:700;letter-spacing:0.14em;color:#38BDF8;">HEIGHT</div><div style="font-size:50px;font-weight:900;margin-top:8px;">{esc(H)} mm</div></div>
        <div style="background:#0F3D91;color:#FFFFFF;border-radius:20px;padding:32px;text-align:center;"><div style="font-size:21px;font-weight:700;letter-spacing:0.14em;color:#CBD5E1;">FILLED WEIGHT</div><div style="font-size:50px;font-weight:900;margin-top:8px;">{esc(wt)}</div></div>
      </div>
    </div>"""
    jobs.append((f"GOODWIN_{tag}_07_DIMENSIONS", img7, 2000, 2000, html_dir, [sku_list_dir/f"GOODWIN_{tag}_07_DIMENSIONS.jpg", exp_list_dir/f"GOODWIN_{tag}_07_DIMENSIONS.jpg", pend_dir/f"GOODWIN_{tag}_07_DIMENSIONS.jpg"], 92))

    # --- LISTING IMAGE 08: BRAND STORY ---
    img8 = f"""
    <div style="position:relative;width:2000px;height:2000px;overflow:hidden;background:#05080F;">
      <img src="{BG_HERO}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;">
      <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(5,8,15,0.92) 0%,rgba(7,20,38,0.82) 55%,rgba(5,8,15,0.96) 100%);"></div>
      <div style="position:absolute;top:0;left:0;right:0;height:10px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8);"></div>
      <div style="position:relative;z-index:2;padding:96px;height:100%;display:flex;flex-direction:column;justify-content:space-between;">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <div class="logo-pill" style="padding:14px 28px;"><img src="{LOGO_FULL}" style="height:56px;"></div>
          <div class="kicker">POWER THAT NEVER STOPS</div>
        </div>
        <div style="margin:24px 0;">
          <h1 style="font-size:100px;font-weight:900;line-height:1.0;letter-spacing:-0.025em;text-transform:uppercase;">YOUR TRUSTED<br><span style="color:#38BDF8;">POWER SOURCE.</span></h1>
          <p style="margin-top:34px;font-size:35px;line-height:1.45;color:#E2E8F0;max-width:1550px;">Goodwin Batteries engineers dependable power storage across India—covering two-wheeler VRLA, tall tubular home inverters, SMF backup, Gold Series, and Lithium solutions.</p>
        </div>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:36px;height:680px;">
          <div style="position:relative;border-radius:24px;overflow:hidden;border:1px solid rgba(203,213,225,0.28);">
            <img src="{GAL_INDUSTRIAL}" style="width:100%;height:100%;object-fit:cover;">
            <div style="position:absolute;inset:0;background:linear-gradient(180deg,transparent 45%,rgba(5,8,15,0.92) 100%);"></div>
            <div style="position:absolute;left:34px;bottom:30px;right:34px;"><div style="font-size:20px;font-weight:800;color:#38BDF8;letter-spacing:0.14em;">QUALITY LAB</div><div style="font-size:31px;font-weight:800;margin-top:6px;">Optical Emission Spectrometer Lead Verification</div></div>
          </div>
          <div style="position:relative;border-radius:24px;overflow:hidden;border:1px solid rgba(203,213,225,0.28);">
            <img src="{theme['story_bg2']}" style="width:100%;height:100%;object-fit:cover;">
            <div style="position:absolute;inset:0;background:linear-gradient(180deg,transparent 45%,rgba(5,8,15,0.92) 100%);"></div>
            <div style="position:absolute;left:34px;bottom:30px;right:34px;"><div style="font-size:20px;font-weight:800;color:#38BDF8;letter-spacing:0.14em;">PROVEN IN INDIA</div><div style="font-size:31px;font-weight:800;margin-top:6px;">Built for Everyday Reliability Across India</div></div>
          </div>
        </div>
        <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:28px;">
          <div class="glass-panel" style="padding:32px;text-align:center;"><div style="font-size:30px;font-weight:900;color:#38BDF8;">MAKE IN INDIA</div><div style="font-size:23px;color:#CBD5E1;margin-top:8px;">Purpose-built for Indian conditions</div></div>
          <div class="glass-panel" style="padding:32px;text-align:center;"><div style="font-size:30px;font-weight:900;color:#38BDF8;">FACTORY SEALED</div><div style="font-size:23px;color:#CBD5E1;margin-top:8px;">Quality-inspected genuine units</div></div>
          <div class="glass-panel" style="padding:32px;text-align:center;"><div style="font-size:30px;font-weight:900;color:#38BDF8;">E-WARRANTY</div><div style="font-size:23px;color:#CBD5E1;margin-top:8px;">Digital serial verification support</div></div>
        </div>
      </div>
    </div>"""
    jobs.append((f"GOODWIN_{tag}_08_BRAND_STORY", img8, 2000, 2000, html_dir, [sku_list_dir/f"GOODWIN_{tag}_08_BRAND_STORY.jpg", exp_list_dir/f"GOODWIN_{tag}_08_BRAND_STORY.jpg", pend_dir/f"GOODWIN_{tag}_08_BRAND_STORY.jpg"], 92))

    # --- LISTING IMAGE 09: CUSTOMER CONFIDENCE & CARE ---
    img9 = f"""
    <div style="position:relative;width:2000px;height:2000px;background:linear-gradient(155deg,#05080F 0%,#071426 55%,#0F3D91 135%);padding:86px 96px;display:flex;flex-direction:column;justify-content:space-between;">
      <div style="position:absolute;top:0;left:0;right:0;height:10px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8);"></div>
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <div>
          <div class="kicker" style="margin-bottom:14px;">BUY WITH CONFIDENCE</div>
          <h1 style="font-size:82px;font-weight:900;letter-spacing:-0.02em;text-transform:uppercase;">WARRANTY &amp; <span style="color:#38BDF8;">CARE GUIDE</span></h1>
        </div>
        <div class="logo-pill"><img src="{LOGO_FULL}" style="height:48px;"></div>
      </div>
      <div class="glass-panel" style="padding:44px 52px;display:grid;grid-template-columns:360px 1fr;gap:48px;align-items:center;">
        <img src="{prod_uri}" style="max-width:340px;max-height:340px;object-fit:contain;margin:0 auto;filter:drop-shadow(0 20px 32px rgba(0,0,0,0.85));">
        <div>
          <div style="font-size:22px;font-weight:800;letter-spacing:0.16em;color:#38BDF8;text-transform:uppercase;">{esc(short_name)} · {esc(volt)} {esc(cap_s)}</div>
          <h2 style="font-size:54px;font-weight:900;margin-top:10px;">{esc(warr)}* Warranty Coverage</h2>
          <p style="font-size:27px;color:#CBD5E1;line-height:1.42;margin-top:14px;">Delivered factory-sealed and genuine. Keep your purchase invoice and register your battery serial number for smooth warranty support (*terms &amp; conditions apply).</p>
        </div>
      </div>
      <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:30px;">
        <div class="glass-panel" style="padding:42px 38px;border-top:5px solid #38BDF8;"><div style="font-size:52px;font-weight:900;color:#38BDF8;">01</div><div style="font-size:33px;font-weight:800;margin:14px 0 12px;">Verify Fitment</div><div style="font-size:24px;color:#CBD5E1;line-height:1.42;">{esc(theme['care_step1'])}</div></div>
        <div class="glass-panel" style="padding:42px 38px;border-top:5px solid #38BDF8;"><div style="font-size:52px;font-weight:900;color:#38BDF8;">02</div><div style="font-size:33px;font-weight:800;margin:14px 0 12px;">Connect Positive (+) First</div><div style="font-size:24px;color:#CBD5E1;line-height:1.42;">Always connect Positive (+) terminal first, then Negative (-), and ensure clamps are tightened cleanly.</div></div>
        <div class="glass-panel" style="padding:42px 38px;border-top:5px solid #38BDF8;"><div style="font-size:52px;font-weight:900;color:#38BDF8;">03</div><div style="font-size:33px;font-weight:800;margin:14px 0 12px;">Register &amp; Recycle</div><div style="font-size:24px;color:#CBD5E1;line-height:1.42;">Activate digital e-warranty within 14 days of purchase and return spent batteries to authorized recyclers.</div></div>
      </div>
      <div style="display:flex;justify-content:space-between;align-items:center;border-top:1px solid rgba(203,213,225,0.2);padding-top:28px;">
        <div style="font-size:26px;font-weight:700;">GOODWIN BATTERIES · <span style="color:#38BDF8;">YOUR TRUSTED POWER SOURCE.</span></div>
        <div style="font-size:22px;color:#94A3B8;">Professional installation recommended if unsure.</div>
      </div>
    </div>"""
    jobs.append((f"GOODWIN_{tag}_09_CUSTOMER_CONFIDENCE", img9, 2000, 2000, html_dir, [sku_list_dir/f"GOODWIN_{tag}_09_CUSTOMER_CONFIDENCE.jpg", exp_list_dir/f"GOODWIN_{tag}_09_CUSTOMER_CONFIDENCE.jpg", pend_dir/f"GOODWIN_{tag}_09_CUSTOMER_CONFIDENCE.jpg"], 92))

    # ==========================================================================
    # A+ CONTENT (7 MODULES: 1464x625 & 1464x600)
    # ==========================================================================
    ap1 = f"""
    <div style="position:relative;width:1464px;height:625px;overflow:hidden;">
      <img src="{BG_HIGHWAY}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;">
      <div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(5,8,15,0.95) 0%,rgba(7,20,38,0.84) 50%,rgba(7,20,38,0.3) 100%);"></div>
      <div style="position:absolute;top:0;left:0;right:0;height:6px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8);"></div>
      <div style="position:absolute;left:76px;top:84px;width:680px;">
        <div style="margin-bottom:24px;"><div class="logo-pill" style="padding:8px 18px;"><img src="{LOGO_FULL}" style="height:40px;"></div></div>
        <div class="kicker" style="font-size:16px;margin-bottom:16px;">FROM THE BRAND</div>
        <h1 style="font-size:62px;font-weight:900;line-height:1.02;letter-spacing:-0.02em;text-transform:uppercase;">POWER THAT<br><span style="color:#38BDF8;">NEVER STOPS.</span></h1>
        <p style="margin-top:20px;font-size:23px;line-height:1.42;color:#E2E8F0;">Dependable two-wheeler, tall tubular inverter, SMF, Gold Series, and Lithium power solutions engineered for India.</p>
      </div>
      <div style="position:absolute;right:72px;bottom:36px;height:480px;display:flex;align-items:flex-end;">
        <div class="floor-shadow" style="width:440px;height:56px;bottom:10px;left:20px;"></div>
        <img src="{prod_uri}" style="position:relative;z-index:2;max-height:420px;max-width:520px;object-fit:contain;filter:drop-shadow(0 24px 40px rgba(0,0,0,0.9));">
      </div>
    </div>"""

    ap2 = f"""
    <div style="position:relative;width:1464px;height:600px;overflow:hidden;">
      <img src="{BG_HERO}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 60%;">
      <div style="position:absolute;inset:0;background:linear-gradient(95deg,rgba(5,8,15,0.95) 0%,rgba(7,20,38,0.78) 48%,rgba(5,8,15,0.35) 100%);"></div>
      <div style="position:absolute;top:0;left:0;right:0;height:6px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8);"></div>
      <div style="position:absolute;left:76px;top:76px;width:720px;">
        <div class="kicker" style="font-size:16px;margin-bottom:16px;">{esc(cat)} · {esc(short_name)}</div>
        <h1 style="font-size:62px;font-weight:900;line-height:1.03;letter-spacing:-0.02em;text-transform:uppercase;">{theme['hero_hook']}</h1>
        <p style="margin-top:20px;font-size:22px;line-height:1.42;color:#E2E8F0;">{esc(theme['summary'])}</p>
        <div style="display:flex;gap:14px;margin-top:26px;flex-wrap:wrap;">
          <span style="background:rgba(15,61,145,0.55);border:1px solid rgba(56,189,248,0.5);border-radius:999px;padding:9px 20px;font-size:17px;font-weight:700;">{esc(volt)} · {esc(cap_s)}</span>
          <span style="background:rgba(15,61,145,0.55);border:1px solid rgba(56,189,248,0.5);border-radius:999px;padding:9px 20px;font-size:17px;font-weight:700;">{esc(dims)}</span>
          <span style="background:rgba(15,61,145,0.55);border:1px solid rgba(56,189,248,0.5);border-radius:999px;padding:9px 20px;font-size:17px;font-weight:700;">{esc(warr)}* Warranty</span>
        </div>
      </div>
      <div style="position:absolute;right:78px;bottom:28px;height:520px;display:flex;align-items:flex-end;">
        <div class="floor-shadow" style="width:480px;height:60px;bottom:14px;left:10px;"></div>
        <img src="{prod_uri}" style="position:relative;z-index:2;max-height:460px;max-width:540px;object-fit:contain;filter:drop-shadow(0 28px 46px rgba(0,0,0,0.94));">
      </div>
    </div>"""

    ap3_cards = "".join(f"""
    <div class="glass-panel" style="padding:28px 24px;border-top:4px solid #38BDF8;display:flex;flex-direction:column;justify-content:space-between;">
      <div>
        <div style="font-size:14px;font-weight:800;letter-spacing:0.16em;color:#38BDF8;margin-bottom:10px;">FEATURE 0{i+1}</div>
        <div style="font-size:24px;font-weight:900;line-height:1.15;margin-bottom:12px;">{esc(ft)}</div>
        <div style="font-size:17px;color:#CBD5E1;line-height:1.44;">{esc(fd)}</div>
      </div>
      <div style="font-size:32px;font-weight:900;color:rgba(56,189,248,0.28);margin-top:14px;">0{i+1}</div>
    </div>""" for i, (ft, fd) in enumerate(theme["features"]))
    ap3 = f"""
    <div style="position:relative;width:1464px;height:600px;background:linear-gradient(145deg,#05080F 0%,#071426 60%,#0B1F3A 100%);padding:50px 66px;display:flex;flex-direction:column;justify-content:space-between;">
      <div style="display:flex;justify-content:space-between;align-items:flex-end;">
        <div>
          <div class="kicker" style="font-size:15px;margin-bottom:10px;">ENGINEERING HIGHLIGHTS</div>
          <h2 style="font-size:44px;font-weight:900;text-transform:uppercase;">WHY CHOOSE <span style="color:#38BDF8;">{esc(short_name)}</span></h2>
        </div>
        <div class="logo-pill" style="padding:7px 16px;"><img src="{LOGO_FULL}" style="height:34px;"></div>
      </div>
      <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:24px;height:382px;">{ap3_cards}</div>
    </div>"""

    ap4_rows = "".join(f"""
    <div style="display:flex;justify-content:space-between;padding:14px 24px;border-bottom:1px solid rgba(15,61,145,0.12);">
      <span style="font-size:16px;font-weight:700;color:#475569;letter-spacing:0.08em;">{k}</span>
      <span style="font-size:18px;font-weight:900;color:#071426;">{esc(v)}</span>
    </div>""" for k, v in [
        ("MODEL", name),
        ("VOLTAGE / CAPACITY", f"{volt} · {cap}"),
        ("TECHNOLOGY", tech),
        ("DIMENSIONS (L × W × H)", dims),
        ("TOTAL FILLED WEIGHT", wt),
        ("TERMINAL LAYOUT", term),
        ("WARRANTY COVERAGE", f"{warr} (*T&C Apply)"),
    ])
    ap4 = f"""
    <div style="position:relative;width:1464px;height:600px;background:linear-gradient(180deg,#FFFFFF 0%,#F1F5F9 100%);color:#071426;padding:48px 68px;display:grid;grid-template-columns:0.85fr 1.15fr;gap:54px;align-items:center;">
      <div style="position:absolute;top:0;left:0;right:0;height:6px;background:linear-gradient(90deg,#071426,#0F3D91,#1E88FF);"></div>
      <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;">
        <img src="{prod_uri}" style="max-height:380px;max-width:460px;object-fit:contain;filter:drop-shadow(0 18px 28px rgba(7,20,38,0.2));">
        <div style="display:flex;gap:14px;margin-top:22px;">
          <span style="background:#071426;color:#FFFFFF;padding:8px 18px;border-radius:10px;font-size:16px;font-weight:800;">L: {esc(L)} mm</span>
          <span style="background:#071426;color:#FFFFFF;padding:8px 18px;border-radius:10px;font-size:16px;font-weight:800;">W: {esc(W)} mm</span>
          <span style="background:#071426;color:#FFFFFF;padding:8px 18px;border-radius:10px;font-size:16px;font-weight:800;">H: {esc(H)} mm</span>
        </div>
      </div>
      <div>
        <div style="font-size:15px;font-weight:800;letter-spacing:0.18em;color:#0F3D91;text-transform:uppercase;margin-bottom:8px;">VERIFIED TECHNICAL MATRIX</div>
        <h2 style="font-size:44px;font-weight:900;color:#071426;margin-bottom:20px;">PRECISION SPECIFICATIONS</h2>
        <div style="background:#FFFFFF;border:1px solid rgba(15,61,145,0.16);border-radius:18px;overflow:hidden;box-shadow:0 12px 30px rgba(7,20,38,0.08);">{ap4_rows}</div>
      </div>
    </div>"""

    ap5_boxes = "".join(f"""
    <div class="glass-panel" style="padding:18px 22px;border-radius:14px;">
      <b style="color:#38BDF8;font-size:16px;text-transform:uppercase;">APPLICATION 0{i+1}</b>
      <div style="font-size:20px;font-weight:800;color:#FFFFFF;margin-top:6px;">{esc(a)}</div>
    </div>""" for i, a in enumerate(theme["apps"][:4]))
    ap5 = f"""
    <div style="position:relative;width:1464px;height:600px;overflow:hidden;">
      <img src="{theme['app_bg']}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 48%;">
      <div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(5,8,15,0.95) 0%,rgba(7,20,38,0.88) 56%,rgba(5,8,15,0.25) 100%);"></div>
      <div style="position:absolute;left:68px;top:56px;width:760px;">
        <div class="kicker" style="font-size:15px;margin-bottom:12px;">MATCHED FITMENT · {esc(short_name)}</div>
        <h2 style="font-size:46px;font-weight:900;line-height:1.05;text-transform:uppercase;">{theme['headline_app']}</h2>
        <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:26px;">{ap5_boxes}</div>
        <div style="font-size:14px;color:#94A3B8;margin-top:18px;">Verify exact dimensions ({esc(dims)}) &amp; terminal layout ({esc(term)}) before ordering.</div>
      </div>
    </div>"""

    peers = pick_comparison_peers(sku, all_skus)
    cols = len(peers)
    def clean_peer_name(pname: str) -> str:
        return re.sub(r"\s*\([^)]*\)\s*", "", pname).strip()

    comp_cards = "".join(f"""
    <div style="background:{'linear-gradient(180deg,rgba(15,61,145,0.58) 0%,rgba(7,20,38,0.96) 100%)' if p['sku_id']==sku_id else 'rgba(11,31,58,0.62)'};border:{'2px solid #38BDF8' if p['sku_id']==sku_id else '1px solid rgba(203,213,225,0.2)'};border-radius:18px;padding:18px 20px;display:flex;flex-direction:column;justify-content:space-between;">
      <div style="text-align:center;">
        <div style="display:inline-block;padding:4px 12px;border-radius:999px;font-size:12px;font-weight:800;letter-spacing:0.12em;background:{'#1E88FF' if p['sku_id']==sku_id else 'rgba(203,213,225,0.14)'};color:#FFFFFF;">{'THIS MODEL' if p['sku_id']==sku_id else esc(short_ah(p['capacity'])) + ' OPTION'}</div>
        <div style="height:118px;display:flex;align-items:center;justify-content:center;margin:10px 0;">
          <img src="{prod_uri_map[p['sku_id']]}" style="max-height:112px;max-width:88%;object-fit:contain;filter:drop-shadow(0 10px 18px rgba(0,0,0,0.8));">
        </div>
        <div style="font-size:21px;font-weight:900;color:#FFFFFF;">{esc(clean_peer_name(p['product_name']))}</div>
      </div>
      <div style="font-size:15px;margin-top:10px;border-top:1px solid rgba(203,213,225,0.18);padding-top:10px;display:flex;flex-direction:column;gap:7px;">
        <div style="display:flex;justify-content:space-between;"><span style="color:#94A3B8;">Voltage / Ah</span><b>{esc(p['voltage'])} · {esc(short_ah(p['capacity']))}</b></div>
        <div style="display:flex;justify-content:space-between;"><span style="color:#94A3B8;">L × W × H</span><b>{esc(p['dimensions_mm'])}</b></div>
        <div style="display:flex;justify-content:space-between;"><span style="color:#94A3B8;">Weight</span><b>{esc(p['filled_weight'])}</b></div>
        <div style="display:flex;justify-content:space-between;"><span style="color:#94A3B8;">Terminal</span><b>{esc(p['terminal_layout'])}</b></div>
        <div style="display:flex;justify-content:space-between;"><span style="color:#94A3B8;">Warranty</span><b style="color:#38BDF8;">{esc(p['warranty'])}*</b></div>
      </div>
    </div>""" for p in peers)

    ap6 = f"""
    <div style="position:relative;width:1464px;height:600px;background:linear-gradient(145deg,#05080F 0%,#071426 100%);padding:36px 56px;display:flex;flex-direction:column;justify-content:space-between;">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <div>
          <div class="kicker" style="font-size:14px;margin-bottom:6px;">GOODWIN {esc(cat).upper()} LINEUP</div>
          <h2 style="font-size:40px;font-weight:900;text-transform:uppercase;">COMPARE <span style="color:#38BDF8;">SPECIFICATIONS</span></h2>
        </div>
        <div style="font-size:15px;color:#94A3B8;">Verified technical matrix across Goodwin {esc(cat)} models</div>
      </div>
      <div style="display:grid;grid-template-columns:repeat({cols},1fr);gap:22px;height:445px;">{comp_cards}</div>
    </div>"""

    ap7 = f"""
    <div style="position:relative;width:1464px;height:600px;overflow:hidden;">
      <img src="{BG_HERO}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 70%;">
      <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(5,8,15,0.88) 0%,rgba(7,20,38,0.84) 60%,rgba(5,8,15,0.95) 100%);"></div>
      <div style="position:absolute;bottom:0;left:0;right:0;height:8px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8,#0F3D91);"></div>
      <div style="position:relative;z-index:2;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 120px;">
        <div class="logo-pill" style="padding:12px 26px;margin-bottom:30px;"><img src="{LOGO_FULL}" style="height:48px;"></div>
        <div class="kicker" style="font-size:16px;margin-bottom:16px;">GOODWIN BATTERIES · INDIA</div>
        <h2 style="font-size:72px;font-weight:900;letter-spacing:-0.025em;line-height:1.02;text-transform:uppercase;">YOUR TRUSTED <span style="color:#38BDF8;">POWER SOURCE.</span></h2>
        <p style="margin-top:20px;font-size:25px;color:#E2E8F0;max-width:940px;line-height:1.4;">Power That Never Stops. Explore the official Goodwin Batteries Brand Store for Two-Wheeler, Inverter, SMF, Gold &amp; Lithium solutions.</p>
      </div>
    </div>"""

    aplus_defs = [
        (f"GOODWIN_{tag}_APLUS_01_BRAND_STORY", ap1, 1464, 625),
        (f"GOODWIN_{tag}_APLUS_02_PREMIUM_BANNER", ap2, 1464, 600),
        (f"GOODWIN_{tag}_APLUS_03_FEATURE_SHOWCASE", ap3, 1464, 600),
        (f"GOODWIN_{tag}_APLUS_04_TECH_SPECS", ap4, 1464, 600),
        (f"GOODWIN_{tag}_APLUS_05_APPLICATIONS", ap5, 1464, 600),
        (f"GOODWIN_{tag}_APLUS_06_COMPARISON_CHART", ap6, 1464, 600),
        (f"GOODWIN_{tag}_APLUS_07_CLOSING_BANNER", ap7, 1464, 600),
    ]
    for ap_name, ap_body, w, h in aplus_defs:
        jobs.append((ap_name, ap_body, w, h, html_dir, [sku_aplus_dir/f"{ap_name}.jpg", exp_aplus_dir/f"{ap_name}.jpg", pend_dir/f"{ap_name}.jpg"], 91))

    return jobs

# Thread-local Chrome profile slots (6 concurrent Chrome instances)
SLOT_QUEUE = collections.deque(range(6))
SLOT_LOCK = threading.Lock()
PROGRESS = {"done": 0, "total": 0}

def render_job(job):
    name, body, width, height, html_dir, dest_paths, quality = job
    html_dir.mkdir(parents=True, exist_ok=True)
    html_file = html_dir / f"{name}.html"
    full_html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>{COMMON_CSS}
body {{ width:{width}px; height:{height}px; position:relative; background:#05080F; }}
</style></head><body>{body}</body></html>"""
    html_file.write_text(full_html)

    while True:
        with SLOT_LOCK:
            if SLOT_QUEUE:
                slot = SLOT_QUEUE.popleft()
                break
        time.sleep(0.05)

    tmp_png = Path(f"/tmp/goodwin_w{slot}_{name}.png")
    try:
        cmd = [
            CHROME, "--headless=new", "--disable-gpu",
            f"--user-data-dir=/tmp/chrome_goodwin_w{slot}",
            f"--window-size={width},{height}",
            "--force-device-scale-factor=1", "--hide-scrollbars",
            f"--screenshot={tmp_png}",
            html_file.resolve().as_uri(),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with Image.open(tmp_png) as im:
            rgb = im.convert("RGB")
            if rgb.size != (width, height):
                rgb = rgb.resize((width, height), Image.LANCZOS)
            for p in dest_paths:
                p.parent.mkdir(parents=True, exist_ok=True)
                rgb.save(p, "JPEG", quality=quality, subsampling=0, optimize=True)
    finally:
        tmp_png.unlink(missing_ok=True)
        with SLOT_LOCK:
            SLOT_QUEUE.append(slot)
            PROGRESS["done"] += 1
            if PROGRESS["done"] % 30 == 0 or PROGRESS["done"] == PROGRESS["total"]:
                print(f"PROGRESS: {PROGRESS['done']}/{PROGRESS['total']} Chrome renders completed", flush=True)

def main():
    t0 = time.time()
    db = json.loads(SKU_DB_PATH.read_text())
    skus = db["skus"]

    # 1. Clean real categories across all 30 SKUs & prepare best authentic cutout per SKU
    prod_path_map = {}
    prod_uri_map = {}
    for s in skus:
        s["category"] = classify_category(s["slug"], s.get("applications", []))
        s["creative_status"] = "EXPORTED_PENDING_REVIEW"
        best_p = pick_best_product_image(s)
        prod_path_map[s["sku_id"]] = best_p
        prod_uri_map[s["sku_id"]] = best_p.resolve().as_uri()
    SKU_DB_PATH.write_text(json.dumps(db, indent=2))

    # 2. Generate verified Spec Sheet + Pure White Main Image (Pillow, instant!) for SKU_002..SKU_030
    target_skus = [s for s in skus if s["sku_id"] != "SKU_001"]
    all_html_jobs = []
    for s in target_skus:
        sku_id = s["sku_id"]
        tag = sku_id.replace("_", "")
        # Save spec sheet
        SPEC_DIR.mkdir(parents=True, exist_ok=True)
        spec_txt = "\n".join([
            f"# Verified Specification Sheet — {sku_id} ({s['product_name']})",
            "",
            f"- **Official Source:** {s['source_url']}",
            f"- **Category:** {s['category']}",
            f"- **Technology:** {s['technology']}",
            f"- **Voltage:** {s['voltage']}",
            f"- **Rated Capacity:** {s['capacity']}",
            f"- **Dimensions (L × W × H):** {s['dimensions_mm']}",
            f"- **Total Filled Weight:** {s['filled_weight']}",
            f"- **Terminal Layout:** {s['terminal_layout']}",
            f"- **Warranty Coverage:** {s['warranty']}",
            f"- **Verified Applications:** {', '.join(s.get('applications', []))}",
            f"- **Authentic Cutout Used:** `{prod_path_map[sku_id].relative_to(ROOT)}`",
        ]) + "\n"
        (SPEC_DIR / f"{sku_id}_{s['slug']}_spec.md").write_text(spec_txt)

        # Build Pure White RGB(255,255,255) Main Image
        build_main_image(prod_path_map[sku_id], [
            ROOT / f"04_LISTING_IMAGES/{sku_id}/GOODWIN_{tag}_01_MAIN_IMAGE.jpg",
            ROOT / f"08_FINAL_EXPORTS/Listing_Images/{sku_id}/GOODWIN_{tag}_01_MAIN_IMAGE.jpg",
            ROOT / f"07_APPROVAL/Pending/{sku_id}/GOODWIN_{tag}_01_MAIN_IMAGE.jpg",
        ])

        # Queue 8 secondary listing images + 7 A+ modules = 15 Chrome renders per SKU
        all_html_jobs.extend(build_sku_html_jobs(s, skus, prod_uri_map))

    print(f"Built 29 Pure White Main Images + Spec Sheets in {time.time()-t0:.1f}s. Starting {len(all_html_jobs)} parallel Chrome renders (6 workers)...", flush=True)
    PROGRESS["total"] = len(all_html_jobs)

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        list(ex.map(render_job, all_html_jobs))

    print(f"\nALL 29 REMAINING SKUs COMPLETE! (29 Main Images + {len(all_html_jobs)} Gallery/A+ Creatives = {29 + len(all_html_jobs)} new assets in {time.time()-t0:.1f}s)")

if __name__ == "__main__":
    main()
