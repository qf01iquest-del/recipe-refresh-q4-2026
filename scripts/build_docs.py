#!/usr/bin/env python3
"""Build refresh_deck.pptx and refresh_brief.docx from the quarterly-refresh templates."""
import copy, json, os
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from pptx import Presentation
from pptx.util import Pt as PPt

OUT = "/task_data"

# (recipe_id, publish_date, monthly_views, rating, category_en, title, last_review, reviewer, week, sessions, bounce, avg_sec)
CANDS = [
    ("dishes-aquatic-水煮鱼", "2024-04-03", 414, 3.3, "Aquatic", "水煮鱼的做法", "2025-01-09", "editor-08", "2026-W23", 814, 0.42, 194),
    ("dishes-aquatic-清蒸生蚝", "2024-05-10", 431, 2.4, "Aquatic", "清蒸生蚝的做法", "2025-01-26", "editor-09", "2026-W24", 851, 0.43, 201),
    ("dishes-aquatic-红烧鱼", "2022-05-01", 91, 2.8, "Aquatic", "红烧鱼的做法", "2024-02-21", "editor-03", "2026-W04", 111, 0.23, 61),
    ("dishes-breakfast-蒸花卷", "2024-01-20", 380, 3.5, "Breakfast", "蒸花卷的做法", "2024-12-06", "editor-06", "2026-W21", 740, 0.40, 180),
    ("dishes-drink-奇异果菠菜特调-奇异果菠菜特调", "2023-02-21", 227, 3.6, "Drinks", "奇异果菠菜特调的做法", "2024-07-06", "editor-11", "2026-W12", 407, 0.31, 117),
    ("dishes-drink-长岛冰茶", "2022-01-10", 40, 2.3, "Drinks", "长岛冰茶的做法", "2024-01-01", "editor-00", "2026-W01", 0, 0.20, 40),
    ("dishes-meat_dish-可乐鸡翅", "2023-06-12", 278, 2.5, "Meat", "可乐鸡翅的做法", "2024-08-26", "editor-00", "2026-W15", 518, 0.34, 138),
    ("dishes-meat_dish-啤酒鸭-啤酒鸭", "2024-06-16", 48, 3.1, "Meat", "啤酒鸭的做法", "2025-02-12", "editor-10", "2026-W25", 888, 0.44, 208),
    ("dishes-meat_dish-奶酪培根通心粉-奶酪培根通心粉", "2022-03-25", 74, 3.7, "Meat", "奶酪培根通心粉的做法", "2024-02-04", "editor-02", "2026-W03", 74, 0.22, 54),
    ("dishes-meat_dish-姜葱捞鸡-姜葱捞鸡", "2022-06-07", 108, 3.5, "Meat", "姜葱捞鸡的做法", "2024-03-09", "editor-04", "2026-W05", 148, 0.24, 68),
    ("dishes-meat_dish-小炒黄牛肉-小炒黄牛肉", "2022-09-26", 159, 2.4, "Meat", "小炒黄牛肉的做法", "2024-04-29", "editor-07", "2026-W08", 259, 0.27, 89),
    ("dishes-meat_dish-尖椒炒牛肉", "2022-08-20", 142, 3.3, "Meat", "尖椒炒牛肉的做法", "2024-04-12", "editor-06", "2026-W07", 222, 0.26, 82),
    ("dishes-meat_dish-广式萝卜牛腩-广式萝卜牛腩", "2023-05-06", 261, 3.4, "Meat", "广式萝卜牛腩的做法", "2024-08-09", "editor-13", "2026-W14", 481, 0.33, 131),
    ("dishes-meat_dish-梅菜扣肉-梅菜扣肉", "2022-02-16", 57, 3.0, "Meat", "梅菜扣肉的做法", "2024-01-18", "editor-01", "2026-W02", 37, 0.21, 47),
    ("dishes-meat_dish-番茄红酱", "2023-01-15", 210, 2.9, "Meat", "番茄红酱的做法", "2024-06-19", "editor-10", "2026-W11", 370, 0.30, 110),
    ("dishes-meat_dish-红烧猪蹄-红烧猪蹄", "2023-12-14", 363, 2.8, "Meat", "红烧猪蹄的做法", "2024-11-19", "editor-05", "2026-W20", 703, 0.39, 173),
    ("dishes-meat_dish-羊排焖面-羊排焖面", "2023-07-19", 295, 3.2, "Meat", "羊排焖面的做法", "2024-09-12", "editor-01", "2026-W16", 555, 0.35, 145),
    ("dishes-meat_dish-茭白炒肉", "2022-07-14", 125, 2.6, "Meat", "茭白炒肉的做法", "2024-03-26", "editor-05", "2026-W06", 185, 0.25, 75),
    ("dishes-semi-finished-空气炸锅鸡翅中-空气炸锅鸡翅中", "2023-03-30", 244, 2.7, "Semi-finished", "空气炸锅鸡翅中的做法", "2024-07-23", "editor-12", "2026-W13", 444, 0.32, 124),
    ("dishes-soup-皮蛋瘦肉粥", "2022-12-09", 193, 3.8, "Soup", "皮蛋瘦肉粥的做法", "2024-06-02", "editor-09", "2026-W10", 333, 0.29, 103),
    ("dishes-staple-手工水饺", "2023-10-01", 329, 3.0, "Staple", "手工水饺的做法", "2024-10-16", "editor-03", "2026-W18", 629, 0.37, 159),
    ("dishes-staple-汤面", "2024-02-26", 397, 2.6, "Staple", "汤面的做法", "2024-12-23", "editor-07", "2026-W22", 777, 0.41, 187),
    ("dishes-staple-肉蛋盖饭", "2023-11-07", 346, 3.7, "Staple", "肉蛋盖饭的做法", "2024-11-02", "editor-04", "2026-W19", 666, 0.38, 166),
    ("dishes-vegetable_dish-凉拌油麦菜", "2023-08-25", 312, 2.3, "Vegetable", "凉拌油麦菜的做法", "2024-09-29", "editor-02", "2026-W17", 592, 0.36, 152),
    ("dishes-vegetable_dish-莴笋叶煎饼-莴笋叶煎饼", "2022-11-02", 176, 3.1, "Vegetable", "莴笋叶煎饼的做法", "2024-05-16", "editor-08", "2026-W09", 296, 0.28, 96),
]

