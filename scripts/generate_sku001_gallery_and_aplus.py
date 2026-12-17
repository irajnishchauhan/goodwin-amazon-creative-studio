#!/usr/bin/env python3
"""
GOODWIN BATTERIES — SKU_001 (GW-TZ4LB 48M) Complete 9-Image Listing Gallery (Phase 4)
+ Complete 7-Module Amazon A+ Content Suite (Phase 5)
100% Authentic Product Preservation + Zero Fabricated Claims + Editable HTML Sources.
"""
import subprocess
from pathlib import Path
from PIL import Image, ImageFilter, ImageDraw

ROOT = Path("/Users/rajnishsinghchauhan/Downloads/GCP Projects/GOODWIN-AMAZON-CREATIVE-STUDIO")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CHROME_PROFILE = "/tmp/chrome_goodwin_studio"

HTML_LISTING_DIR = ROOT / "templates/html_sources/sku_001_listing"
HTML_APLUS_DIR = ROOT / "templates/html_sources/sku_001_aplus"
SKU_DIR = ROOT / "04_LISTING_IMAGES/SKU_001"
APLUS_BRAND = ROOT / "05_A_PLUS_CONTENT/Brand_Modules"
APLUS_PROD = ROOT / "05_A_PLUS_CONTENT/Product_Modules"
APLUS_COMP = ROOT / "05_A_PLUS_CONTENT/Comparison_Charts"
EXP_LISTING = ROOT / "08_FINAL_EXPORTS/Listing_Images"
EXP_APLUS = ROOT / "08_FINAL_EXPORTS/A_Plus_Content"
PENDING_DIR = ROOT / "07_APPROVAL/Pending"

for d in (HTML_LISTING_DIR, HTML_APLUS_DIR, SKU_DIR, APLUS_BRAND, APLUS_PROD, APLUS_COMP, EXP_LISTING, EXP_APLUS, PENDING_DIR):
    d.mkdir(parents=True, exist_ok=True)

def uri(rel_path: str) -> str:
    return (ROOT / rel_path).resolve().as_uri()

# Authentic Assets
LOGO_FULL = uri("01_BRAND_IDENTITY/Logo/Goodwin_Logo_Full.png")
LOGO_MARK = uri("01_BRAND_IDENTITY/Logo/Goodwin_Logo_Mark.png")
BG_HERO = uri("templates/bg_hero_automotive_stage.jpg")
BG_PEDESTAL = uri("templates/bg_studio_pedestal_square.jpg")
BG_MOTO = uri("templates/bg_motorcycle_indian_dusk.jpg")
BG_HIGHWAY = uri("templates/bg_indian_highway_motion.jpg")
GAL_INDUSTRIAL = uri("brand-assets/authentic-gallery/industrial.jpg")
GAL_TWO_WHEELER = uri("brand-assets/authentic-gallery/two-wheelers.jpg")

TZ4_SIDE_PATH = ROOT / "02_PRODUCT_DATABASE/Product_Images/gw-tz4lb/gw-tz4lb_side_48m.png"
TZ4_FRONT_PATH = ROOT / "02_PRODUCT_DATABASE/Product_Images/gw-tz4lb/gw-tz4lb_01.png"

IMG_TZ4_SIDE = TZ4_SIDE_PATH.resolve().as_uri()
IMG_TZ4_FRONT = TZ4_FRONT_PATH.resolve().as_uri()
IMG_TZ5_FRONT = uri("02_PRODUCT_DATABASE/Product_Images/gw-tz5lb/gw-tz5lb_01.png")
IMG_XL25_SIDE = uri("02_PRODUCT_DATABASE/Product_Images/gw-xl2-5lc/gw-xl2-5lc_side_48m.png")
IMG_XL5_SIDE = uri("02_PRODUCT_DATABASE/Product_Images/gw-xl5lb/gw-xl5lb_side_48m.png")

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
  font-size: 24px; font-weight: 800; letter-spacing: 0.2em; text-transform: uppercase;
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

def render_html(name: str, html_body: str, width: int, height: int, html_dir: Path, dest_paths: list[Path], quality: int = 93):
    html_file = html_dir / f"{name}.html"
    tmp_png = Path(f"/tmp/goodwin_{name}.png")
    full_html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>{COMMON_CSS}
