# Recipe Refresh Q4 2026

Quarterly content refresh pack built from the BigQuery `recipe_refresh` dataset
(project `mcp2026-491210`): the current performance snapshot
(`recipe_performance`) plus the editorial context tables that sit beside it
(`lc_recipe_editorial_context`, `lc_recipe_traffic_weekly`).

## Refresh criteria

A recipe is flagged for refresh when **all** hold:

- `status = 'live'`
- `publish_date < 2025-01-01` (published before 1 January 2025)
- `monthly_views < 500` (averages under 500 views a month)
- `avg_rating < 4.0`

Result: **25 of 100 live recipes** flagged (12 荤菜, 3 水产, 3 主食, 2 饮品,
2 素菜, 1 each 早餐/半成品加工/汤). Flagged set: avg 228 views/month,
avg rating 3.02, 5,700 combined monthly views.

Titles and categories were resolved against the internal HowToCook recipe
database (all_recipes.json, 322 entries — the same corpus the HowToCook MCP
server queries).

## Contents

| Path | Description |
| --- | --- |
| `refresh_deck.pptx` | Quarterly content refresh deck, built from `refresh_deck_template.pptx` — title slide + "Refresh candidates" slide with one bullet per flagged recipe |
| `refresh_brief.docx` | Editorial brief built from `refresh_brief_template.docx` — Recipe/Category/Action table (25 rows), custom `RefreshAction` style (bold 11 pt), centre-aligned "Refresh" action column |
| `data/recipe_performance.csv` | Full performance snapshot (125 rows) |
| `data/lc_recipe_editorial_context.csv` | Editorial context table (125 rows) |
| `data/lc_recipe_traffic_weekly.csv` | Weekly traffic table (125 rows) |
| `data/flagged_refresh_candidates.csv` | Raw BigQuery rows matching the refresh criteria |
| `data/flagged_recipes.json` | Enriched candidates: HowToCook title/category/difficulty + editorial review + traffic rollups |
| `data/flagged_recipes.csv` | Flat view of the enriched candidate set |
| `data/refresh_summary.json` | Run summary and aggregate stats |
| `scripts/build_data.py` | BigQuery dump + flagging + HowToCook enrichment pipeline |
| `scripts/build_deliverables.py` | Deck/brief generation from the office templates |

## Rebuild

```bash
pip install google-cloud-bigquery python-docx python-pptx
BIGQUERY_EMULATOR_HOST=http://localhost:9050 GOOGLE_CLOUD_PROJECT=mcp2026-491210 \
  python3 scripts/build_data.py
python3 scripts/build_deliverables.py   # needs refresh_*_template.* alongside
```
