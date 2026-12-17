# GOODWIN BATTERIES — AMAZON CREATIVE STUDIO (`AGENTS.md`)

This document defines the mandatory operating system for every AI creative agent working inside `GOODWIN-AMAZON-CREATIVE-STUDIO/`.

## 1. Mission & Brand Anchor
- **Brand:** GOODWIN BATTERIES (`https://goodwinbatteries.in/`)
- **Primary Tagline:** `Your Trusted Power Source.`
- **Secondary Brand Message:** `Power That Never Stops.`
- **Target Marketplace:** Amazon India (`amazon.in`)
- **Strategic Goal:** Build a cohesive, conversion-engineered Amazon Brand Store, product listing galleries (7–9 images per SKU), and A+ Content that compete visually with Amaron and Exide—without copying any competitor IP, layouts, colors, or copy.

---

## 2. Installed & Adapted Skill Ecosystem (Antigravity Format)

Original upstream repositories are preserved untouched inside `research/`:
- `research/instagram-agent-skill/` — Creative hooks (`skills/ig-reel/hooks.json`, `hookscore.py`), swipe-file research (`swipe.py`), carousel pacing (`ig-carousel`), brand voice template (`templates/voice.md`), and the 5-check AI slop humanizer (`skills/ig-human/humanize.py`, `detect.py`, `slop.json`).
- `research/Amazon-Skills/` — Amazon Storefront Design, Listing Images, Product Photography, A+ Content, Enhanced Brand Content, Product Compliance, Competitor Analysis, Keyword Research, Listing Optimization, and Brand Registry.