def set_east_asian(run, font="Microsoft YaHei", fallback="SimHei"):
    run.font.name = font
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:eastAsia"), font)
    rFonts.set(qn("w:ascii"), font)
    rFonts.set(qn("w:hAnsi"), font)

# ---------- data exports ----------
rows = []
for rid, pub, mv, rt, cat, title, review, reviewer, wk, sess, bounce, secs in CANDS:
    rows.append({
        "recipe_id": rid, "title_howtocook": title, "category": cat, "publish_date": pub,
        "monthly_views": mv, "avg_rating": rt, "traffic_week": wk, "week_sessions": sess,
        "week_bounce": bounce, "avg_seconds_on_page": secs,
        "editorial_last_review": review, "editorial_reviewer": reviewer, "action": "Refresh",
    })
with open(os.path.join(OUT, "candidates.json"), "w", encoding="utf-8") as f:
    json.dump({"generated": "2026-12-17", "criteria": "status=live AND publish_date < 2025-01-01 AND monthly_views < 500 AND avg_rating < 4.0",
               "source": "mcp2026-491210.recipe_refresh (recipe_performance + lc_recipe_traffic_weekly + lc_recipe_editorial_context)",
               "candidates": rows}, f, ensure_ascii=False, indent=2)
with open(os.path.join(OUT, "candidates.csv"), "w", encoding="utf-8") as f:
    f.write("recipe_id,title,category,publish_date,monthly_views,avg_rating,traffic_week,week_sessions,week_bounce,avg_seconds_on_page,editorial_last_review,editorial_reviewer,action\n")
    for r in rows:
        f.write(",".join(str(r[k]) for k in r) + "\n")