body {{ width:{width}px; height:{height}px; position:relative; background:#05080F; }}
</style></head><body>{html_body}</body></html>"""
    html_file.write_text(full_html)
    cmd = [
        CHROME, "--headless=new", "--disable-gpu",
        f"--user-data-dir={CHROME_PROFILE}",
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
    tmp_png.unlink(missing_ok=True)
    print(f"RENDERED {name}: {width}x{height} ({dest_paths[0].stat().st_size/1024:.0f} KB)")

# ==============================================================================
# IMAGE 1 — STRICT AMAZON MAIN IMAGE (2000 x 2000, PURE WHITE RGB 255,255,255)
# Generated directly via Pillow for 100.0% Pure White border guarantee + ~85% fill!
# ==============================================================================
def build_main_image():
    canvas = Image.new("RGBA", (2000, 2000), (255, 255, 255, 255))
    prod = Image.open(TZ4_SIDE_PATH).convert("RGBA")
    bbox = prod.getbbox()
    prod = prod.crop(bbox)
    # Target 85% of 2000px = 1700px max dimension
    scale = min(1700 / prod.width, 1680 / prod.height)
    new_w, new_h = int(prod.width * scale), int(prod.height * scale)
    prod_resized = prod.resize((new_w, new_h), Image.LANCZOS)

    # Subtle realistic studio contact shadow directly under battery base (kept well inside margins!)
    shadow = Image.new("RGBA", (2000, 2000), (0, 0, 0, 0))
    draw = ImageDraw.Draw(shadow)
    cx = 1000
    py = (2000 - new_h) // 2 - 20
    base_y = py + new_h
    draw.ellipse((cx - int(new_w * 0.44), base_y - 36, cx + int(new_w * 0.44), base_y + 42), fill=(15, 23, 42, 68))
    shadow = shadow.filter(ImageFilter.GaussianBlur(28))

    canvas = Image.alpha_composite(canvas, shadow)
    px = (2000 - new_w) // 2
    canvas.paste(prod_resized, (px, py), prod_resized)
    final_rgb = canvas.convert("RGB")
    dests = [
        SKU_DIR / "GOODWIN_SKU001_01_MAIN_IMAGE.jpg",
        EXP_LISTING / "GOODWIN_SKU001_01_MAIN_IMAGE.jpg",
        PENDING_DIR / "GOODWIN_SKU001_01_MAIN_IMAGE.jpg",
    ]
    for p in dests:
        final_rgb.save(p, "JPEG", quality=95, subsampling=0, optimize=True)
    print(f"RENDERED GOODWIN_SKU001_01_MAIN_IMAGE: 2000x2000 Pure White RGB(255,255,255) ({dests[0].stat().st_size/1024:.0f} KB)")

build_main_image()

# ==============================================================================
# IMAGE 2 — KEY PRODUCT FEATURES (2000 x 2000)
# ==============================================================================
img2_html = f"""
<div style="position:relative;width:2000px;height:2000px;overflow:hidden;">
  <img src="{BG_PEDESTAL}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;">
  <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(5,8,15,0.92) 0%,rgba(7,20,38,0.62) 48%,rgba(5,8,15,0.96) 100%);"></div>
  <div style="position:absolute;top:0;left:0;right:0;height:10px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8);"></div>

  <!-- Header -->
  <div style="position:absolute;top:76px;left:96px;right:96px;display:flex;justify-content:space-between;align-items:center;">
    <div>
      <div class="kicker" style="margin-bottom:16px;">TWO-WHEELER VRLA AGM · 12V 4Ah</div>
      <h1 style="font-size:88px;font-weight:900;letter-spacing:-0.02em;line-height:1.02;text-transform:uppercase;">GW-TZ4LB <span style="color:#38BDF8;">KEY FEATURES</span></h1>
    </div>
    <div class="logo-pill"><img src="{LOGO_FULL}" style="height:50px;"></div>
  </div>

  <!-- Center Hero Battery -->
  <div style="position:absolute;top:310px;left:0;right:0;height:780px;display:flex;align-items:center;justify-content:center;">
    <div class="floor-shadow" style="width:940px;height:110px;bottom:25px;"></div>
    <img src="{IMG_TZ4_SIDE}" style="position:relative;z-index:2;height:720px;object-fit:contain;filter:drop-shadow(0 38px 60px rgba(0,0,0,0.92));">
  </div>

  <!-- 2x2 Verified Feature Grid -->
  <div style="position:absolute;left:96px;right:96px;bottom:86px;display:grid;grid-template-columns:1fr 1fr;gap:34px;">
    <div class="glass-panel" style="padding:40px 44px;display:flex;gap:28px;align-items:flex-start;">
      <div style="width:84px;height:84px;flex-shrink:0;border-radius:20px;background:rgba(30,136,255,0.22);border:1px solid rgba(56,189,248,0.5);display:flex;align-items:center;justify-content:center;">
        <svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="2.2"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>
      </div>
      <div>
        <div style="font-size:36px;font-weight:800;margin-bottom:10px;">High Starting Power</div>
        <div style="font-size:26px;color:#CBD5E1;line-height:1.38;">Dependable self-start cranking torque for quick, consistent everyday ignition.</div>
      </div>
    </div>
    <div class="glass-panel" style="padding:40px 44px;display:flex;gap:28px;align-items:flex-start;">
      <div style="width:84px;height:84px;flex-shrink:0;border-radius:20px;background:rgba(30,136,255,0.22);border:1px solid rgba(56,189,248,0.5);display:flex;align-items:center;justify-content:center;">
        <svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="2.2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/></svg>
      </div>
      <div>
        <div style="font-size:36px;font-weight:800;margin-bottom:10px;">Sealed Maintenance-Free</div>
        <div style="font-size:26px;color:#CBD5E1;line-height:1.38;">Spill-proof VRLA AGM calcium battery—no regular water top-ups required.</div>
      </div>
    </div>
    <div class="glass-panel" style="padding:40px 44px;display:flex;gap:28px;align-items:flex-start;">
      <div style="width:84px;height:84px;flex-shrink:0;border-radius:20px;background:rgba(30,136,255,0.22);border:1px solid rgba(56,189,248,0.5);display:flex;align-items:center;justify-content:center;">
        <svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="2.2"><path d="M14 14.76V3.5a2.5 2.5 0 0 0-5 0v11.26a4.5 4.5 0 1 0 5 0z"/></svg>
      </div>
      <div>
        <div style="font-size:36px;font-weight:800;margin-bottom:10px;">Vibration &amp; Heat Resistant</div>
        <div style="font-size:26px;color:#CBD5E1;line-height:1.38;">Reinforced heavy-duty casing engineered for rough Indian roads and summers.</div>
      </div>
    </div>
    <div class="glass-panel" style="padding:40px 44px;display:flex;gap:28px;align-items:flex-start;">
      <div style="width:84px;height:84px;flex-shrink:0;border-radius:20px;background:rgba(30,136,255,0.22);border:1px solid rgba(56,189,248,0.5);display:flex;align-items:center;justify-content:center;">
        <svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="2.2"><circle cx="12" cy="8" r="7"/><polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"/></svg>
      </div>
      <div>
        <div style="font-size:36px;font-weight:800;margin-bottom:10px;">48* Months Warranty</div>
        <div style="font-size:26px;color:#CBD5E1;line-height:1.38;">Backed by Goodwin's warranty coverage (*T&amp;C apply) and serial verification.</div>
      </div>
    </div>
  </div>
</div>
"""

# ==============================================================================
# IMAGE 3 — TECHNICAL SPECIFICATIONS (2000 x 2000)
# ==============================================================================
spec_rows = [
    ("MODEL NUMBER", "GW-TZ4LB (48 Months)"),
    ("NOMINAL VOLTAGE", "12V"),
    ("RATED CAPACITY", "4Ah @ 20Hr Rate"),
    ("BATTERY TECHNOLOGY", "VRLA / AGM · Calcium-Tin Alloy"),
    ("DIMENSIONS (L × W × H)", "113 × 70 × 85 mm"),
    ("TOTAL FILLED WEIGHT", "1.45 kg"),
    ("TERMINAL POLARITY", "Right Positive (+) / Left Negative (-)"),
    ("WARRANTY COVERAGE", "48* Months (*T&C Apply)"),
]
spec_html_rows = "".join(f"""
<div style="display:flex;justify-content:space-between;align-items:center;padding:28px 38px;border-bottom:1px solid rgba(203,213,225,0.16);">
  <div style="font-size:25px;font-weight:700;letter-spacing:0.12em;color:#94A3B8;">{k}</div>
  <div style="font-size:33px;font-weight:800;color:#FFFFFF;text-align:right;">{v}</div>
</div>
""" for k, v in spec_rows)

img3_html = f"""
<div style="position:relative;width:2000px;height:2000px;background:linear-gradient(145deg,#05080F 0%,#071426 55%,#0F3D91 130%);padding:86px 96px;display:flex;flex-direction:column;justify-content:space-between;">
  <div style="position:absolute;top:0;left:0;right:0;height:10px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8);"></div>
  <div style="display:flex;justify-content:space-between;align-items:center;">
    <div>
      <div class="kicker" style="margin-bottom:16px;">VERIFIED TECHNICAL MATRIX</div>
      <h1 style="font-size:84px;font-weight:900;letter-spacing:-0.02em;text-transform:uppercase;">TECHNICAL <span style="color:#38BDF8;">SPECIFICATIONS</span></h1>
    </div>
    <div class="logo-pill"><img src="{LOGO_FULL}" style="height:48px;"></div>
  </div>

  <!-- Top KPI Pills -->
  <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:24px;margin:26px 0;">
    <div class="glass-panel" style="padding:30px;text-align:center;border-top:4px solid #38BDF8;">
      <div style="font-size:66px;font-weight:900;color:#FFFFFF;">12V</div>
      <div style="font-size:22px;font-weight:700;color:#38BDF8;letter-spacing:0.14em;margin-top:6px;">VOLTAGE</div>
    </div>
    <div class="glass-panel" style="padding:30px;text-align:center;border-top:4px solid #38BDF8;">
      <div style="font-size:66px;font-weight:900;color:#FFFFFF;">4Ah</div>
      <div style="font-size:22px;font-weight:700;color:#38BDF8;letter-spacing:0.14em;margin-top:6px;">CAPACITY</div>
    </div>
    <div class="glass-panel" style="padding:30px;text-align:center;border-top:4px solid #38BDF8;">
      <div style="font-size:66px;font-weight:900;color:#FFFFFF;">1.45<span style="font-size:36px;">kg</span></div>
      <div style="font-size:22px;font-weight:700;color:#38BDF8;letter-spacing:0.14em;margin-top:6px;">FILLED WEIGHT</div>
    </div>
    <div class="glass-panel" style="padding:30px;text-align:center;border-top:4px solid #38BDF8;">
      <div style="font-size:66px;font-weight:900;color:#FFFFFF;">48M*</div>
      <div style="font-size:22px;font-weight:700;color:#38BDF8;letter-spacing:0.14em;margin-top:6px;">WARRANTY</div>
    </div>
  </div>

  <!-- Split: Authentic Product + Verified Spec Table -->
  <div style="display:grid;grid-template-columns:0.75fr 1.25fr;gap:48px;align-items:center;flex:1;">
    <div class="glass-panel" style="height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:44px;position:relative;">
      <div class="floor-shadow" style="width:520px;height:66px;bottom:145px;"></div>
      <img src="{IMG_TZ4_FRONT}" style="position:relative;z-index:2;max-width:100%;max-height:740px;object-fit:contain;filter:drop-shadow(0 28px 46px rgba(0,0,0,0.88));">
      <div style="margin-top:34px;font-size:28px;font-weight:800;letter-spacing:0.08em;color:#38BDF8;">GOODWIN GW-TZ4LB</div>
      <div style="font-size:22px;color:#CBD5E1;margin-top:6px;">Sealed Maintenance-Free Two-Wheeler Battery</div>
    </div>
    <div class="glass-panel" style="overflow:hidden;padding:10px 0;">
      {spec_html_rows}
    </div>
  </div>
</div>
"""

# ==============================================================================
# IMAGE 4 — REAL-WORLD APPLICATION & VERIFIED COMPATIBILITY (2000 x 2000)
# ==============================================================================
compat_rows = [
    ("HERO", "Splendor, HF Deluxe, Passion Pro, Glamour (Selected Models)"),
    ("HONDA", "Activa (older models), Shine, Dream, CD 110 (Selected Models)"),
    ("TVS", "Jupiter (older models), Sport, Star City (Selected Models)"),
    ("BAJAJ", "Platina, CT 100, Discover (Selected Models)"),
    ("YAMAHA", "FZ (older models), Fazer (Selected Models)"),
    ("SUZUKI", "Access (Selected Models)"),
]
compat_html = "".join(f"""
<div style="display:grid;grid-template-columns:230px 1fr;gap:24px;padding:24px 34px;border-bottom:1px solid rgba(203,213,225,0.16);align-items:center;">
  <div style="font-size:28px;font-weight:900;letter-spacing:0.08em;color:#38BDF8;">{brand}</div>
  <div style="font-size:27px;font-weight:600;color:#F8FAFC;line-height:1.3;">{models}</div>
</div>
""" for brand, models in compat_rows)

img4_html = f"""
<div style="position:relative;width:2000px;height:2000px;overflow:hidden;background:#05080F;">
  <!-- Top Half Cinematic Indian Motorcycle Photography -->
  <div style="position:relative;width:2000px;height:980px;overflow:hidden;">
    <img src="{BG_MOTO}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 45%;">
    <div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(5,8,15,0.92) 0%,rgba(7,20,38,0.68) 45%,rgba(5,8,15,0.15) 100%),linear-gradient(180deg,rgba(5,8,15,0.45) 0%,transparent 35%,rgba(5,8,15,1) 100%);"></div>
    <div style="position:absolute;top:0;left:0;right:0;height:10px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8);"></div>
    <div style="position:absolute;top:72px;left:96px;max-width:960px;">
      <div style="margin-bottom:28px;"><div class="logo-pill"><img src="{LOGO_FULL}" style="height:44px;"></div></div>
      <div class="kicker" style="margin-bottom:18px;">TWO-WHEELER APPLICATION</div>
      <h1 style="font-size:84px;font-weight:900;line-height:1.02;letter-spacing:-0.02em;text-transform:uppercase;">BUILT FOR POPULAR<br><span style="color:#38BDF8;">BIKES &amp; SCOOTERS</span></h1>
      <p style="margin-top:22px;font-size:30px;color:#E2E8F0;line-height:1.4;max-width:800px;">Reliable 12V 4Ah VRLA fitment engineered for India's everyday commuter motorcycles and scooters.</p>
    </div>
    <!-- Authentic Product Inset -->
    <div style="position:absolute;left:96px;bottom:34px;display:flex;align-items:center;gap:28px;background:rgba(7,20,38,0.86);border:1px solid rgba(56,189,248,0.45);border-radius:20px;padding:18px 30px;">
      <img src="{IMG_TZ4_SIDE}" style="height:145px;object-fit:contain;">
      <div>
        <div style="font-size:20px;font-weight:800;color:#38BDF8;letter-spacing:0.14em;">MATCHED BATTERY</div>
        <div style="font-size:34px;font-weight:900;">12V GW-TZ4LB</div>
        <div style="font-size:22px;color:#CBD5E1;">4Ah · 113 × 70 × 85 mm</div>
      </div>
    </div>
  </div>

  <!-- Bottom Half Verified Compatibility Matrix -->
  <div style="padding:36px 96px 64px;height:1020px;display:flex;flex-direction:column;justify-content:space-between;">
    <div style="font-size:32px;font-weight:800;letter-spacing:0.1em;color:#FFFFFF;text-transform:uppercase;margin-bottom:18px;">
      COMPATIBLE TWO-WHEELER MODELS <span style="color:#38BDF8;font-weight:600;font-size:24px;margin-left:16px;">(SELECTED VARIANTS)</span>
    </div>
    <div class="glass-panel" style="overflow:hidden;">
      {compat_html}
    </div>
    <div style="font-size:22px;color:#94A3B8;margin-top:18px;">
      *Note: Please verify dimensions (113 × 70 × 85 mm), terminal polarity (Right Positive +), and your vehicle owner's manual before ordering.
    </div>
  </div>