### Antigravity Adaptation Rules
- Claude-specific slash commands (`/ig-human`, `/ig-carousel`, `npx skills add ...`) do **not** run natively in Antigravity.
- Adapted workspace skills live in `.agents/skills/` (Antigravity's auto-discovered workspace customization root) and invoke the zero-dependency Python tools directly via `python3`:
  - **Humanize copy:** `python3 research/instagram-agent-skill/skills/ig-human/humanize.py <draft.txt> --report`
  - **Score copy (must PASS ≥ 70, no check < 55):** `python3 research/instagram-agent-skill/skills/ig-human/detect.py <file.txt>`
  - **Score headlines/hooks:** `python3 research/instagram-agent-skill/skills/ig-reel/hookscore.py <hooks.txt>`
- Always load `01_BRAND_IDENTITY/Brand_Guidelines/voice.md` before writing any Brand Store, Listing Infographic, or A+ copy.

---

## 3. Non-Negotiable Rules (Auto-Reject Triggers)

### A. Zero Fabrication Rule
NEVER invent or assume:
- Product specifications (voltage, Ah capacity, CCA, dimensions, weight, terminal layout)
- Warranty terms or free-replacement / pro-rata splits
- Certifications (ISO, BIS, ARAI, RoHS) unless verified in official Goodwin documentation
- Vehicle compatibility lists not confirmed on `goodwinbatteries.in` or by the client
- Company history, customer counts, awards, ratings, or performance statistics

If a required field is missing, record it in `02_PRODUCT_DATABASE/SKU_Master/missing_specs_approval_queue.md` and flag it for approval.

### B. Product & Logo Preservation Rule
- **Original Goodwin Logo (`01_BRAND_IDENTITY/Logo/Goodwin_Logo_Full.png` & `Goodwin_Logo_Mark.png`):**
  - Never redesign, redraw, recolor inconsistently, stretch, or misspell.
  - Maintain clear space ≥ 0.5× logo height on all sides.
- **Original Goodwin Battery Product Photos (`02_PRODUCT_DATABASE/Product_Images/`):**
  - NEVER allow generative AI to hallucinate, alter, or re-render the battery label, logo, terminal layout, proportions, casing color, or printed specifications.
  - **Mandatory Production Route (Hybrid Studio Compositing):**
    1. Generate bespoke automotive environments, studio backdrops, and cinematic lighting plates separately (without baking text or fake batteries).
    2. Composite the **exact original Goodwin product photograph** and **exact original Goodwin logo** onto the backdrop with realistic grounded contact shadows and crisp agency typography via `scripts/render_creative.py` (Headless Chrome + Pillow pipeline).
    3. Reject any creative where the battery looks altered, warped, or unreadable.

### C. Amazon Seller Central Compliance Rules
- **Main Product Image (Image 1):** Pure white background (`RGB 255, 255, 255`), product fills ~85% of frame, min `2000×2000px` (zoom-enabled), sRGB JPEG/PNG, ZERO text, ZERO badges, ZERO watermarks, ZERO extra props.
- **Secondary Listing Images (Images 2–9):** `2000×2000px` sRGB JPEG, mobile-legible typography (≥ 24pt equivalent), one clear message per slide, zero prohibited claims ("Best Seller", "Cheapest", "Free Shipping", unverified badges, external URLs, QR codes).
- **Amazon Brand Store:**
  - Hero Header Banner: `3000×600px` (center-safe focal zone for mobile responsive crop)
  - Full-Width Section Banners: `3000×1200px` or `2000×800px`
  - Category & Application Tiles: `1500×1500px` (1:1) or `1500×750px` (2:1)
- **Amazon A+ Content:**
  - Standard Basic A+ Banner: `970×600px` (max width 970px)
  - Premium A+ Full-Width Banner: `1464×600px`
  - Brand Story Background: `1464×625px`
  - Comparison Module Icons/Cards: `300×300px` / `150×300px`
  - All files under `2 MB` (A+) / `10 MB` (Listing), sRGB color space.

---

## 4. Brand Visual Identity System
- **Primary Palette:**
  - Deep Navy: `#071426`
  - Royal Blue: `#0F3D91`
  - Electric Blue: `#1E88FF` / `#38BDF8`
  - Obsidian Black: `#05080F`
  - Metallic Silver: `#CBD5E1` / `#E2E8F0`
  - Pure White: `#FFFFFF`
- **Typography:** Clean geometric/industrial sans-serif (`Montserrat` / `Inter` / `Helvetica Neue` / `SF Pro Display` bold condensed headers with high-contrast clean body copy).
- **Tone:** Confident, engineering-led, practical, human, Indian automotive market fluent—never loud poster clutter or AI marketing buzzwords.

---

## 5. Creative Quality Scoring Rubric (100 Points)

Every creative asset MUST be scored before export:

| Parameter | Weight | Pass Requirement |
|---|---:|---|
| Product Accuracy | 25 | Must be ≥ 23 (any product alteration = **AUTO-REJECT**) |
| Visual Quality | 20 | Studio lighting, depth, crisp shadows, zero artifacts |
| Brand Consistency | 15 | Matches Goodwin Navy/Royal/Electric Blue/Silver system + original logo |
| Amazon Compliance | 15 | Must be 15/15 (any policy violation = **AUTO-REJECT**) |
| Conversion Communication | 15 | Answers a real buyer question in < 3 seconds |
| Typography & Layout | 10 | Mobile-readable hierarchy, generous whitespace, zero clipped text |
| **TOTAL** | **100** | **90–100: Approved / Excellent · 80–89: Good (minor polish) · 70–79: Revise · <70: Reject** |

---

## 6. Continuous Agent Production Loop

Repeat for every eligible SKU:
```
RESEARCH → ANALYZE → PLAN → DESIGN → GENERATE → REVIEW → IMPROVE → EXPORT → REPORT
```

1. Check verified product assets & specs in `02_PRODUCT_DATABASE/SKU_Master/`.
2. Log missing specs / ASINs in `missing_specs_approval_queue.md` and proceed with eligible SKUs.
3. Develop 3 creative concepts in `06_CREATIVE_RESEARCH/Creative_Concepts/`.
4. Generate lighting/environment plates + composite authentic product photography & logo into `03_BRAND_STORE/`, `04_LISTING_IMAGES/<SKU>/`, and `05_A_PLUS_CONTENT/`.
5. Run automated compliance & technical validator (`scripts/compliance_check.py`) + visual inspection.
6. Score out of 100, log revision history, move to `07_APPROVAL/Pending/` (or `Approved/` / `Rejected/`), and save final Amazon-ready exports into `08_FINAL_EXPORTS/`.
7. Update `09_REPORTS/` and refresh live dashboard state (`dashboard/data/studio_state.json`).
8. **Never publish to Amazon Seller Central or overwrite approved creatives without archiving previous versions.**
