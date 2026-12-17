#!/usr/bin/env python3
"""
GOODWIN BATTERIES — Amazon Brand Store Creative Production Engine (Phase 3)
Generates all 7 Brand Store modules (11 final assets) with 100% authentic product cutouts,
authentic Goodwin logo, bespoke cinematic automotive studio backdrops, and editable HTML sources.
"""
import os
import shutil
import subprocess
from pathlib import Path
from PIL import Image

ROOT = Path("/Users/rajnishsinghchauhan/Downloads/GCP Projects/GOODWIN-AMAZON-CREATIVE-STUDIO")
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
CHROME_PROFILE = "/tmp/chrome_goodwin_studio"

HTML_DIR = ROOT / "templates/html_sources/brand_store"
STORE_DIR = ROOT / "03_BRAND_STORE"
EXPORT_DIR = ROOT / "08_FINAL_EXPORTS/Amazon_Store"
PENDING_DIR = ROOT / "07_APPROVAL/Pending"

for d in (
    HTML_DIR,
    STORE_DIR / "Hero_Banners",
    STORE_DIR / "Brand_Story",
    STORE_DIR / "Category_Tiles",
    STORE_DIR / "Product_Collections",
    STORE_DIR / "Lifestyle_Images",
    EXPORT_DIR,
    PENDING_DIR,
):
    d.mkdir(parents=True, exist_ok=True)

def uri(rel_path: str) -> str:
    return (ROOT / rel_path).resolve().as_uri()

# Authentic Verified Assets
LOGO_FULL = uri("01_BRAND_IDENTITY/Logo/Goodwin_Logo_Full.png")
LOGO_MARK = uri("01_BRAND_IDENTITY/Logo/Goodwin_Logo_Mark.png")

BG_HERO = uri("templates/bg_hero_automotive_stage.jpg")
BG_PEDESTAL = uri("templates/bg_studio_pedestal_square.jpg")
BG_MOTO = uri("templates/bg_motorcycle_indian_dusk.jpg")
BG_HIGHWAY = uri("templates/bg_indian_highway_motion.jpg")

GAL_INDUSTRIAL = uri("brand-assets/authentic-gallery/industrial.jpg")
GAL_ABOUT_HERO = uri("brand-assets/authentic-gallery/about-hero.jpg")
GAL_ABOUT_NET = uri("brand-assets/authentic-gallery/about-network.jpg")
GAL_TWO_WHEELER = uri("brand-assets/authentic-gallery/two-wheelers.jpg")
GAL_AGRO = uri("brand-assets/authentic-gallery/agricultural-tractors.jpg")

IMG_TZ4_SIDE = uri("02_PRODUCT_DATABASE/Product_Images/gw-tz4lb/gw-tz4lb_side_48m.png")
IMG_TZ5_FRONT = uri("02_PRODUCT_DATABASE/Product_Images/gw-tz5lb/gw-tz5lb_01.png")
IMG_XL25_SIDE = uri("02_PRODUCT_DATABASE/Product_Images/gw-xl2-5lc/gw-xl2-5lc_side_48m.png")
IMG_XL5_SIDE = uri("02_PRODUCT_DATABASE/Product_Images/gw-xl5lb/gw-xl5lb_side_48m.png")
IMG_INVERTER = uri("02_PRODUCT_DATABASE/Product_Images/gw-inverter-tubular/gw-inverter-tubular_01.png")
IMG_SMF = uri("02_PRODUCT_DATABASE/Product_Images/gw-12smf8-ups/gw-12smf8-ups_01.png")
IMG_LITHIUM = uri("02_PRODUCT_DATABASE/Product_Images/gw-lithium-ups-8ah/gw-lithium-ups-8ah_01.png")
IMG_GOLD = uri("02_PRODUCT_DATABASE/Product_Images/gw-gold-14ah/gw-gold-14ah_01.png")