</div>
"""

# ==============================================================================
# IMAGE 5 — BUILD & PHYSICAL DESIGN (2000 x 2000 — VISIBLE PHYSICAL FEATURES ONLY)
# ==============================================================================
img5_html = f"""
<div style="position:relative;width:2000px;height:2000px;background:linear-gradient(155deg,#05080F 0%,#071426 55%,#0B1F3A 100%);overflow:hidden;">
  <div style="position:absolute;top:0;left:0;right:0;height:10px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8);"></div>
  <!-- Header -->
  <div style="position:absolute;top:76px;left:96px;right:96px;display:flex;justify-content:space-between;align-items:center;">
    <div>
      <div class="kicker" style="margin-bottom:16px;">PHYSICAL ARCHITECTURE</div>
      <h1 style="font-size:86px;font-weight:900;letter-spacing:-0.02em;text-transform:uppercase;">PRECISION <span style="color:#38BDF8;">BUILD &amp; DESIGN</span></h1>
    </div>
    <div class="logo-pill"><img src="{LOGO_FULL}" style="height:48px;"></div>
  </div>

  <!-- Center Authentic 3/4 Product with SVG Callout Leader Lines -->
  <div style="position:absolute;top:360px;left:0;right:0;height:1120px;display:flex;align-items:center;justify-content:center;">
    <div style="position:absolute;width:1100px;height:1100px;border-radius:50%;background:radial-gradient(circle,rgba(30,136,255,0.2) 0%,rgba(7,20,38,0) 68%);"></div>
    <div class="floor-shadow" style="width:920px;height:110px;bottom:135px;"></div>
    <img src="{IMG_TZ4_SIDE}" style="position:relative;z-index:2;height:780px;object-fit:contain;filter:drop-shadow(0 38px 65px rgba(0,0,0,0.92));">
  </div>

  <!-- SVG Clean Technical Leader Lines connecting exact visible features directly to their cards -->
  <svg width="2000" height="2000" style="position:absolute;inset:0;z-index:5;pointer-events:none;">
    <!-- Top Left: Negative Terminal Cap -> Left Top Card -->
    <circle cx="775" cy="600" r="10" fill="#38BDF8"/>
    <polyline points="775,600 595,465 522,465" fill="none" stroke="#38BDF8" stroke-width="4"/>
    <!-- Top Right: Positive Terminal Cap -> Right Top Card -->
    <circle cx="1315" cy="590" r="10" fill="#38BDF8"/>
    <polyline points="1315,590 1425,465 1478,465" fill="none" stroke="#38BDF8" stroke-width="4"/>
    <!-- Bottom Left: Ribbed Side Casing -> Left Bottom Card -->
    <circle cx="645" cy="960" r="10" fill="#38BDF8"/>
    <polyline points="645,960 390,1215 390,1602" fill="none" stroke="#38BDF8" stroke-width="4"/>
    <!-- Center Top Lid -> Middle Bottom Card (clean subtle dot + line) -->
    <circle cx="1000" cy="1175" r="10" fill="#38BDF8"/>
    <line x1="1000" y1="1175" x2="1000" y2="1602" stroke="#38BDF8" stroke-width="4" stroke-dasharray="10,8"/>
    <!-- Bottom Right: Authentic Label -> Right Bottom Card -->
    <circle cx="1295" cy="1050" r="10" fill="#38BDF8"/>
    <polyline points="1295,1050 1610,1215 1610,1602" fill="none" stroke="#38BDF8" stroke-width="4"/>
  </svg>

  <!-- 4 Callout Cards -->
  <div class="glass-panel" style="position:absolute;top:370px;left:82px;width:440px;padding:28px 30px;z-index:6;border-left:5px solid #38BDF8;">
    <div style="font-size:20px;font-weight:800;color:#38BDF8;letter-spacing:0.12em;">LEFT TERMINAL</div>
    <div style="font-size:30px;font-weight:800;margin-top:6px;">Protected Negative (-) Cap</div>
    <div style="font-size:22px;color:#CBD5E1;margin-top:8px;">Black protective boot prevents accidental shorts during transit &amp; installation.</div>
  </div>
  <div class="glass-panel" style="position:absolute;top:370px;right:82px;width:440px;padding:28px 30px;z-index:6;border-right:5px solid #38BDF8;text-align:right;">
    <div style="font-size:20px;font-weight:800;color:#38BDF8;letter-spacing:0.12em;">RIGHT TERMINAL</div>
    <div style="font-size:30px;font-weight:800;margin-top:6px;">Color-Coded Positive (+)</div>
    <div style="font-size:22px;color:#CBD5E1;margin-top:8px;">High-visibility red terminal cap ensures fast, error-free polarity matching.</div>
  </div>

  <!-- Bottom Feature Bar -->
  <div style="position:absolute;left:96px;right:96px;bottom:84px;display:grid;grid-template-columns:1fr 1fr 1fr;gap:30px;z-index:6;">
    <div class="glass-panel" style="padding:36px 38px;border-top:4px solid #38BDF8;">
      <div style="font-size:21px;font-weight:800;color:#38BDF8;letter-spacing:0.14em;">REINFORCED CASING</div>
      <div style="font-size:32px;font-weight:800;margin-top:8px;">Ribbed Shock-Resistant Walls</div>
      <div style="font-size:23px;color:#CBD5E1;margin-top:10px;line-height:1.38;">Structural vertical ribs add mechanical rigidity against Indian road vibrations.</div>
    </div>
    <div class="glass-panel" style="padding:36px 38px;border-top:4px solid #38BDF8;">
      <div style="font-size:21px;font-weight:800;color:#38BDF8;letter-spacing:0.14em;">SEALED TOP COVER</div>
      <div style="font-size:32px;font-weight:800;margin-top:8px;">Spill-Proof VRLA Enclosure</div>
      <div style="font-size:23px;color:#CBD5E1;margin-top:10px;line-height:1.38;">Factory-sealed maintenance-free housing prevents acid leakage in daily use.</div>
    </div>
    <div class="glass-panel" style="padding:36px 38px;border-top:4px solid #38BDF8;">
      <div style="font-size:21px;font-weight:800;color:#38BDF8;letter-spacing:0.14em;">GENUINE MARKINGS</div>
      <div style="font-size:32px;font-weight:800;margin-top:8px;">Clear Model Identification</div>
      <div style="font-size:23px;color:#CBD5E1;margin-top:10px;line-height:1.38;">Authentic front specification label displays 12V GW-TZ4LB &amp; 48* Months Warranty.</div>
    </div>
  </div>
