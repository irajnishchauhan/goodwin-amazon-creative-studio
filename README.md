# GOODWIN BATTERIES — Amazon Brand Store Creative Studio

Complete, repeatable AI-assisted Amazon India Brand Store, Product Listing Gallery, and A+ Content creative production system for **GOODWIN BATTERIES** (`https://goodwinbatteries.in/`).

## What's Inside
- **[`AGENTS.md`](./AGENTS.md)** — Central operating manual, brand design system, product preservation rules, Amazon compliance guardrails, and 100-point quality rubric.
- **[`.agents/skills/goodwin-amazon-creative-studio/SKILL.md`](./.agents/skills/goodwin-amazon-creative-studio/SKILL.md)** — Antigravity-native workspace skill.
- **`01_BRAND_IDENTITY/`** — Official Goodwin Batteries logos, voice profile, color tokens, and visual guidelines.
- **`02_PRODUCT_DATABASE/`** — Verified 30-SKU master database (`JSON`, `CSV`, `Markdown`), `SKU_001` (`GW-TZ4LB`) verified spec sheet, authentic downloaded product PNGs, and missing-specs approval queue.
- **`03_BRAND_STORE/` & `08_FINAL_EXPORTS/Amazon_Store/`** — Complete 7-module Amazon Brand Store (**11** final Amazon-compliant sRGB JPGs: Hero Header `3000×600`, Full Hero `3000×1200`, Brand Intro, 4 Category Tiles `1500×1500`, Why Goodwin, Applications, Collection, Brand Trust).
- **`04_LISTING_IMAGES/` & `08_FINAL_EXPORTS/Listing_Images/`** — Complete 9-image listing galleries (`2000×2000` sRGB JPGs, including strict Pure White `RGB(255,255,255)` Main Images) for **all 30/30 verified Goodwin SKUs (270 listing images total)**.
- **`05_A_PLUS_CONTENT/` & `08_FINAL_EXPORTS/A_Plus_Content/`** — Complete 7-module Amazon A+ Content suites (`1464×625` & `1464×600`, all `< 200 KB`) for **all 30/30 verified Goodwin SKUs (210 A+ modules total)**.
- **`06_CREATIVE_RESEARCH/`** — Amazon India competitor benchmark (Amaron & Exide), website audit archive, and creative concepts.
- **`07_APPROVAL/` & `09_REPORTS/`** — Approval queues (`Pending/`, `Approved/`, `Rejected/`), full compliance audit report (**491/491 PASS**, **97.2/100** avg score), production summary, and 30/30 SKU completion tracker.
- **`dashboard/`** — Live, editable local Creative Production Dashboard (`python3 dashboard/server.py` → `http://localhost:8787`).
- **`scripts/` & `templates/`** — Reusable studio rendering pipelines, compliance/scoring engine, cinematic lighting backdrops, and editable HTML source files for every creative.
- **`research/`** — Preserved upstream repositories (`instagram-agent-skill` and `Amazon-Skills`) linked as Git submodules.

## Quick Start
```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

# Launch the live editable Creative Studio Dashboard
.venv/bin/python3 dashboard/server.py
# Open http://localhost:8787
```
