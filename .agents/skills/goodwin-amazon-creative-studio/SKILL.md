---
name: goodwin-amazon-creative-studio
description: >-
  End-to-end Amazon India Brand Store, product listing gallery, and A+ Content
  creative production workflow for Goodwin Batteries. Combines Nexscope Amazon
  Skills with Instagram Agent Skill humanization/hooks and hybrid studio
  compositing that preserves authentic product photography and logos.
---

# Goodwin Amazon Creative Studio Skill

Use this skill whenever designing, generating, scoring, or updating Amazon Brand Store modules, SKU listing galleries, A+ Content, or creative reports for **Goodwin Batteries**.

## Mandatory Pre-Flight Checks
1. Read `AGENTS.md` at the studio root.
2. Load verified SKU facts from `02_PRODUCT_DATABASE/SKU_Master/sku_database.json`. Never invent specs, warranties, or vehicle fitments.
3. Load brand voice rules from `01_BRAND_IDENTITY/Brand_Guidelines/voice.md`.
4. Confirm authentic product PNGs exist in `02_PRODUCT_DATABASE/Product_Images/<slug>/` and official logos exist in `01_BRAND_IDENTITY/Logo/`.

## Production Workflow
1. **Copy Drafting & Humanization:**
   - Draft concise headlines and benefit callouts (mobile-first, ≤ 25 words per slide).
   - Run `python3 research/instagram-agent-skill/skills/ig-human/humanize.py` and `detect.py` to strip AI slop and verify natural brand voice.
   - Score hero hooks using `python3 research/instagram-agent-skill/skills/ig-reel/hookscore.py`.
2. **Visual Generation (Hybrid Compositing):**
   - Generate atmospheric automotive/studio background plates without text or hallucinated batteries.
   - Composite authentic Goodwin product cutouts + authentic Goodwin logo + HTML/CSS vector typography via `scripts/render_creative.py`.
3. **Compliance & Quality Gate:**
   - Run `python3 scripts/compliance_check.py` to validate exact pixel dimensions, sRGB color mode, file size limits, pure white background check on Main Image (`RGB 255,255,255`), and prohibited text/claim audit.
   - Visually inspect every rendered image before moving to `07_APPROVAL/` and `08_FINAL_EXPORTS/`.
4. **Dashboard & Reports Sync:**
   - Update `dashboard/data/studio_state.json` and `09_REPORTS/` after every production batch.