</div>
"""

# ==============================================================================
# IMAGE 6 — BENEFITS & EVERYDAY USAGE (2000 x 2000)
# ==============================================================================
benefits_items = [
    ("01", "INSTANT SELF-START", "Strong cranking response for quick morning starts and stop-and-go city traffic."),
    ("02", "ZERO WATER TOP-UP", "Factory-sealed VRLA AGM design removes the hassle of periodic electrolyte refilling."),
    ("03", "BUILT FOR INDIAN ROADS", "Vibration-resistant housing and heat-tolerant construction suited to Indian weather."),
    ("04", "ECO-CONSCIOUS & RECYCLABLE", "Marked recyclable with clear disposal guidance for responsible battery replacement."),
]
ben_html = "".join(f"""
<div class="glass-panel" style="padding:40px 44px;display:flex;gap:30px;align-items:center;">
  <div style="font-size:56px;font-weight:900;color:#38BDF8;min-width:90px;">{n}</div>
  <div>
    <div style="font-size:34px;font-weight:900;letter-spacing:0.02em;margin-bottom:8px;">{t}</div>
    <div style="font-size:26px;color:#CBD5E1;line-height:1.38;">{d}</div>
  </div>
</div>
""" for n, t, d in benefits_items)

img6_html = f"""
<div style="position:relative;width:2000px;height:2000px;overflow:hidden;background:#05080F;">
  <img src="{BG_HIGHWAY}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;opacity:0.42;">
  <div style="position:absolute;inset:0;background:linear-gradient(135deg,rgba(5,8,15,0.95) 0%,rgba(7,20,38,0.88) 55%,rgba(15,61,145,0.72) 100%);"></div>
  <div style="position:absolute;top:0;left:0;right:0;height:10px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8);"></div>

  <div style="position:relative;z-index:2;padding:86px 96px;height:100%;display:flex;flex-direction:column;justify-content:space-between;">
    <div style="display:flex;justify-content:space-between;align-items:center;">
      <div>
        <div class="kicker" style="margin-bottom:16px;">DESIGNED FOR DAILY RIDERS</div>
        <h1 style="font-size:84px;font-weight:900;line-height:1.02;letter-spacing:-0.02em;text-transform:uppercase;">EVERYDAY <span style="color:#38BDF8;">RIDER BENEFITS</span></h1>
      </div>
      <div class="logo-pill"><img src="{LOGO_FULL}" style="height:48px;"></div>
    </div>

    <div style="display:grid;grid-template-columns:1.15fr 0.85fr;gap:54px;align-items:center;flex:1;margin-top:46px;">
      <div style="display:flex;flex-direction:column;gap:28px;">
        {ben_html}
      </div>
      <div class="glass-panel" style="height:100%;padding:48px 40px;display:flex;flex-direction:column;align-items:center;justify-content:space-between;text-align:center;">
        <div style="font-size:22px;font-weight:800;letter-spacing:0.16em;color:#38BDF8;text-transform:uppercase;">12V · 4Ah · VRLA AGM</div>
        <div style="position:relative;width:100%;height:760px;display:flex;align-items:center;justify-content:center;">
          <div class="floor-shadow" style="width:520px;height:70px;bottom:70px;"></div>
          <img src="{IMG_TZ4_SIDE}" style="position:relative;z-index:2;max-width:96%;max-height:680px;object-fit:contain;filter:drop-shadow(0 32px 52px rgba(0,0,0,0.92));">
        </div>
        <div>
          <div style="font-size:44px;font-weight:900;">GW-TZ4LB</div>
          <div style="font-size:25px;color:#CBD5E1;margin-top:8px;">Your Trusted Power Source.</div>
        </div>
      </div>
    </div>
  </div>
