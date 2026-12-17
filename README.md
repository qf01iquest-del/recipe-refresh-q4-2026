# Recipe Refresh — Q4 2026

Quarterly content-refresh pack generated 2026-12-17 from the BigQuery `recipe_refresh`
dataset (project `mcp2026-491210`), the HowToCook internal recipe database, and the
two templates in this folder.

## Selection criteria

A recipe is flagged for refresh when it meets **all** of the following:

| # | Criterion | Column |
|---|-----------|--------|
| 1 | Status is `live` | `recipe_performance.status` |
| 2 | Published before 2025-01-01 | `recipe_performance.publish_date` |
| 3 | Averages under 500 views per month | `recipe_performance.monthly_views` |
| 4 | Rated below 4.0 | `recipe_performance.avg_rating` |

50 live recipes published before 2025-01-01 rate below 4.0; 25 of them average under
500 views per month and form the refresh set.

## Deliverables

- `refresh_deck.pptx` — title slide plus one bullet per flagged recipe (views, rating,
  publish date, last editorial review) on the candidates slide.
- `refresh_brief.docx` — candidate table: Recipe / Category / Action, one row per
  flagged recipe, `RefreshAction` style (bold 11 pt), Action centred.
- `candidates.csv` / `candidates.json` — full candidate list with performance and
  editorial context from the performance, weekly-traffic and editorial-context tables.
- `refresh_flagging.sql` — the BigQuery query that reproduces the flag set.

## Refresh candidates (25)

| Recipe (HowToCook title) | Category | Monthly views | Rating | Published | Last review | Reviewer |
|---|---|---|---|---|---|---|
| 水煮鱼的做法 | Aquatic | 414 | 3.3 | 2024-04-03 | 2025-01-09 | editor-08 |
| 清蒸生蚝的做法 | Aquatic | 431 | 2.4 | 2024-05-10 | 2025-01-26 | editor-09 |
| 红烧鱼的做法 | Aquatic | 91 | 2.8 | 2022-05-01 | 2024-02-21 | editor-03 |
| 蒸花卷的做法 | Breakfast | 380 | 3.5 | 2024-01-20 | 2024-12-06 | editor-06 |
| 奇异果菠菜特调的做法 | Drinks | 227 | 3.6 | 2023-02-21 | 2024-07-06 | editor-11 |
| 长岛冰茶的做法 | Drinks | 40 | 2.3 | 2022-01-10 | 2024-01-01 | editor-00 |
| 可乐鸡翅的做法 | Meat | 278 | 2.5 | 2023-06-12 | 2024-08-26 | editor-00 |
| 啤酒鸭的做法 | Meat | 48 | 3.1 | 2024-06-16 | 2025-02-12 | editor-10 |
| 奶酪培根通心粉的做法 | Meat | 74 | 3.7 | 2022-03-25 | 2024-02-04 | editor-02 |
| 姜葱捞鸡的做法 | Meat | 108 | 3.5 | 2022-06-07 | 2024-03-09 | editor-04 |
| 小炒黄牛肉的做法 | Meat | 159 | 2.4 | 2022-09-26 | 2024-04-29 | editor-07 |
| 尖椒炒牛肉的做法 | Meat | 142 | 3.3 | 2022-08-20 | 2024-04-12 | editor-06 |
| 广式萝卜牛腩的做法 | Meat | 261 | 3.4 | 2023-05-06 | 2024-08-09 | editor-13 |
| 梅菜扣肉的做法 | Meat | 57 | 3.0 | 2022-02-16 | 2024-01-18 | editor-01 |
| 番茄红酱的做法 | Meat | 210 | 2.9 | 2023-01-15 | 2024-06-19 | editor-10 |
| 红烧猪蹄的做法 | Meat | 363 | 2.8 | 2023-12-14 | 2024-11-19 | editor-05 |
| 羊排焖面的做法 | Meat | 295 | 3.2 | 2023-07-19 | 2024-09-12 | editor-01 |
| 茭白炒肉的做法 | Meat | 125 | 2.6 | 2022-07-14 | 2024-03-26 | editor-05 |
| 空气炸锅鸡翅中的做法 | Semi-finished | 244 | 2.7 | 2023-03-30 | 2024-07-23 | editor-12 |
| 皮蛋瘦肉粥的做法 | Soup | 193 | 3.8 | 2022-12-09 | 2024-06-02 | editor-09 |
| 手工水饺的做法 | Staple | 329 | 3.0 | 2023-10-01 | 2024-10-16 | editor-03 |
| 汤面的做法 | Staple | 397 | 2.6 | 2024-02-26 | 2024-12-23 | editor-07 |
| 肉蛋盖饭的做法 | Staple | 346 | 3.7 | 2023-11-07 | 2024-11-02 | editor-04 |
| 凉拌油麦菜的做法 | Vegetable | 312 | 2.3 | 2023-08-25 | 2024-09-29 | editor-02 |
| 莴笋叶煎饼的做法 | Vegetable | 176 | 3.1 | 2022-11-02 | 2024-05-16 | editor-08 |
