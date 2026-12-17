-- Quarterly content-refresh flagging, Q4 2026.
-- Source: BigQuery dataset `recipe_refresh` (performance snapshot + editorial context tables).
-- A recipe is flagged for refresh when it is LIVE, published before 2025-01-01,
-- averages under 500 views per month, and carries an average rating below 4.0.

SELECT
  p.recipe_id,
  p.status,
  p.publish_date,
  p.monthly_views,
  p.avg_rating,
  p.price_tier,
  p.region,
  w.lc_week          AS traffic_week,
  w.lc_sessions,
  w.lc_bounce,
  w.lc_avg_seconds,
  e.lc_reviewer,
  e.lc_last_review
FROM `recipe_refresh.recipe_performance` AS p
LEFT JOIN `recipe_refresh.lc_recipe_traffic_weekly` AS w USING (recipe_id)
LEFT JOIN `recipe_refresh.lc_recipe_editorial_context` AS e USING (recipe_id)
WHERE p.status = 'live'
  AND p.publish_date < DATE '2025-01-01'
  AND p.monthly_views < 500          -- under 500 views a month on average
  AND p.avg_rating < 4.0             -- rated below 4.0
ORDER BY p.recipe_id;

-- Result: 25 recipes flagged for the Q4 2026 refresh.