</div>
"""

# ==============================================================================
# IMAGE 7 — PRECISION PRODUCT DIMENSIONS (2000 x 2000 — ARCHITECTURAL BLUEPRINT)
# ==============================================================================
img7_html = f"""
<div style="position:relative;width:2000px;height:2000px;background:linear-gradient(180deg,#FFFFFF 0%,#F1F5F9 100%);color:#071426;padding:86px 96px;display:flex;flex-direction:column;justify-content:space-between;">
  <div style="position:absolute;top:0;left:0;right:0;height:12px;background:linear-gradient(90deg,#071426,#0F3D91,#1E88FF);"></div>
  <!-- Subtle Blueprint Grid -->
  <div style="position:absolute;inset:0;background-image:linear-gradient(rgba(15,61,145,0.05) 1px,transparent 1px),linear-gradient(90deg,rgba(15,61,145,0.05) 1px,transparent 1px);background-size:64px 64px;pointer-events:none;"></div>

  <!-- Header -->
  <div style="position:relative;z-index:2;display:flex;justify-content:space-between;align-items:center;">
    <div>
      <div style="font-size:23px;font-weight:800;letter-spacing:0.2em;color:#0F3D91;text-transform:uppercase;margin-bottom:14px;">EXACT FITMENT CHECK</div>
      <h1 style="font-size:84px;font-weight:900;letter-spacing:-0.02em;color:#071426;text-transform:uppercase;">PRODUCT <span style="color:#0F3D91;">DIMENSIONS</span></h1>
    </div>
    <img src="{LOGO_FULL}" style="height:64px;">
  </div>

  <!-- Blueprint Stage with Authentic Front Battery + Clean Non-Overlapping Vector Dimension Lines -->
  <div style="position:relative;z-index:2;height:1320px;width:1808px;display:flex;align-items:center;justify-content:center;">
    <img src="{IMG_TZ4_FRONT}" style="height:760px;object-fit:contain;margin-bottom:40px;filter:drop-shadow(0 28px 42px rgba(7,20,38,0.22));">

    <svg width="1808" height="1320" viewBox="0 0 1808 1320" style="position:absolute;inset:0;pointer-events:none;">
      <!-- Polarity Tags directly above terminals -->
      <rect x="445" y="128" width="260" height="66" rx="14" fill="#1E293B"/>
      <text x="575" y="171" fill="#FFFFFF" font-size="28" font-weight="800" text-anchor="middle">NEGATIVE ( - )</text>
      <line x1="575" y1="194" x2="575" y2="255" stroke="#1E293B" stroke-width="4" stroke-dasharray="8,6"/>

      <rect x="1105" y="128" width="260" height="66" rx="14" fill="#DC2626"/>
      <text x="1235" y="171" fill="#FFFFFF" font-size="28" font-weight="800" text-anchor="middle">POSITIVE ( + )</text>
      <line x1="1235" y1="194" x2="1235" y2="255" stroke="#DC2626" stroke-width="4" stroke-dasharray="8,6"/>

      <!-- LENGTH Horizontal Arrow cleanly BELOW battery bottom edge -->
      <line x1="428" y1="1125" x2="1380" y2="1125" stroke="#0F3D91" stroke-width="5"/>
      <line x1="428" y1="1080" x2="428" y2="1165" stroke="#0F3D91" stroke-width="4"/>
      <line x1="1380" y1="1080" x2="1380" y2="1165" stroke="#0F3D91" stroke-width="4"/>
      <rect x="734" y="1088" width="340" height="74" rx="14" fill="#071426"/>
      <text x="904" y="1136" fill="#FFFFFF" font-size="34" font-weight="800" text-anchor="middle">LENGTH: 113 mm</text>

      <!-- HEIGHT Vertical Arrow aligned precisely to top of terminals & bottom base, clear to the right -->
      <line x1="1540" y1="275" x2="1540" y2="1020" stroke="#0F3D91" stroke-width="5"/>
      <line x1="1495" y1="275" x2="1585" y2="275" stroke="#0F3D91" stroke-width="4"/>
      <line x1="1495" y1="1020" x2="1585" y2="1020" stroke="#0F3D91" stroke-width="4"/>
      <rect x="1405" y="600" width="270" height="92" rx="14" fill="#071426"/>
      <text x="1540" y="638" fill="#38BDF8" font-size="22" font-weight="800" text-anchor="middle">HEIGHT</text>
      <text x="1540" y="676" fill="#FFFFFF" font-size="38" font-weight="900" text-anchor="middle">85 mm</text>
    </svg>
  </div>

  <!-- Bottom Verified Measurement Summary Cards -->
  <div style="position:relative;z-index:2;display:grid;grid-template-columns:repeat(4,1fr);gap:26px;">
    <div style="background:#071426;color:#FFFFFF;border-radius:20px;padding:32px;text-align:center;">
      <div style="font-size:21px;font-weight:700;letter-spacing:0.14em;color:#38BDF8;">LENGTH</div>
      <div style="font-size:52px;font-weight:900;margin-top:8px;">113 mm</div>
    </div>
    <div style="background:#071426;color:#FFFFFF;border-radius:20px;padding:32px;text-align:center;">
      <div style="font-size:21px;font-weight:700;letter-spacing:0.14em;color:#38BDF8;">WIDTH (DEPTH)</div>
      <div style="font-size:52px;font-weight:900;margin-top:8px;">70 mm</div>
    </div>
    <div style="background:#071426;color:#FFFFFF;border-radius:20px;padding:32px;text-align:center;">
      <div style="font-size:21px;font-weight:700;letter-spacing:0.14em;color:#38BDF8;">HEIGHT</div>
      <div style="font-size:52px;font-weight:900;margin-top:8px;">85 mm</div>
    </div>
    <div style="background:#0F3D91;color:#FFFFFF;border-radius:20px;padding:32px;text-align:center;">
      <div style="font-size:21px;font-weight:700;letter-spacing:0.14em;color:#CBD5E1;">FILLED WEIGHT</div>
      <div style="font-size:52px;font-weight:900;margin-top:8px;">1.45 kg</div>
    </div>
  </div>
</div>
"""

# ==============================================================================
# IMAGE 8 — BRAND STORY (2000 x 2000)
# ==============================================================================
img8_html = f"""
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
      <h1 style="font-size:102px;font-weight:900;line-height:1.0;letter-spacing:-0.025em;text-transform:uppercase;">
        YOUR TRUSTED<br><span style="color:#38BDF8;">POWER SOURCE.</span>
      </h1>
      <p style="margin-top:34px;font-size:36px;line-height:1.45;color:#E2E8F0;max-width:1550px;">
        Goodwin Batteries engineers reliable power storage solutions across India—from sealed two-wheeler VRLA batteries to tall tubular home inverters and SMF backup units.
      </p>
    </div>

    <!-- Authentic Goodwin Lab + Field Imagery Row -->
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:36px;height:680px;">
      <div style="position:relative;border-radius:24px;overflow:hidden;border:1px solid rgba(203,213,225,0.28);">
        <img src="{GAL_INDUSTRIAL}" style="width:100%;height:100%;object-fit:cover;">
        <div style="position:absolute;inset:0;background:linear-gradient(180deg,transparent 45%,rgba(5,8,15,0.92) 100%);"></div>
        <div style="position:absolute;left:34px;bottom:30px;right:34px;">
          <div style="font-size:20px;font-weight:800;color:#38BDF8;letter-spacing:0.14em;">QUALITY LAB</div>
          <div style="font-size:32px;font-weight:800;margin-top:6px;">Optical Emission Spectrometer Lead Verification</div>
        </div>
      </div>
      <div style="position:relative;border-radius:24px;overflow:hidden;border:1px solid rgba(203,213,225,0.28);">
        <img src="{GAL_TWO_WHEELER}" style="width:100%;height:100%;object-fit:cover;">
        <div style="position:absolute;inset:0;background:linear-gradient(180deg,transparent 45%,rgba(5,8,15,0.92) 100%);"></div>
        <div style="position:absolute;left:34px;bottom:30px;right:34px;">
          <div style="font-size:20px;font-weight:800;color:#38BDF8;letter-spacing:0.14em;">FIELD READY</div>
          <div style="font-size:32px;font-weight:800;margin-top:6px;">Engineered for Real Indian Riding Conditions</div>
        </div>
      </div>
    </div>

    <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:28px;">
      <div class="glass-panel" style="padding:32px;text-align:center;">
        <div style="font-size:30px;font-weight:900;color:#38BDF8;">MAKE IN INDIA</div>
        <div style="font-size:23px;color:#CBD5E1;margin-top:8px;">Purpose-built for Indian climate &amp; roads</div>
      </div>
      <div class="glass-panel" style="padding:32px;text-align:center;">
        <div style="font-size:30px;font-weight:900;color:#38BDF8;">FACTORY SEALED</div>
        <div style="font-size:23px;color:#CBD5E1;margin-top:8px;">Leak-tested VRLA AGM construction</div>
      </div>
      <div class="glass-panel" style="padding:32px;text-align:center;">
        <div style="font-size:30px;font-weight:900;color:#38BDF8;">DIGITAL WARRANTY</div>
        <div style="font-size:23px;color:#CBD5E1;margin-top:8px;">Transparent serial verification support</div>
      </div>
    </div>
  </div>
