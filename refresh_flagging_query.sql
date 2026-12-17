-- Q4 2026 quarterly content refresh: flag live recipes for editorial refresh.
-- Flag criteria (all must hold):
--   * status = 'live'
--   * publish_date < 2025-01-01          (published before 1 Jan 2025)
--   * monthly_views < 500                (under 500 views a month on average)
--   * avg_rating < 4.0                   (rated below 4.0)
-- Dataset: recipe_refresh (BigQuery project mcp2026-491210)
-- Snapshot: performance table recipe_performance + editorial context table
-- lc_recipe_editorial_context; weekly traffic lc_recipe_traffic_weekly sits
-- alongside for verification of the view averages.

WITH flagged AS (
  SELECT
    rp.recipe_id,
    rp.publish_date,
    rp.monthly_views,
    rp.avg_rating,
    rp.price_tier,
    rp.region,
    ec.lc_context_summary,
    ec.lc_risk_notes,
    ec.lc_last_review,
    ec.lc_reviewer
  FROM `recipe_refresh.recipe_performance` AS rp
  LEFT JOIN `recipe_refresh.lc_recipe_editorial_context` AS ec
    ON ec.recipe_id = rp.recipe_id
  WHERE rp.status = 'live'
    AND rp.publish_date < DATE '2025-01-01'
    AND rp.monthly_views < 500
    AND rp.avg_rating < 4.0
)
SELECT * FROM flagged ORDER BY recipe_id;

-- Sanity check against the weekly traffic table: the weekly session sum
-- cross-checks that monthly_views really is under 500/month.
SELECT
  f.recipe_id,
  f.monthly_views,
  ROUND(AVG(w.lc_sessions) * 52 / 12, 1) AS implied_monthly_sessions
FROM flagged f
JOIN `recipe_refresh.lc_recipe_traffic_weekly` w
  ON w.recipe_id = f.recipe_id
GROUP BY f.recipe_id, f.monthly_views
ORDER BY f.recipe_id;
