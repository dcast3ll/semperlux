---
name: semperlux-ui
description: "Trigger: SemperLux UI, template, CSS, tokens, copy. Edit SemperLux pages with project tokens, formal tone, and data rules."
license: "UNLICENSED"
metadata:
  author: "dcast3ll"
  version: "1.0"
---

# SemperLux UI

## Activation Contract
Load before changing anything under `templates/`, `static/css/app.css`, visible Spanish copy, or the public page/API contract.

## Hard Rules
- Use native modern CSS in `static/css/app.css` only. Keep `@layer reset, tokens, base, layout, components, utilities;` and define or reuse tokens in `@layer tokens` before component rules; never add a CSS framework or build step.
- Never hardcode product data or read CSV/JSON in templates; use `catalog.py` and the dicts it returns.
- Keep formal "usted" Spanish, complete sentences and positive framing; no cart, checkout, payments or forms.
- Keep one `h1` per page, landmarks, skip link, visible `:focus-visible`, image `alt`, and `lang="es"`.
- Never lazy-load the main product image; `fetchpriority="high"` belongs on that image only. Below-the-fold images use `loading="lazy"` alone.
- Never edit `data/products.json` by hand.

## Decision Gates
| Situation | Action |
| --- | --- |
| New color, size, radius or spacing | Add or reuse a token in `@layer tokens` first. |
| New or changed visible copy | Check S6 in `specifications.md`; update template, tests and spec when the owner approves a requirement change. |
| SKU, price, category, leader or note change | Edit `data/categories.json`, `data/content.json` or `data/editorial.json`, then run `python scripts\build_data.py`. |
| HTML/CSS pattern question | Load `modern-web-guidance`, run `search` then `retrieve`, and follow its fallback rules. |

## Execution Steps
1. Read `AGENTS.md` and the relevant `specifications.md` sections (S1–S13).
2. Load `modern-web-guidance` before choosing HTML/CSS patterns.
3. Change tokens first, then layout/component rules and templates.
4. Rebuild data only if data changed; run `.\.venv\Scripts\python -m pytest -q`.
5. Check the result at 320, 360, 768 and 1280 px with no horizontal overflow.

## Output Contract
Report files changed, commands run and their observed results, specs (S#) covered, and a final `Risk:` line naming anything not verified.

## References
- `specifications.md` — specs S1–S13, tokens (§5), tasks T1–T9.
- `AGENTS.md` — project rules and Baseline target.