</div>
"""

# ==============================================================================
# IMAGE 9 — CUSTOMER CONFIDENCE & CARE GUIDE (2000 x 2000)
# ==============================================================================
img9_html = f"""
<div style="position:relative;width:2000px;height:2000px;background:linear-gradient(155deg,#05080F 0%,#071426 55%,#0F3D91 135%);padding:86px 96px;display:flex;flex-direction:column;justify-content:space-between;">
  <div style="position:absolute;top:0;left:0;right:0;height:10px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8);"></div>
  <div style="display:flex;justify-content:space-between;align-items:center;">
    <div>
      <div class="kicker" style="margin-bottom:16px;">BUY WITH CONFIDENCE</div>
      <h1 style="font-size:84px;font-weight:900;letter-spacing:-0.02em;text-transform:uppercase;">WARRANTY &amp; <span style="color:#38BDF8;">CARE GUIDE</span></h1>
    </div>
    <div class="logo-pill"><img src="{LOGO_FULL}" style="height:48px;"></div>
  </div>

  <!-- Top Highlight Strip with Authentic Battery -->
  <div class="glass-panel" style="padding:44px 52px;display:grid;grid-template-columns:360px 1fr;gap:48px;align-items:center;">
    <img src="{IMG_TZ4_SIDE}" style="width:340px;object-fit:contain;filter:drop-shadow(0 20px 32px rgba(0,0,0,0.85));">
    <div>
      <div style="font-size:22px;font-weight:800;letter-spacing:0.16em;color:#38BDF8;text-transform:uppercase;">GOODWIN GW-TZ4LB · 12V 4Ah</div>
      <h2 style="font-size:56px;font-weight:900;margin-top:10px;">48* Months Warranty Coverage</h2>
      <p style="font-size:28px;color:#CBD5E1;line-height:1.42;margin-top:14px;">
        Delivered factory-sealed and genuine. Keep your purchase invoice and register your battery serial number for smooth warranty support (*terms &amp; conditions apply).
      </p>
    </div>
  </div>

  <!-- 3-Step Installation & Care Checklist (Directly from goodwinbatteries.in) -->
  <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:30px;">
    <div class="glass-panel" style="padding:42px 38px;border-top:5px solid #38BDF8;">
      <div style="font-size:54px;font-weight:900;color:#38BDF8;">01</div>
      <div style="font-size:34px;font-weight:800;margin:14px 0 12px;">Check Tray &amp; Polarity</div>
      <div style="font-size:25px;color:#CBD5E1;line-height:1.42;">Clean the two-wheeler battery tray and confirm 113 × 70 × 85 mm fitment with Right Positive (+) alignment.</div>
    </div>
    <div class="glass-panel" style="padding:42px 38px;border-top:5px solid #38BDF8;">
      <div style="font-size:54px;font-weight:900;color:#38BDF8;">02</div>
      <div style="font-size:34px;font-weight:800;margin:14px 0 12px;">Connect Positive (+) First</div>
      <div style="font-size:25px;color:#CBD5E1;line-height:1.42;">Always connect the Positive (+) red terminal first, followed by Negative (-) black, and tighten clamps securely.</div>
    </div>
    <div class="glass-panel" style="padding:42px 38px;border-top:5px solid #38BDF8;">
      <div style="font-size:54px;font-weight:900;color:#38BDF8;">03</div>
      <div style="font-size:34px;font-weight:800;margin:14px 0 12px;">Activate &amp; Recycle Safely</div>
      <div style="font-size:25px;color:#CBD5E1;line-height:1.42;">Register your battery serial number within 14 days of purchase and return old batteries to authorized recyclers.</div>
    </div>
  </div>

  <div style="display:flex;justify-content:space-between;align-items:center;border-top:1px solid rgba(203,213,225,0.2);padding-top:28px;">
    <div style="font-size:26px;font-weight:700;color:#FFFFFF;">GOODWIN BATTERIES · <span style="color:#38BDF8;">YOUR TRUSTED POWER SOURCE.</span></div>
    <div style="font-size:22px;color:#94A3B8;">Professional installation recommended if unsure.</div>
  </div>
</div>
"""

listing_jobs = [
    ("GOODWIN_SKU001_02_KEY_FEATURES", img2_html),
    ("GOODWIN_SKU001_03_TECH_SPECS", img3_html),
    ("GOODWIN_SKU001_04_APPLICATION", img4_html),
    ("GOODWIN_SKU001_05_BUILD_DESIGN", img5_html),
    ("GOODWIN_SKU001_06_BENEFITS_USAGE", img6_html),
    ("GOODWIN_SKU001_07_DIMENSIONS", img7_html),
    ("GOODWIN_SKU001_08_BRAND_STORY", img8_html),
    ("GOODWIN_SKU001_09_CUSTOMER_CONFIDENCE", img9_html),
]

for name, body in listing_jobs:
    render_html(name, body, 2000, 2000, HTML_LISTING_DIR, [
        SKU_DIR / f"{name}.jpg",
        EXP_LISTING / f"{name}.jpg",
        PENDING_DIR / f"{name}.jpg",
    ])

# ==============================================================================
# PHASE 5 — AMAZON A+ CONTENT MODULES (7 MODULES: 1464x625 & 1464x600 sRGB < 2MB)
# ==============================================================================

# A+ Module 01: Brand Story Background (1464 x 625)
aplus_01 = f"""
<div style="position:relative;width:1464px;height:625px;overflow:hidden;">
  <img src="{BG_HIGHWAY}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;">
  <div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(5,8,15,0.95) 0%,rgba(7,20,38,0.84) 50%,rgba(7,20,38,0.3) 100%);"></div>
  <div style="position:absolute;top:0;left:0;right:0;height:6px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8);"></div>
  <div style="position:absolute;left:76px;top:84px;width:680px;">
    <div style="margin-bottom:24px;"><div class="logo-pill" style="padding:8px 18px;"><img src="{LOGO_FULL}" style="height:40px;"></div></div>
    <div class="kicker" style="font-size:16px;margin-bottom:16px;">FROM THE BRAND</div>
    <h1 style="font-size:62px;font-weight:900;line-height:1.02;letter-spacing:-0.02em;text-transform:uppercase;">POWER THAT<br><span style="color:#38BDF8;">NEVER STOPS.</span></h1>
    <p style="margin-top:20px;font-size:23px;line-height:1.42;color:#E2E8F0;">
      Dependable two-wheeler, tall tubular inverter, and SMF backup batteries engineered for real Indian roads and everyday power needs.
    </p>
  </div>
  <div style="position:absolute;right:72px;bottom:36px;height:480px;display:flex;align-items:flex-end;">
    <div class="floor-shadow" style="width:460px;height:60px;bottom:10px;left:30px;"></div>
    <img src="{IMG_TZ4_SIDE}" style="position:relative;z-index:2;height:420px;object-fit:contain;filter:drop-shadow(0 24px 40px rgba(0,0,0,0.9));">
  </div>
