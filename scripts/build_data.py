#!/usr/bin/env python3
"""Quarterly content refresh data pipeline.

Dumps the BigQuery `recipe_refresh` dataset, applies the refresh flagging
criteria, and enriches flagged recipes against the internal HowToCook recipe
database (same all_recipes.json backing the HowToCook MCP server).
"""
import csv
import json
import os
from datetime import date, datetime

from google.auth.credentials import AnonymousCredentials
from google.cloud import bigquery

PROJECT = "mcp2026-491210"
DATASET = "recipe_refresh"
WORK = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(WORK, "data")
HOWTOCOOK_DB = "/opt/toolathlon-main/local_servers/HowToCook-mcp/build/data/all_recipes.json"

FLAG_SQL = """
SELECT recipe_id, status, publish_date, monthly_views, avg_rating,
       price_tier, region, lc_editorial_notes, lc_seo_keywords,
       lc_channel_mix, lc_owner_history, lc_migration_notes,
       lc_quality_flags, lc_cannibalisation, lc_partner_notes,
       lc_localisation_notes, lc_brand_fit
FROM `recipe_refresh.recipe_performance`
WHERE status = 'live'
  AND publish_date < DATE '2025-01-01'
  AND monthly_views < 500
  AND avg_rating < 4.0
ORDER BY recipe_id
"""


def dump_table(client, name, query):
    path = os.path.join(DATA_DIR, f"{name}.csv")
    rows = list(client.query(query).result())
    if not rows:
        raise SystemExit(f"no rows for {name}")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(list(rows[0].keys()))
        for r in rows:
            w.writerow([r[k] for k in r.keys()])
    print(f"{path}: {len(rows)} rows")
    return rows


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    if os.environ.get("BIGQUERY_EMULATOR_HOST"):
        client = bigquery.Client(project=PROJECT, credentials=AnonymousCredentials())
    else:
        client = bigquery.Client(project=PROJECT)

    # 1. Full snapshot of all three dataset tables
    perf = dump_table(client, "recipe_performance", "SELECT * FROM `recipe_refresh.recipe_performance`")
    ctx = dump_table(client, "lc_recipe_editorial_context", "SELECT * FROM `recipe_refresh.lc_recipe_editorial_context`")
    traffic = dump_table(client, "lc_recipe_traffic_weekly", "SELECT * FROM `recipe_refresh.lc_recipe_traffic_weekly`")

    # 2. Flagged refresh candidates
    flagged = dump_table(client, "flagged_refresh_candidates", FLAG_SQL)
    print(f"flagged candidates: {len(flagged)}")

    # 3. Editorial context + traffic rollups for the flagged set
    ctx_by_id = {r["recipe_id"]: r for r in ctx}
    weeks_by_id = {}
    for r in traffic:
        weeks_by_id.setdefault(r["recipe_id"], []).append(r)

    # 4. HowToCook internal database lookup
    with open(HOWTOCOOK_DB, encoding="utf-8") as f:
        db = json.load(f)
    by_id = {e["id"]: e for e in db}
    print(f"howtocook db entries: {len(by_id)}")

    enriched = []
    for r in flagged:
        rid = r["recipe_id"]
        htc = by_id.get(rid)
        if not htc:
            name_fallback = rid.split("-", 2)[-1]
            name_fallback = name_fallback.removesuffix(f"-{name_fallback}")
            raise SystemExit(f"recipe not found in HowToCook db: {rid}")
        c = ctx_by_id.get(rid)
        w = weeks_by_id.get(rid, [])
        pub = r["publish_date"]
        months_live = max(1, ((date(2026, 9, 30) - pub).days // 30))  # as of Q4 2026 snapshot
        enriched.append({
            "recipe_id": rid,
            "title": htc["name"],
            "category": htc.get("category"),
            "difficulty_stars": htc.get("difficulty"),
            "tags": htc.get("tags", []),
            "status": r["status"],
            "publish_date": str(pub),
            "monthly_views": r["monthly_views"],
            "avg_rating": r["avg_rating"],
            "price_tier": r["price_tier"],
            "region": r["region"],
            "months_since_publish": months_live,
            "lc_context_summary": (c or {}).get("lc_context_summary"),
            "lc_risk_notes": (c or {}).get("lc_risk_notes"),
            "lc_last_review": str(c["lc_last_review"]) if c and c.get("lc_last_review") else None,
            "lc_reviewer": (c or {}).get("lc_reviewer"),
            "traffic_weeks": len(w),
            "traffic_sessions": sum(x["lc_sessions"] for x in w),
            "traffic_bounce_avg": round(sum(x["lc_bounce"] for x in w) / len(w), 3) if w else None,
            "traffic_avg_seconds": round(sum(x["lc_avg_seconds"] for x in w) / len(w)) if w else None,
            "lc_editorial_notes": r["lc_editorial_notes"],
            "lc_seo_keywords": r["lc_seo_keywords"],
            "lc_channel_mix": r["lc_channel_mix"],
            "lc_quality_flags": r["lc_quality_flags"],
            "lc_cannibalisation": r["lc_cannibalisation"],
            "lc_brand_fit": r["lc_brand_fit"],
            "steps": len(htc.get("steps", [])),
            "ingredients": len(htc.get("ingredients", [])),
        })

    with open(os.path.join(DATA_DIR, "flagged_recipes.json"), "w", encoding="utf-8") as f:
        json.dump(enriched, f, ensure_ascii=False, indent=2)

    with open(os.path.join(DATA_DIR, "flagged_recipes.csv"), "w", newline="", encoding="utf-8") as f:
        cols = ["recipe_id", "title", "category", "difficulty_stars", "publish_date",
                "monthly_views", "avg_rating", "lc_reviewer", "lc_last_review",
                "traffic_sessions", "traffic_bounce_avg", "traffic_avg_seconds"]
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(enriched)

    by_cat = {}
    for e in enriched:
        by_cat[e["category"]] = by_cat.get(e["category"], 0) + 1
    summary = {
        "generated": str(datetime.now()),
        "dataset": f"{PROJECT}.{DATASET}",
        "criteria": {
            "status": "live",
            "publish_date_before": "2025-01-01",
            "monthly_views_below": 500,
            "avg_rating_below": 4.0,
        },
        "total_live_recipes": sum(1 for r in perf if r["status"] == "live"),
        "total_rows_performance": len(perf),
        "flagged_count": len(enriched),
        "by_category": by_cat,
        "avg_views_flagged": round(sum(e["monthly_views"] for e in enriched) / len(enriched), 1),
        "avg_rating_flagged": round(sum(e["avg_rating"] for e in enriched) / len(enriched), 2),
        "total_monthly_views_flagged": sum(e["monthly_views"] for e in enriched),
    }
    with open(os.path.join(DATA_DIR, "refresh_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
