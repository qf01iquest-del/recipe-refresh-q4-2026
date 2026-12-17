#!/usr/bin/env python3
"""Build refresh_deck.pptx and refresh_brief.docx from the Q4 2026 templates.

Template instructions followed:
  deck  - slide 1 content placeholder: one bullet per refresh candidate recipe.
  brief - table with columns Recipe / Category / Action, one row per candidate,
          custom paragraph style 'RefreshAction' (bold, 11 pt) on Action
          entries, Action column centre-aligned, action value 'Refresh'.
"""
import json
import os

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt
from pptx import Presentation
from pptx.util import Inches, Pt as PPt

WORK = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(WORK)  # /task_data

with open(os.path.join(WORK, "data", "flagged_recipes.json"), encoding="utf-8") as f:
    candidates = json.load(f)

# ---------------------------------------------------------------- deck --------
deck = Presentation(os.path.join(OUT, "refresh_deck_template.pptx"))

title_slide = deck.slides[0]
title_slide.shapes.title.text = "Quarterly Content Refresh"
title_slide.placeholders[1].text = "Q4 2026 — refresh candidates for editorial review"

body = deck.slides[1]
body.shapes.title.text = "Refresh candidates"
tf = body.placeholders[1].text_frame
tf.clear()
for i, c in enumerate(candidates):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    p.text = f"{c['title']} ({c['category']})"
    p.font.size = PPt(12)
    p.space_after = PPt(2)

deck.save(os.path.join(OUT, "refresh_deck.pptx"))
print(f"refresh_deck.pptx: {len(candidates)} bullets on slide 2")

# --------------------------------------------------------------- brief --------
doc = Document(os.path.join(OUT, "refresh_brief_template.docx"))

style = doc.styles.add_style("RefreshAction", WD_STYLE_TYPE.PARAGRAPH)
style.base_style = doc.styles["Normal"]
style.font.bold = True
style.font.size = Pt(11)

table = doc.add_table(rows=1, cols=3)
table.style = "Table Grid"
table.alignment = WD_TABLE_ALIGNMENT.CENTER

hdr = table.rows[0].cells
for cell, label in zip(hdr, ("Recipe", "Category", "Action")):
    para = cell.paragraphs[0]
    run = para.add_run(label)
    run.bold = True
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER

for c in candidates:
    row = table.add_row().cells
    row[0].paragraphs[0].add_run(c["title"])
    row[1].paragraphs[0].add_run(c["category"])
    para = row[2].paragraphs[0]
    para.style = style
    para.add_run("Refresh")
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.save(os.path.join(OUT, "refresh_brief.docx"))
print(f"refresh_brief.docx: table {len(table.rows)}x3, style 'RefreshAction' bold 11pt")