</div>
"""

# A+ Module 02: Premium Brand & Product Hero Banner (1464 x 600)
aplus_02 = f"""
<div style="position:relative;width:1464px;height:600px;overflow:hidden;">
  <img src="{BG_HERO}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 60%;">
  <div style="position:absolute;inset:0;background:linear-gradient(95deg,rgba(5,8,15,0.95) 0%,rgba(7,20,38,0.78) 48%,rgba(5,8,15,0.35) 100%);"></div>
  <div style="position:absolute;top:0;left:0;right:0;height:6px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8);"></div>
  <div style="position:absolute;left:76px;top:76px;width:720px;">
    <div class="kicker" style="font-size:16px;margin-bottom:16px;">GOODWIN TWO-WHEELER SERIES · GW-TZ4LB</div>
    <h1 style="font-size:66px;font-weight:900;line-height:1.02;letter-spacing:-0.02em;text-transform:uppercase;">INSTANT START.<br><span style="color:#38BDF8;">EVERY RIDE.</span></h1>
    <p style="margin-top:20px;font-size:23px;line-height:1.42;color:#E2E8F0;">
      12V 4Ah VRLA AGM sealed maintenance-free battery engineered with calcium-tin alloy technology for consistent cranking power and vibration endurance.
    </p>
    <div style="display:flex;gap:14px;margin-top:28px;">
      <span style="background:rgba(15,61,145,0.55);border:1px solid rgba(56,189,248,0.5);border-radius:999px;padding:9px 20px;font-size:17px;font-weight:700;">12V · 4Ah</span>
      <span style="background:rgba(15,61,145,0.55);border:1px solid rgba(56,189,248,0.5);border-radius:999px;padding:9px 20px;font-size:17px;font-weight:700;">113 × 70 × 85 mm</span>
      <span style="background:rgba(15,61,145,0.55);border:1px solid rgba(56,189,248,0.5);border-radius:999px;padding:9px 20px;font-size:17px;font-weight:700;">48* Months Warranty</span>
    </div>
  </div>
  <div style="position:absolute;right:84px;bottom:28px;height:520px;display:flex;align-items:flex-end;">
    <div class="floor-shadow" style="width:520px;height:64px;bottom:14px;left:15px;"></div>
    <img src="{IMG_TZ4_SIDE}" style="position:relative;z-index:2;height:465px;object-fit:contain;filter:drop-shadow(0 28px 46px rgba(0,0,0,0.94));">
  </div>
</div>
"""

# A+ Module 03: Product Feature Showcase (1464 x 600)
ap3_cards = "".join(f"""
<div class="glass-panel" style="padding:30px 26px;border-top:4px solid #38BDF8;display:flex;flex-direction:column;justify-content:space-between;">
  <div>
    <div style="font-size:15px;font-weight:800;letter-spacing:0.16em;color:#38BDF8;margin-bottom:10px;">{tag}</div>
    <div style="font-size:26px;font-weight:900;line-height:1.15;margin-bottom:12px;">{title}</div>
    <div style="font-size:18px;color:#CBD5E1;line-height:1.45;">{desc}</div>
  </div>
  <div style="font-size:34px;font-weight:900;color:rgba(56,189,248,0.28);margin-top:16px;">{num}</div>
</div>
""" for num, tag, title, desc in [
    ("01", "HIGH CRANKING", "Reliable Self-Start Power", "Consistent cold-cranking delivery built for quick ignition in daily city traffic and early morning starts."),
    ("02", "VRLA AGM", "Spill-Proof &amp; Maintenance-Free", "Factory-sealed calcium battery construction eliminates regular water top-ups and prevents acid spillage."),
    ("03", "HEAVY-DUTY", "Vibration &amp; Heat Endurance", "Reinforced ribbed casing engineered to endure uneven Indian roads and intense summer heat."),
    ("04", "PEACE OF MIND", "48* Months Warranty", "Transparent Goodwin warranty support (*T&amp;C apply) backed by serial authenticity verification."),
])
aplus_03 = f"""
<div style="position:relative;width:1464px;height:600px;background:linear-gradient(145deg,#05080F 0%,#071426 60%,#0B1F3A 100%);padding:52px 68px;display:flex;flex-direction:column;justify-content:space-between;">
  <div style="display:flex;justify-content:space-between;align-items:flex-end;">
    <div>
      <div class="kicker" style="font-size:15px;margin-bottom:10px;">ENGINEERING HIGHLIGHTS</div>
      <h2 style="font-size:48px;font-weight:900;text-transform:uppercase;">WHY RIDERS CHOOSE <span style="color:#38BDF8;">GW-TZ4LB</span></h2>
    </div>
    <div class="logo-pill" style="padding:7px 16px;"><img src="{LOGO_FULL}" style="height:34px;"></div>
  </div>
  <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:24px;height:380px;">
    {ap3_cards}
  </div>
</div>
"""

# A+ Module 04: Technical Specification & Polarity Blueprint (1464 x 600)
ap4_rows = "".join(f"""
<div style="display:flex;justify-content:space-between;padding:14px 24px;border-bottom:1px solid rgba(15,61,145,0.12);">
  <span style="font-size:17px;font-weight:700;color:#475569;letter-spacing:0.08em;">{k}</span>
  <span style="font-size:19px;font-weight:900;color:#071426;">{v}</span>
</div>
""" for k, v in [
    ("MODEL", "GW-TZ4LB (48 Months)"),
    ("VOLTAGE / CAPACITY", "12V · 4Ah @ 20Hr Rate"),
    ("TECHNOLOGY", "VRLA / AGM Calcium-Tin Alloy"),
    ("DIMENSIONS (L × W × H)", "113 × 70 × 85 mm"),
    ("TOTAL FILLED WEIGHT", "1.45 kg"),
    ("TERMINAL LAYOUT", "Right Positive (+) / Left Negative (-)"),
    ("WARRANTY COVERAGE", "48* Months (*T&C Apply)"),
])
aplus_04 = f"""
<div style="position:relative;width:1464px;height:600px;background:linear-gradient(180deg,#FFFFFF 0%,#F1F5F9 100%);color:#071426;padding:48px 68px;display:grid;grid-template-columns:0.85fr 1.15fr;gap:54px;align-items:center;">
  <div style="position:absolute;top:0;left:0;right:0;height:6px;background:linear-gradient(90deg,#071426,#0F3D91,#1E88FF);"></div>
  <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;position:relative;">
    <img src="{IMG_TZ4_FRONT}" style="height:390px;object-fit:contain;filter:drop-shadow(0 18px 28px rgba(7,20,38,0.2));">
    <div style="display:flex;gap:14px;margin-top:22px;">
      <span style="background:#071426;color:#FFFFFF;padding:8px 18px;border-radius:10px;font-size:16px;font-weight:800;">L: 113 mm</span>
      <span style="background:#071426;color:#FFFFFF;padding:8px 18px;border-radius:10px;font-size:16px;font-weight:800;">W: 70 mm</span>
      <span style="background:#071426;color:#FFFFFF;padding:8px 18px;border-radius:10px;font-size:16px;font-weight:800;">H: 85 mm</span>
    </div>
  </div>
  <div>
    <div style="font-size:15px;font-weight:800;letter-spacing:0.18em;color:#0F3D91;text-transform:uppercase;margin-bottom:8px;">VERIFIED TECHNICAL MATRIX</div>
    <h2 style="font-size:44px;font-weight:900;color:#071426;margin-bottom:20px;">PRECISION SPECIFICATIONS</h2>
    <div style="background:#FFFFFF;border:1px solid rgba(15,61,145,0.16);border-radius:18px;overflow:hidden;box-shadow:0 12px 30px rgba(7,20,38,0.08);">
      {ap4_rows}
    </div>
  </div>
</div>
"""

# A+ Module 05: Application Showcase (1464 x 600)
aplus_05 = f"""
<div style="position:relative;width:1464px;height:600px;overflow:hidden;">
  <img src="{BG_MOTO}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 48%;">
  <div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(5,8,15,0.95) 0%,rgba(7,20,38,0.88) 54%,rgba(5,8,15,0.22) 100%);"></div>
  <div style="position:absolute;left:68px;top:56px;width:740px;">
    <div class="kicker" style="font-size:15px;margin-bottom:12px;">WIDE TWO-WHEELER APPLICATION</div>
    <h2 style="font-size:48px;font-weight:900;line-height:1.05;text-transform:uppercase;">DESIGNED FOR INDIA'S<br><span style="color:#38BDF8;">DAILY COMMUTERS</span></h2>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:26px;">
      <div class="glass-panel" style="padding:16px 20px;border-radius:14px;"><b style="color:#38BDF8;font-size:16px;">HERO</b><div style="font-size:16px;color:#E2E8F0;margin-top:4px;">Splendor, HF Deluxe, Passion Pro, Glamour*</div></div>
      <div class="glass-panel" style="padding:16px 20px;border-radius:14px;"><b style="color:#38BDF8;font-size:16px;">HONDA</b><div style="font-size:16px;color:#E2E8F0;margin-top:4px;">Activa (older), Shine, Dream, CD 110*</div></div>
      <div class="glass-panel" style="padding:16px 20px;border-radius:14px;"><b style="color:#38BDF8;font-size:16px;">TVS &amp; BAJAJ</b><div style="font-size:16px;color:#E2E8F0;margin-top:4px;">Jupiter (older), Sport, Platina, CT 100*</div></div>
      <div class="glass-panel" style="padding:16px 20px;border-radius:14px;"><b style="color:#38BDF8;font-size:16px;">YAMAHA &amp; SUZUKI</b><div style="font-size:16px;color:#E2E8F0;margin-top:4px;">FZ (older), Fazer, Access*</div></div>
    </div>
    <div style="font-size:14px;color:#94A3B8;margin-top:16px;">*Selected models only. Always confirm dimensions (113 × 70 × 85 mm) &amp; polarity in your vehicle manual.</div>
  </div>