BASE_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body {
  width: 100%; height: 100%; overflow: hidden;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Helvetica Neue', Arial, sans-serif;
  color: #FFFFFF;
  -webkit-font-smoothing: antialiased;
}
.logo-pill {
  display: inline-flex; align-items: center;
  background: rgba(255,255,255,0.95);
  border-radius: 14px;
  padding: 12px 26px;
  box-shadow: 0 12px 32px rgba(0,0,0,0.45), inset 0 0 0 1px rgba(255,255,255,0.8);
}
.logo-pill img { display: block; height: 54px; width: auto; object-fit: contain; }
.kicker {
  font-size: 22px; font-weight: 700; letter-spacing: 0.22em; text-transform: uppercase;
  color: #38BDF8; display: inline-flex; align-items: center; gap: 14px;
}
.kicker::before {
  content: ''; width: 42px; height: 3px; background: linear-gradient(90deg, #1E88FF, #38BDF8); display: inline-block;
}
.accent-bar {
  width: 96px; height: 5px; border-radius: 3px;
  background: linear-gradient(90deg, #0F3D91 0%, #1E88FF 60%, #38BDF8 100%);
}
.glass-card {
  background: linear-gradient(180deg, rgba(11, 31, 58, 0.78) 0%, rgba(5, 12, 24, 0.88) 100%);
  border: 1px solid rgba(203, 213, 225, 0.22);
  border-radius: 22px;
  backdrop-filter: blur(14px);
  box-shadow: 0 24px 60px rgba(0, 0, 0, 0.45);
}
.spec-pill {
  display: inline-flex; align-items: center; gap: 8px;
  background: rgba(15, 61, 145, 0.48);
  border: 1px solid rgba(56, 189, 248, 0.45);
  border-radius: 999px;
  padding: 10px 22px;
  font-size: 21px; font-weight: 600; color: #E2E8F0; letter-spacing: 0.04em;
}
.floor-shadow {
  position: absolute; border-radius: 50%;
  background: radial-gradient(ellipse at center, rgba(0,0,0,0.85) 0%, rgba(0,0,0,0.45) 45%, rgba(0,0,0,0) 75%);
  filter: blur(8px);
}
"""

def render_html(name: str, html_body: str, width: int, height: int, dest_paths: list[Path], quality: int = 94):
    html_file = HTML_DIR / f"{name}.html"
    tmp_png = Path(f"/tmp/goodwin_{name}.png")
    full_html = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><style>{BASE_CSS}
body {{ width:{width}px; height:{height}px; position:relative; background:#05080F; }}
</style></head><body>{html_body}</body></html>"""
    html_file.write_text(full_html)
    cmd = [
        CHROME,
        "--headless=new",
        "--disable-gpu",
        f"--user-data-dir={CHROME_PROFILE}",
        f"--window-size={width},{height}",
        "--force-device-scale-factor=1",
        "--hide-scrollbars",
        f"--screenshot={tmp_png}",
        html_file.resolve().as_uri(),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with Image.open(tmp_png) as im:
        rgb = im.convert("RGB")
        # Ensure exact dimensions
        if rgb.size != (width, height):
            rgb = rgb.resize((width, height), Image.LANCZOS)
        for p in dest_paths:
            p.parent.mkdir(parents=True, exist_ok=True)
            rgb.save(p, "JPEG", quality=quality, subsampling=0, optimize=True)
    tmp_png.unlink(missing_ok=True)
    sz_kb = dest_paths[0].stat().st_size / 1024
    print(f"RENDERED {name}: {width}x{height} -> {dest_paths[0].name} ({sz_kb:.0f} KB)")

# ==============================================================================
# MODULE 1A — AMAZON BRAND STORE HEADER BANNER (3000 x 600)
# ==============================================================================
hero_header_html = f"""
<div style="position:relative;width:3000px;height:600px;overflow:hidden;">
  <img src="{BG_HERO}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 68%;">
  <div style="position:absolute;inset:0;background:linear-gradient(90deg, rgba(5,8,15,0.92) 0%, rgba(7,20,38,0.82) 48%, rgba(7,20,38,0.35) 75%, rgba(5,8,15,0.65) 100%);"></div>
  <div style="position:absolute;top:0;left:0;right:0;height:6px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8,#0F3D91);"></div>

  <!-- Left Content (Center-weighted safe zone starts at x=160) -->
  <div style="position:absolute;left:160px;top:72px;width:1520px;">
    <div style="display:flex;align-items:center;gap:28px;margin-bottom:28px;">
      <div class="logo-pill" style="padding:10px 24px;border-radius:12px;">
        <img src="{LOGO_FULL}" style="height:48px;">
      </div>
      <div class="kicker" style="font-size:20px;">OFFICIAL BRAND STORE · INDIA</div>
    </div>
    <h1 style="font-size:88px;font-weight:900;letter-spacing:-0.02em;line-height:1.02;text-transform:uppercase;color:#FFFFFF;text-shadow:0 8px 30px rgba(0,0,0,0.6);">
      YOUR TRUSTED <span style="color:#38BDF8;">POWER SOURCE.</span>
    </h1>
    <p style="margin-top:20px;font-size:32px;font-weight:500;color:#CBD5E1;letter-spacing:0.01em;">
      Reliable Battery Solutions for Every Journey.
    </p>
    <div style="display:flex;gap:18px;margin-top:28px;">
      <span class="spec-pill">Two-Wheeler VRLA</span>
      <span class="spec-pill">Tall Tubular Inverter</span>
      <span class="spec-pill">SMF &amp; Lithium Backup</span>
    </div>
  </div>

  <!-- Right Hero Authentic Product Composition -->
  <div style="position:absolute;right:150px;bottom:24px;width:1040px;height:550px;display:flex;align-items:flex-end;justify-content:center;">
    <div class="floor-shadow" style="width:760px;height:80px;bottom:14px;left:140px;"></div>
    <img src="{IMG_XL5_SIDE}" style="position:absolute;right:40px;bottom:68px;height:360px;opacity:0.92;filter:drop-shadow(0 22px 35px rgba(0,0,0,0.85)) brightness(0.92);">
    <img src="{IMG_TZ4_SIDE}" style="position:relative;z-index:2;height:465px;margin-right:175px;margin-bottom:14px;filter:drop-shadow(0 28px 42px rgba(0,0,0,0.92));">
  </div>
</div>
"""

# ==============================================================================
# MODULE 1B — FULL-WIDTH HERO SHOWCASE BANNER (3000 x 1200)
# ==============================================================================
hero_full_html = f"""
<div style="position:relative;width:3000px;height:1200px;overflow:hidden;">
  <img src="{BG_HERO}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 58%;">
  <div style="position:absolute;inset:0;background:linear-gradient(95deg, rgba(5,8,15,0.95) 0%, rgba(7,20,38,0.82) 45%, rgba(7,20,38,0.22) 78%, rgba(5,8,15,0.55) 100%);"></div>
  <div style="position:absolute;top:0;left:0;right:0;height:8px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8,#0F3D91);"></div>

  <!-- Left Narrative Block -->
  <div style="position:absolute;left:150px;top:135px;width:1320px;">
    <div style="margin-bottom:40px;">
      <div class="logo-pill">
        <img src="{LOGO_FULL}" style="height:64px;">
      </div>
    </div>
    <div class="kicker" style="margin-bottom:28px;">AUTOMOTIVE &amp; BACKUP POWER ENGINEERING</div>
    <h1 style="font-size:126px;font-weight:900;letter-spacing:-0.025em;line-height:0.98;text-transform:uppercase;">
      YOUR TRUSTED<br><span style="background:linear-gradient(90deg,#FFFFFF 0%,#38BDF8 100%);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">POWER SOURCE.</span>
    </h1>
    <div class="accent-bar" style="margin:40px 0 34px;width:140px;height:6px;"></div>
    <p style="font-size:40px;font-weight:400;line-height:1.38;color:#E2E8F0;max-width:1120px;">
      Reliable Battery Solutions for Every Journey. Engineered with sealed maintenance-free VRLA AGM and tubular technology built for Indian roads and homes.
    </p>
    <div style="display:flex;gap:22px;margin-top:52px;flex-wrap:wrap;">
      <span class="spec-pill" style="font-size:24px;padding:14px 28px;">High Cranking Power</span>
      <span class="spec-pill" style="font-size:24px;padding:14px 28px;">Vibration Resistant</span>
      <span class="spec-pill" style="font-size:24px;padding:14px 28px;">Spill-Proof VRLA</span>
    </div>
  </div>

  <!-- Right Hero Product Trio on Studio Stage -->
  <div style="position:absolute;right:90px;bottom:85px;width:1380px;height:940px;">
    <div class="floor-shadow" style="width:1140px;height:130px;bottom:16px;left:110px;"></div>
    <img src="{IMG_INVERTER}" style="position:absolute;right:40px;bottom:115px;height:660px;opacity:0.94;filter:drop-shadow(0 30px 55px rgba(0,0,0,0.9)) brightness(0.94);">
    <img src="{IMG_SMF}" style="position:absolute;left:45px;bottom:105px;height:430px;opacity:0.95;filter:drop-shadow(0 28px 45px rgba(0,0,0,0.9));">
    <img src="{IMG_TZ4_SIDE}" style="position:absolute;left:240px;bottom:42px;height:620px;z-index:3;filter:drop-shadow(0 38px 65px rgba(0,0,0,0.95));">
    <!-- Subtle Electric Blue Horizon Rim -->
    <div style="position:absolute;left:80px;right:80px;bottom:0;height:3px;background:linear-gradient(90deg,transparent,#1E88FF,#38BDF8,transparent);opacity:0.75;"></div>
  </div>
</div>
"""

# ==============================================================================
# MODULE 2 — BRAND INTRODUCTION (3000 x 1200)
# ==============================================================================
brand_intro_html = f"""
<div style="position:relative;width:3000px;height:1200px;background:linear-gradient(135deg,#05080F 0%,#071426 52%,#0B1F3A 100%);overflow:hidden;">
  <div style="position:absolute;right:-200px;top:-200px;width:1200px;height:1200px;border-radius:50%;background:radial-gradient(circle,rgba(30,136,255,0.18) 0%,rgba(7,20,38,0) 70%);"></div>

  <div style="display:grid;grid-template-columns:1.12fr 1fr;gap:90px;padding:120px 140px;height:100%;align-items:center;">
    <!-- Left Brand Narrative -->
    <div>
      <div class="kicker" style="margin-bottom:28px;">GOODWIN BATTERIES · BRAND STORY</div>
      <h2 style="font-size:108px;font-weight:900;line-height:1.0;letter-spacing:-0.025em;text-transform:uppercase;">
        POWER THAT<br><span style="color:#38BDF8;">NEVER STOPS.</span>
      </h2>
      <div class="accent-bar" style="margin:38px 0 36px;width:120px;"></div>
      <p style="font-size:38px;line-height:1.45;color:#E2E8F0;font-weight:400;margin-bottom:46px;">
        Discover dependable battery solutions engineered for everyday mobility and reliable power. From daily commuter two-wheelers to tall tubular home inverters and SMF backup units, every Goodwin battery is built for Indian roads, heat, and power demands.
      </p>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:28px;">
        <div class="glass-card" style="padding:30px 34px;">
          <div style="font-size:22px;font-weight:700;color:#38BDF8;letter-spacing:0.12em;text-transform:uppercase;margin-bottom:10px;">ENGINEERING FOCUS</div>
          <div style="font-size:30px;font-weight:700;color:#FFFFFF;">Calcium-Tin &amp; VRLA AGM</div>
          <div style="font-size:22px;color:#CBD5E1;margin-top:8px;">Designed for consistent cranking and low self-discharge.</div>
        </div>
        <div class="glass-card" style="padding:30px 34px;">
          <div style="font-size:22px;font-weight:700;color:#38BDF8;letter-spacing:0.12em;text-transform:uppercase;margin-bottom:10px;">QUALITY LAB TESTING</div>
          <div style="font-size:30px;font-weight:700;color:#FFFFFF;">Precision Metallurgy</div>
          <div style="font-size:22px;color:#CBD5E1;margin-top:8px;">Spectrometer lead checks &amp; leak-tested sealed enclosures.</div>
        </div>
      </div>
    </div>

    <!-- Right Authentic Goodwin Media Mosaic -->
    <div style="display:grid;grid-template-rows:1.25fr 1fr;gap:28px;height:940px;">
      <div style="position:relative;border-radius:24px;overflow:hidden;border:1px solid rgba(203,213,225,0.25);box-shadow:0 28px 60px rgba(0,0,0,0.55);">
        <img src="{GAL_INDUSTRIAL}" style="width:100%;height:100%;object-fit:cover;">
        <div style="position:absolute;inset:0;background:linear-gradient(180deg,transparent 45%,rgba(5,8,15,0.92) 100%);"></div>
        <div style="position:absolute;left:36px;bottom:28px;right:36px;">
          <div style="font-size:18px;letter-spacing:0.18em;color:#38BDF8;font-weight:700;text-transform:uppercase;">AUTHENTIC QUALITY LAB</div>
          <div style="font-size:30px;font-weight:700;margin-top:6px;">Optical Emission Spectrometer (OES) Lead Analysis</div>
        </div>
      </div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:28px;">
        <div style="position:relative;border-radius:22px;overflow:hidden;border:1px solid rgba(203,213,225,0.22);">
          <img src="{GAL_ABOUT_NET}" style="width:100%;height:100%;object-fit:cover;">
          <div style="position:absolute;inset:0;background:linear-gradient(180deg,transparent 35%,rgba(5,8,15,0.92) 100%);"></div>
          <div style="position:absolute;left:26px;bottom:22px;right:26px;font-size:24px;font-weight:700;">National Expo Showcase</div>
        </div>
        <div style="position:relative;border-radius:22px;overflow:hidden;border:1px solid rgba(203,213,225,0.22);background:linear-gradient(135deg,#0F3D91 0%,#071426 100%);display:flex;flex-direction:column;align-items:center;justify-content:center;padding:30px;text-align:center;">
          <div class="logo-pill" style="padding:12px 24px;margin-bottom:24px;">
            <img src="{LOGO_FULL}" style="height:44px;">
          </div>
          <div style="font-size:26px;font-weight:800;letter-spacing:0.06em;text-transform:uppercase;color:#FFFFFF;">MAKE IN INDIA</div>
          <div style="font-size:21px;color:#CBD5E1;margin-top:8px;">Multi-category portfolio built for Indian riders &amp; homes</div>
        </div>
      </div>
    </div>
  </div>
</div>
"""

# ==============================================================================
# MODULE 3 — 4 CATEGORY TILES (1500 x 1500 EACH — VERIFIED LIVE INVENTORY)
# ==============================================================================
def make_category_tile(kicker: str, title: str, subtitle: str, specs: list[str], img_uri: str, img_height: int = 720, bottom_offset: int = 120):
    pills = "".join(f'<span class="spec-pill" style="font-size:22px;padding:10px 22px;">{s}</span>' for s in specs)
    return f"""
<div style="position:relative;width:1500px;height:1500px;overflow:hidden;">
  <img src="{BG_PEDESTAL}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;">
  <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(5,8,15,0.88) 0%,rgba(7,20,38,0.35) 38%,rgba(5,8,15,0.18) 72%,rgba(5,8,15,0.88) 100%);"></div>
  <div style="position:absolute;top:0;left:0;right:0;height:8px;background:linear-gradient(90deg,#0F3D91,#1E88FF,#38BDF8);"></div>

  <!-- Top Header -->
  <div style="position:absolute;top:70px;left:85px;right:85px;display:flex;justify-content:space-between;align-items:flex-start;">
    <div>
      <div class="kicker" style="font-size:21px;margin-bottom:18px;">{kicker}</div>
      <h2 style="font-size:74px;font-weight:900;line-height:1.04;letter-spacing:-0.02em;text-transform:uppercase;">{title}</h2>
      <p style="margin-top:16px;font-size:30px;color:#CBD5E1;max-width:980px;line-height:1.35;">{subtitle}</p>
    </div>
    <div class="logo-pill" style="padding:10px 18px;border-radius:12px;">
      <img src="{LOGO_MARK}" style="height:52px;">
    </div>
  </div>

  <!-- Center Authentic Product on Brushed Titanium Plinth -->
  <div style="position:absolute;left:0;right:0;bottom:{bottom_offset}px;height:840px;display:flex;align-items:flex-end;justify-content:center;">
    <div class="floor-shadow" style="width:820px;height:110px;bottom:48px;"></div>
    <img src="{img_uri}" style="position:relative;z-index:2;height:{img_height}px;max-width:1180px;object-fit:contain;margin-bottom:68px;filter:drop-shadow(0 36px 55px rgba(0,0,0,0.92));">
  </div>

  <!-- Bottom Verified Specs Strip -->
  <div style="position:absolute;left:85px;right:85px;bottom:52px;display:flex;justify-content:space-between;align-items:center;">
    <div style="display:flex;gap:16px;flex-wrap:wrap;">{pills}</div>
    <div style="font-size:22px;font-weight:700;letter-spacing:0.14em;color:#38BDF8;text-transform:uppercase;">EXPLORE RANGE →</div>
  </div>
</div>
"""

# ==============================================================================
# MODULE 4 — WHY GOODWIN BATTERIES (3000 x 1200)
# ==============================================================================
why_pillars = [
    ("01", "RELIABLE POWER", "High Cold-Cranking Performance", "Engineered for consistent self-start ignition across Indian summer heat, monsoon moisture, and daily stop-go city rides.",
     '<svg width="56" height="56" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="2"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/></svg>'),
    ("02", "QUALITY-FOCUSED MANUFACTURING", "Precision Grid & Leak Checks", "Built with calcium-tin alloy grids, heavy-duty vibration-resistant casings, and spectrometer-verified raw lead purity.",
     '<svg width="56" height="56" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/></svg>'),
    ("03", "MULTIPLE APPLICATIONS", "Mobility to Home Backup", "Dedicated product lines for Two-Wheelers, Tall Tubular Inverters, SMF/VRLA UPS systems, Lithium backup, and Agro equipment.",
     '<svg width="56" height="56" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="2"><rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2"/><line x1="12" y1="12" x2="12" y2="16"/><line x1="10" y1="14" x2="14" y2="14"/></svg>'),
    ("04", "CUSTOMER SUPPORT", "Transparent Warranty Coverage", "Clear SKU-level warranty plans (12M to 72M across lines) backed by digital serial lookup and nationwide dealer assistance.",
     '<svg width="56" height="56" viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>'),
]
why_cards = "".join(f"""
<div class="glass-card" style="padding:48px 44px;display:flex;flex-direction:column;justify-content:space-between;position:relative;overflow:hidden;">
  <div style="position:absolute;top:0;left:0;right:0;height:5px;background:linear-gradient(90deg,#0F3D91,#38BDF8);"></div>
  <div>
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:36px;">
      <div style="width:92px;height:92px;border-radius:20px;background:rgba(15,61,145,0.45);border:1px solid rgba(56,189,248,0.4);display:flex;align-items:center;justify-content:center;">{icon}</div>
      <div style="font-size:48px;font-weight:900;color:rgba(203,213,225,0.18);letter-spacing:-0.02em;">{num}</div>
    </div>
    <div style="font-size:20px;font-weight:800;letter-spacing:0.16em;color:#38BDF8;text-transform:uppercase;margin-bottom:14px;">{tag}</div>
    <h3 style="font-size:38px;font-weight:800;line-height:1.15;margin-bottom:20px;color:#FFFFFF;">{head}</h3>
    <p style="font-size:25px;line-height:1.48;color:#CBD5E1;">{desc}</p>
  </div>
</div>
""" for num, tag, head, desc, icon in why_pillars)

why_goodwin_html = f"""
<div style="position:relative;width:3000px;height:1200px;background:linear-gradient(180deg,#05080F 0%,#071426 55%,#0B1F3A 100%);padding:100px 130px;display:flex;flex-direction:column;justify-content:space-between;">
  <div style="display:flex;justify-content:space-between;align-items:flex-end;">
    <div>
      <div class="kicker" style="margin-bottom:20px;">THE GOODWIN ADVANTAGE</div>
      <h2 style="font-size:88px;font-weight:900;letter-spacing:-0.02em;text-transform:uppercase;line-height:1.02;">WHY <span style="color:#38BDF8;">GOODWIN BATTERIES</span></h2>
    </div>
    <div class="logo-pill" style="padding:10px 24px;">
      <img src="{LOGO_FULL}" style="height:48px;">
    </div>
  </div>
  <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:36px;height:730px;">
    {why_cards}
  </div>
</div>
"""

# ==============================================================================
# MODULE 5 — APPLICATION SHOWCASE (3000 x 1200 — STRICTLY VERIFIED APPLICATIONS)
# ==============================================================================
apps_data = [
    ("MOTORCYCLES & SCOOTERS", "Commuter bikes & automatic scooters", "GW-TZ4LB · GW-TZ5LB · GW-XL5LB", BG_MOTO, IMG_TZ4_SIDE),
    ("HOME & OFFICE INVERTERS", "Long-duration tall tubular power backup", "GW1500TT · 150Ah / 200Ah / 250Ah", BG_HIGHWAY, IMG_INVERTER),
    ("UPS & STANDBY SECURITY", "Sealed maintenance-free backup power", "GW-12SMF8-UPS · Gold Series 12V", GAL_INDUSTRIAL, IMG_SMF),
    ("AGRO & UTILITY EQUIPMENT", "Agricultural sprayers & E-mobility", "GW-GOLD 14AH · VRLA & Li-Ion Agro", GAL_AGRO, IMG_GOLD),
]
app_cards = "".join(f"""
<div style="position:relative;border-radius:24px;overflow:hidden;border:1px solid rgba(203,213,225,0.24);box-shadow:0 24px 60px rgba(0,0,0,0.55);">
  <img src="{bg}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;">
  <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgba(5,8,15,0.35) 0%,rgba(7,20,38,0.72) 52%,rgba(5,8,15,0.96) 100%);"></div>
  <!-- Authentic Matched Battery Cutout -->
  <div style="position:absolute;top:170px;left:0;right:0;height:360px;display:flex;align-items:center;justify-content:center;">
    <img src="{prod}" style="max-height:330px;max-width:80%;object-fit:contain;filter:drop-shadow(0 24px 36px rgba(0,0,0,0.9));">
  </div>
  <div style="position:absolute;left:36px;right:36px;bottom:36px;">
    <div style="font-size:18px;font-weight:700;letter-spacing:0.16em;color:#38BDF8;text-transform:uppercase;margin-bottom:10px;">VERIFIED APPLICATION</div>
    <h3 style="font-size:36px;font-weight:900;line-height:1.1;margin-bottom:12px;">{title}</h3>
    <p style="font-size:23px;color:#CBD5E1;margin-bottom:18px;">{sub}</p>
    <div style="padding-top:16px;border-top:1px solid rgba(203,213,225,0.2);font-size:20px;font-weight:700;color:#E2E8F0;">{models}</div>
  </div>
</div>
""" for title, sub, models, bg, prod in apps_data)

applications_html = f"""
<div style="position:relative;width:3000px;height:1200px;background:#05080F;padding:95px 130px;display:flex;flex-direction:column;justify-content:space-between;">
  <div style="display:flex;justify-content:space-between;align-items:flex-end;">
    <div>
      <div class="kicker" style="margin-bottom:18px;">ENGINEERED FOR REAL ENVIRONMENTS</div>
      <h2 style="font-size:84px;font-weight:900;letter-spacing:-0.02em;text-transform:uppercase;">BUILT FOR EVERY <span style="color:#38BDF8;">APPLICATION</span></h2>
    </div>
    <div style="font-size:25px;color:#CBD5E1;max-width:860px;text-align:right;">Every Goodwin battery is matched to its exact electrical load, terminal layout, and operating environment.</div>
  </div>
  <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:34px;height:760px;">
    {app_cards}
  </div>
</div>
"""

# ==============================================================================
# MODULE 6 — PRODUCT COLLECTION (3000 x 1200 — VERIFIED TWO-WHEELER PORTFOLIO)
# ==============================================================================
collection_items = [
    ("GW-TZ4LB", "12V · 4Ah @ 20Hr", "113 × 70 × 85 mm · 1.45 kg", "Right Positive (+)", "48* Months Warranty", IMG_TZ4_SIDE),
    ("GW-TZ5LB", "12V · 5Ah @ 20Hr", "113 × 70 × 105 mm · 1.75 kg", "Right Positive (+)", "48* Months Warranty", IMG_TZ5_FRONT),
    ("GW-XL2.5LC", "12V · 2.5Ah @ 20Hr", "80 × 70 × 105 mm · 0.95 kg", "Left Positive (+)", "48* Months Warranty", IMG_XL25_SIDE),
    ("GW-XL5LB", "12V · 5Ah @ 20Hr", "120 × 60 × 130 mm · 1.80 kg", "Right Positive (+)", "48* Months Warranty", IMG_XL5_SIDE),
]
coll_cards = "".join(f"""
<div class="glass-card" style="padding:36px 34px;display:flex;flex-direction:column;justify-content:space-between;background:linear-gradient(180deg,rgba(15,61,145,0.22) 0%,rgba(7,20,38,0.92) 60%,rgba(5,8,15,0.98) 100%);">
  <div style="display:flex;justify-content:space-between;align-items:center;">
    <span style="font-size:19px;font-weight:800;letter-spacing:0.14em;color:#38BDF8;text-transform:uppercase;">VRLA / AGM</span>
    <span style="background:rgba(30,136,255,0.24);border:1px solid rgba(56,189,248,0.5);border-radius:999px;padding:6px 16px;font-size:18px;font-weight:700;color:#FFFFFF;">{warr}</span>
  </div>
  <div style="position:relative;height:390px;display:flex;align-items:center;justify-content:center;margin:14px 0;">
    <div class="floor-shadow" style="width:420px;height:55px;bottom:10px;"></div>
    <img src="{img}" style="position:relative;z-index:2;max-height:355px;max-width:92%;object-fit:contain;filter:drop-shadow(0 22px 34px rgba(0,0,0,0.88));">
  </div>
  <div style="border-top:1px solid rgba(203,213,225,0.2);padding-top:22px;">
    <h3 style="font-size:42px;font-weight:900;letter-spacing:-0.01em;color:#FFFFFF;">{model}</h3>
    <div style="font-size:26px;font-weight:700;color:#38BDF8;margin-top:6px;">{volt_ah}</div>
    <div style="font-size:21px;color:#CBD5E1;margin-top:10px;">{dims}</div>
    <div style="font-size:20px;color:#94A3B8;margin-top:6px;">Polarity: {pol}</div>
  </div>
</div>
""" for model, volt_ah, dims, pol, warr, img in collection_items)

collection_html = f"""
<div style="position:relative;width:3000px;height:1200px;background:linear-gradient(135deg,#05080F 0%,#071426 60%,#0F3D91 130%);padding:90px 130px;display:flex;flex-direction:column;justify-content:space-between;">
  <div style="display:flex;justify-content:space-between;align-items:flex-end;">
    <div>
      <div class="kicker" style="margin-bottom:16px;">TWO-WHEELER FLAGSHIP SERIES</div>
      <h2 style="font-size:84px;font-weight:900;letter-spacing:-0.02em;text-transform:uppercase;">EXPLORE THE <span style="color:#38BDF8;">COLLECTION</span></h2>
    </div>
    <div style="font-size:22px;color:#CBD5E1;">*48 Months Warranty subject to Goodwin terms &amp; conditions. 12M &amp; 18M variants also available.</div>
  </div>
  <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:34px;height:790px;">
    {coll_cards}
  </div>
</div>
"""

# ==============================================================================
# MODULE 7 — BRAND TRUST & QUALITY FOCUS (3000 x 1200)
# ==============================================================================
trust_html = f"""
<div style="position:relative;width:3000px;height:1200px;overflow:hidden;">
  <img src="{BG_HIGHWAY}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;">
  <div style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(5,8,15,0.96) 0%,rgba(7,20,38,0.9) 55%,rgba(7,20,38,0.68) 100%);"></div>

  <div style="position:relative;z-index:2;display:grid;grid-template-columns:1.15fr 0.85fr;gap:80px;padding:115px 140px;height:100%;align-items:center;">
    <div>
      <div class="logo-pill" style="margin-bottom:40px;">
        <img src="{LOGO_FULL}" style="height:56px;">
      </div>
      <div class="kicker" style="margin-bottom:24px;">TRUST &amp; COMMITMENT</div>
      <h2 style="font-size:94px;font-weight:900;line-height:1.02;letter-spacing:-0.025em;text-transform:uppercase;">
        BUILT FOR REAL<br><span style="color:#38BDF8;">INDIAN ROADS.</span>
      </h2>
      <div class="accent-bar" style="margin:36px 0;width:130px;"></div>
      <p style="font-size:35px;line-height:1.46;color:#E2E8F0;max-width:1280px;margin-bottom:46px;">
        Goodwin Batteries focuses on engineering consistency, transparent technical specifications, and dependable customer support—delivering factory-sealed automotive and backup power solutions you can count on every single day.
      </p>
      <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:24px;">
        <div class="glass-card" style="padding:28px 30px;">
          <div style="font-size:20px;font-weight:800;color:#38BDF8;letter-spacing:0.12em;">VERIFIED SPECS</div>
          <div style="font-size:24px;color:#FFFFFF;font-weight:700;margin-top:10px;">Clear Ah, Voltage &amp; Dimensions</div>
        </div>
        <div class="glass-card" style="padding:28px 30px;">
          <div style="font-size:20px;font-weight:800;color:#38BDF8;letter-spacing:0.12em;">FACTORY SEALED</div>
          <div style="font-size:24px;color:#FFFFFF;font-weight:700;margin-top:10px;">Leak-Tested VRLA &amp; Tubular Lines</div>
        </div>
        <div class="glass-card" style="padding:28px 30px;">
          <div style="font-size:20px;font-weight:800;color:#38BDF8;letter-spacing:0.12em;">E-WARRANTY</div>
          <div style="font-size:24px;color:#FFFFFF;font-weight:700;margin-top:10px;">Digital Serial Verification Support</div>
        </div>
      </div>
    </div>

    <div style="display:flex;flex-direction:column;gap:28px;height:940px;justify-content:center;">
      <div style="position:relative;height:460px;border-radius:24px;overflow:hidden;border:1px solid rgba(203,213,225,0.28);box-shadow:0 24px 60px rgba(0,0,0,0.6);">
        <img src="{GAL_ABOUT_HERO}" style="width:100%;height:100%;object-fit:cover;">
        <div style="position:absolute;inset:0;background:linear-gradient(180deg,transparent 45%,rgba(5,8,15,0.92) 100%);"></div>
        <div style="position:absolute;left:32px;bottom:26px;font-size:26px;font-weight:700;">Nationwide Channel Partner Network</div>
      </div>
      <div style="position:relative;height:420px;border-radius:24px;overflow:hidden;border:1px solid rgba(203,213,225,0.28);box-shadow:0 24px 60px rgba(0,0,0,0.6);">
        <img src="{GAL_TWO_WHEELER}" style="width:100%;height:100%;object-fit:cover;">
        <div style="position:absolute;inset:0;background:linear-gradient(180deg,transparent 40%,rgba(5,8,15,0.92) 100%);"></div>
        <div style="position:absolute;left:32px;bottom:26px;font-size:26px;font-weight:700;">Tested Across Challenging Indian Terrains</div>
      </div>
    </div>
  </div>
</div>
"""

# Execute all 11 Brand Store renders!
jobs = [
    ("GOODWIN_BRAND_STORE_HERO_HEADER", hero_header_html, 3000, 600, [
        STORE_DIR / "Hero_Banners/GOODWIN_BRAND_STORE_HERO_HEADER.jpg",
        EXPORT_DIR / "GOODWIN_BRAND_STORE_HERO_HEADER.jpg",
        PENDING_DIR / "GOODWIN_BRAND_STORE_HERO_HEADER.jpg",
    ]),
    ("GOODWIN_BRAND_STORE_HERO", hero_full_html, 3000, 1200, [
        STORE_DIR / "Hero_Banners/GOODWIN_BRAND_STORE_HERO.jpg",
        EXPORT_DIR / "GOODWIN_BRAND_STORE_HERO.jpg",
        PENDING_DIR / "GOODWIN_BRAND_STORE_HERO.jpg",
    ]),
    ("GOODWIN_BRAND_STORE_INTRO", brand_intro_html, 3000, 1200, [
        STORE_DIR / "Brand_Story/GOODWIN_BRAND_STORE_INTRO.jpg",
        EXPORT_DIR / "GOODWIN_BRAND_STORE_INTRO.jpg",
        PENDING_DIR / "GOODWIN_BRAND_STORE_INTRO.jpg",
    ]),
    ("GOODWIN_CAT_TWO_WHEELER", make_category_tile(
        "CATEGORY 01", "TWO-WHEELER<br>BATTERIES",
        "Sealed VRLA AGM power engineered for instant self-start ignition on Indian motorcycles and scooters.",
        ["12V · 2.5Ah to 5Ah", "Spill-Proof VRLA", "12M / 18M / 48M Tiers"],
        IMG_TZ4_SIDE, img_height=690, bottom_offset=135
    ), 1500, 1500, [
        STORE_DIR / "Category_Tiles/GOODWIN_CAT_TWO_WHEELER.jpg",
        EXPORT_DIR / "GOODWIN_CAT_TWO_WHEELER.jpg",
        PENDING_DIR / "GOODWIN_CAT_TWO_WHEELER.jpg",
    ]),
    ("GOODWIN_CAT_INVERTER_TUBULAR", make_category_tile(
        "CATEGORY 02", "INVERTER &amp;<br>TUBULAR",
        "High-capacity tall tubular batteries delivering steady, long-duration power backup for homes and offices.",
        ["12V · 150Ah / 200Ah / 250Ah", "Tall Tubular", "72* Months Warranty"],
        IMG_INVERTER, img_height=760, bottom_offset=115
    ), 1500, 1500, [
        STORE_DIR / "Category_Tiles/GOODWIN_CAT_INVERTER_TUBULAR.jpg",
        EXPORT_DIR / "GOODWIN_CAT_INVERTER_TUBULAR.jpg",
        PENDING_DIR / "GOODWIN_CAT_INVERTER_TUBULAR.jpg",
    ]),
    ("GOODWIN_CAT_VRLA_SMF", make_category_tile(
        "CATEGORY 03", "VRLA &amp; SMF<br>BACKUP",
        "Zero-maintenance sealed batteries engineered for UPS units, emergency lighting, and standby security systems.",
        ["6V / 12V · 4.2Ah to 17Ah", "Deep Cycle SMF", "F1 / F2 Faston"],
        IMG_SMF, img_height=670, bottom_offset=135
    ), 1500, 1500, [
        STORE_DIR / "Category_Tiles/GOODWIN_CAT_VRLA_SMF.jpg",
        EXPORT_DIR / "GOODWIN_CAT_VRLA_SMF.jpg",
        PENDING_DIR / "GOODWIN_CAT_VRLA_SMF.jpg",
    ]),
    ("GOODWIN_CAT_LITHIUM_AGRO", make_category_tile(
        "CATEGORY 04", "LITHIUM &amp;<br>AGRO SERIES",
        "Lightweight Li-Ion UPS backup and heavy-duty Gold Series 14Ah batteries for agricultural sprayers &amp; E-bikes.",
        ["12V · 8Ah Li-Ion / 14Ah Agro", "Fast Recharge", "12 Months Warranty"],
        IMG_LITHIUM, img_height=670, bottom_offset=135
    ), 1500, 1500, [
        STORE_DIR / "Category_Tiles/GOODWIN_CAT_LITHIUM_AGRO.jpg",
        EXPORT_DIR / "GOODWIN_CAT_LITHIUM_AGRO.jpg",
        PENDING_DIR / "GOODWIN_CAT_LITHIUM_AGRO.jpg",
    ]),
    ("GOODWIN_BRAND_STORE_WHY_GOODWIN", why_goodwin_html, 3000, 1200, [
        STORE_DIR / "Brand_Story/GOODWIN_BRAND_STORE_WHY_GOODWIN.jpg",
        EXPORT_DIR / "GOODWIN_BRAND_STORE_WHY_GOODWIN.jpg",
        PENDING_DIR / "GOODWIN_BRAND_STORE_WHY_GOODWIN.jpg",
    ]),
    ("GOODWIN_BRAND_STORE_APPLICATIONS", applications_html, 3000, 1200, [
        STORE_DIR / "Lifestyle_Images/GOODWIN_BRAND_STORE_APPLICATIONS.jpg",
        EXPORT_DIR / "GOODWIN_BRAND_STORE_APPLICATIONS.jpg",
        PENDING_DIR / "GOODWIN_BRAND_STORE_APPLICATIONS.jpg",
    ]),
    ("GOODWIN_BRAND_STORE_COLLECTION", collection_html, 3000, 1200, [
        STORE_DIR / "Product_Collections/GOODWIN_BRAND_STORE_COLLECTION.jpg",
        EXPORT_DIR / "GOODWIN_BRAND_STORE_COLLECTION.jpg",
        PENDING_DIR / "GOODWIN_BRAND_STORE_COLLECTION.jpg",
    ]),
    ("GOODWIN_BRAND_STORE_TRUST", trust_html, 3000, 1200, [
        STORE_DIR / "Brand_Story/GOODWIN_BRAND_STORE_TRUST.jpg",
        EXPORT_DIR / "GOODWIN_BRAND_STORE_TRUST.jpg",
        PENDING_DIR / "GOODWIN_BRAND_STORE_TRUST.jpg",
    ]),
]

for name, html_body, w, h, dests in jobs:
    render_html(name, html_body, w, h, dests)

print(f"\nALL {len(jobs)} BRAND STORE CREATIVES GENERATED SUCCESSFULLY!")