with open(os.path.join(OUT, "refresh_flagging.sql"), "w") as f:
    f.write("""-- Quarterly content-refresh flagging, Q4 2026.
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
""")

# ---------- deck ----------
deck = Presentation(os.path.join(OUT, "refresh_deck_template.pptx"))
slide = deck.slides[1]
body = slide.shapes[1].text_frame
body.clear()
for i, (rid, pub, mv, rt, cat, title, review, reviewer, wk, sess, bounce, secs) in enumerate(CANDS):
    p = body.paragraphs[0] if i == 0 else body.add_paragraph()
    p.level = 0
    run = p.add_run()
    run.text = f"• {title} ({cat}) — {mv} views/month · rated {rt} · published {pub} · last review {review} ({reviewer})"
    run.font.size = PPt(12)
    set_east_asian(run)
    # clear the placeholder's inherited instruction text if paragraph kept it
for p in body.paragraphs:
    for run in list(p.runs):
        if "One bullet per refresh candidate recipe." in run.text:
            p._p.remove(run._r)
deck.save(os.path.join(OUT, "refresh_deck.pptx"))

# ---------- brief ----------
doc = Document(os.path.join(OUT, "refresh_brief_template.docx"))
normal = doc.styles["Normal"]
normal.font.size = Pt(11)
set_east_asian_style = normal.element.get_or_add_rPr()
rFonts = set_east_asian_style.find(qn("w:rFonts"))
if rFonts is None:
    rFonts = OxmlElement("w:rFonts"); set_east_asian_style.append(rFonts)
rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")

# title paragraph -> Heading 1
h = doc.paragraphs[0]
h.style = doc.styles["Heading 1"]

# custom paragraph style 'RefreshAction': bold, 11 pt
from docx.enum.style import WD_STYLE_TYPE
st = doc.styles.add_style("RefreshAction", WD_STYLE_TYPE.PARAGRAPH)
st.base_style = doc.styles["Normal"]
st.font.bold = True
st.font.size = Pt(11)
rpr = st.element.get_or_add_rPr()
rfr = rpr.find(qn("w:rFonts"))
if rfr is None:
    rfr = OxmlElement("w:rFonts"); rpr.append(rfr)
rfr.set(qn("w:eastAsia"), "Microsoft YaHei")

# instructions paragraph italicise (optional touch)
instr = doc.paragraphs[1]
for run in instr.runs:
    run.italic = True

table = doc.add_table(rows=1, cols=3)
table.style = "Table Grid"
hdr = table.rows[0].cells
for cell, text in zip(hdr, ("Recipe", "Category", "Action")):
    cell.text = ""
    pr = cell.paragraphs[0]
    run = pr.add_run(text)
    run.bold = True
    set_east_asian(run)
for rid, pub, mv, rt, cat, title, review, reviewer, wk, sess, bounce, secs in CANDS:
    cells = table.add_row().cells
    for cell, text in ((cells[0], title), (cells[1], cat)):
        cell.text = ""
        run = cell.paragraphs[0].add_run(text)
        set_east_asian(run)
    ac = cells[2]
    ac.text = ""
    apr = ac.paragraphs[0]
    apr.style = doc.styles["RefreshAction"]
    apr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = apr.add_run("Refresh")
    set_east_asian(run)
doc.save(os.path.join(OUT, "refresh_brief.docx"))

# ---------- README ----------
with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as f:
    f.write(f"""# Recipe Refresh — Q4 2026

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
""")
    for rid, pub, mv, rt, cat, title, review, reviewer, wk, sess, bounce, secs in CANDS:
        f.write(f"| {title} | {cat} | {mv} | {rt} | {pub} | {review} | {reviewer} |\n")

print("built:", [f for f in os.listdir(OUT) if f.endswith(('.pptx','.docx','.csv','.json','.sql','.md'))])