</div>
"""

# A+ Module 06: Product Range Comparison Chart (1464 x 600 — 4 VERIFIED GOODWIN TWO-WHEELER SKUs)
comp_cols = [
    ("GW-TZ4LB", "THIS MODEL", True, IMG_TZ4_SIDE, "12V", "4Ah @ 20Hr", "113 × 70 × 85 mm", "1.45 kg", "Right (+)", "48* Months"),
    ("GW-TZ5LB", "HIGHER CAPACITY", False, IMG_TZ5_FRONT, "12V", "5Ah @ 20Hr", "113 × 70 × 105 mm", "1.75 kg", "Right (+)", "48* Months"),
    ("GW-XL2.5LC", "COMPACT FIT", False, IMG_XL25_SIDE, "12V", "2.5Ah @ 20Hr", "80 × 70 × 105 mm", "0.95 kg", "Left (+)", "48* Months"),
    ("GW-XL5LB", "TALL 5Ah SERIES", False, IMG_XL5_SIDE, "12V", "5Ah @ 20Hr", "120 × 60 × 130 mm", "1.80 kg", "Right (+)", "48* Months"),
]
comp_cards_html = "".join(f"""
<div style="background:{'linear-gradient(180deg,rgba(15,61,145,0.58) 0%,rgba(7,20,38,0.96) 100%)' if hi else 'rgba(11,31,58,0.62)'};border:{'2px solid #38BDF8' if hi else '1px solid rgba(203,213,225,0.2)'};border-radius:18px;padding:18px 20px;display:flex;flex-direction:column;justify-content:space-between;">
  <div style="text-align:center;">
    <div style="display:inline-block;padding:4px 12px;border-radius:999px;font-size:12px;font-weight:800;letter-spacing:0.12em;background:{'#1E88FF' if hi else 'rgba(203,213,225,0.14)'};color:#FFFFFF;">{badge}</div>
    <div style="height:122px;display:flex;align-items:center;justify-content:center;margin:10px 0;">
      <img src="{img}" style="max-height:115px;max-width:90%;object-fit:contain;filter:drop-shadow(0 10px 18px rgba(0,0,0,0.8));">
    </div>
    <div style="font-size:24px;font-weight:900;color:#FFFFFF;">{name}</div>
  </div>
  <div style="font-size:15px;margin-top:10px;border-top:1px solid rgba(203,213,225,0.18);padding-top:10px;display:flex;flex-direction:column;gap:7px;">
    <div style="display:flex;justify-content:space-between;"><span style="color:#94A3B8;">Voltage / Ah</span><b>{v} · {ah}</b></div>
    <div style="display:flex;justify-content:space-between;"><span style="color:#94A3B8;">L × W × H</span><b>{dim}</b></div>
    <div style="display:flex;justify-content:space-between;"><span style="color:#94A3B8;">Weight</span><b>{wt}</b></div>
    <div style="display:flex;justify-content:space-between;"><span style="color:#94A3B8;">Polarity</span><b>{pol}</b></div>
    <div style="display:flex;justify-content:space-between;"><span style="color:#94A3B8;">Warranty</span><b style="color:#38BDF8;">{warr}</b></div>
  </div>
</div>
""" for name, badge, hi, img, v, ah, dim, wt, pol, warr in comp_cols)

aplus_06 = f"""
<div style="position:relative;width:1464px;height:600px;background:linear-gradient(145deg,#05080F 0%,#071426 100%);padding:36px 56px;display:flex;flex-direction:column;justify-content:space-between;">
  <div style="display:flex;justify-content:space-between;align-items:center;">
    <div>
      <div class="kicker" style="font-size:14px;margin-bottom:6px;">GOODWIN TWO-WHEELER LINEUP</div>
      <h2 style="font-size:40px;font-weight:900;text-transform:uppercase;">COMPARE <span style="color:#38BDF8;">SPECIFICATIONS</span></h2>
    </div>
    <div style="font-size:15px;color:#94A3B8;">All 4 models feature sealed VRLA / AGM maintenance-free technology</div>
  </div>
  <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:22px;height:445px;">
    {comp_cards_html}
  </div>
</div>
"""

# A+ Module 07: Brand Closing Banner (1464 x 600)
aplus_07 = f"""
<div style="position:relative;width:1464px;height:600px;overflow:hidden;">
  <img src="{BG_HERO}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 70%;">
  <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(5,8,15,0.88) 0%,rgba(7,20,38,0.84) 60%,rgba(5,8,15,0.95) 100%);"></div>
  <div style="position:absolute;bottom:0;left:0;right:0;height:8px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8,#0F3D91);"></div>
  <div style="position:relative;z-index:2;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:0 120px;">
    <div class="logo-pill" style="padding:12px 26px;margin-bottom:32px;"><img src="{LOGO_FULL}" style="height:50px;"></div>
    <div class="kicker" style="font-size:16px;margin-bottom:18px;">GOODWIN BATTERIES · INDIA</div>
    <h2 style="font-size:74px;font-weight:900;letter-spacing:-0.025em;line-height:1.02;text-transform:uppercase;">
      YOUR TRUSTED <span style="color:#38BDF8;">POWER SOURCE.</span>
    </h2>
    <p style="margin-top:20px;font-size:26px;color:#E2E8F0;max-width:940px;line-height:1.4;">
      Power That Never Stops. Explore the official Goodwin Batteries Brand Store for Two-Wheeler, Inverter, SMF &amp; Lithium solutions.
    </p>
  </div>
</div>
"""

aplus_jobs = [
    ("GOODWIN_APLUS_MODULE_01_BRAND_STORY", aplus_01, 1464, 625, APLUS_BRAND),
    ("GOODWIN_APLUS_MODULE_02_PREMIUM_BANNER", aplus_02, 1464, 600, APLUS_PROD),
    ("GOODWIN_APLUS_MODULE_03_FEATURE_SHOWCASE", aplus_03, 1464, 600, APLUS_PROD),
    ("GOODWIN_APLUS_MODULE_04_TECH_SPECS", aplus_04, 1464, 600, APLUS_PROD),
    ("GOODWIN_APLUS_MODULE_05_APPLICATIONS", aplus_05, 1464, 600, APLUS_PROD),
    ("GOODWIN_APLUS_MODULE_06_COMPARISON_CHART", aplus_06, 1464, 600, APLUS_COMP),
    ("GOODWIN_APLUS_MODULE_07_CLOSING_BANNER", aplus_07, 1464, 600, APLUS_BRAND),
]

for name, body, w, h, folder in aplus_jobs:
    render_html(name, body, w, h, HTML_APLUS_DIR, [
        folder / f"{name}.jpg",
        EXP_APLUS / f"{name}.jpg",
        PENDING_DIR / f"{name}.jpg",
    ], quality=92)

print("\nALL 9 SKU_001 LISTING IMAGES + ALL 7 A+ CONTENT MODULES GENERATED SUCCESSFULLY!")
