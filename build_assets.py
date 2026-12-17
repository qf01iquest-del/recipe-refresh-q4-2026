#!/usr/bin/env python3
"""Build refresh_deck.pptx and refresh_brief.docx from templates per the
template instructions, using refresh_candidates.json (BigQuery performance
snapshot + editorial context joined to HowToCook titles/categories)."""

import json
import shutil
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt
from pptx import Presentation
from pptx.util import Inches, Pt as PPt

WS = Path("/task_data")
candidates = json.loads((WS / "refresh_candidates.json").read_text(encoding="utf-8"))
# deterministic order: category, then title
candidates.sort(key=lambda c: (c["htc_category"], c["htc_name"]))

# ---------------------------------------------------------------- deck
prs = Presentation(WS / "refresh_deck_template.pptx")
slide = prs.slides[1]
body = next(sh for sh in slide.shapes if sh.is_placeholder
            and sh.placeholder_format.idx == 1)
tf = body.text_frame
tf.clear()
for i, c in enumerate(candidates):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    p.text = (f"{c['htc_name']} — {c['htc_category']} "
              f"({c['monthly_views']} views/mo, rating {c['avg_rating']})")
    p.font.size = PPt(11)
    p.space_after = PPt(1)
prs.save(WS / "refresh_deck.pptx")
print(f"wrote refresh_deck.pptx with {len(candidates)} bullets")

# ---------------------------------------------------------------- brief
shutil.copy(WS / "refresh_brief_template.docx", WS / "refresh_brief.docx")
doc = Document(WS / "refresh_brief.docx")

style = doc.styles.add_style("RefreshAction", WD_STYLE_TYPE.PARAGRAPH)
style.base_style = doc.styles["Normal"]
style.font.bold = True
style.font.size = Pt(11)

table = doc.add_table(rows=1, cols=3)
table.style = "Table Grid"
hdr = table.rows[0].cells
for cell, title in zip(hdr, ("Recipe", "Category", "Action")):
    cell.text = title
    for para in cell.paragraphs:
        for run in para.runs:
            run.font.bold = True

for c in candidates:
    row = table.add_row().cells
    row[0].text = c["htc_name"]
    row[1].text = c["htc_category"]
    action_para = row[2].paragraphs[0]
    action_para.style = doc.styles["RefreshAction"]
    action_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    action_run = action_para.add_run("Refresh")
    action_run.bold = True
    action_run.font.size = Pt(11)

doc.save(WS / "refresh_brief.docx")
print(f"wrote refresh_brief.docx with {len(candidates)} table rows")

# ------------------------------------------------------- verification
d = Presentation(WS / "refresh_deck.pptx")
body_sh = next(sh for sh in d.slides[1].shapes
               if sh.is_placeholder and sh.placeholder_format.idx == 1)
n_bullets = len(body_sh.text_frame.paragraphs)
print("VERIFY deck: slide2 bullets =", n_bullets,
      "| first =", body_sh.text_frame.paragraphs[0].text,
      "| last =", body_sh.text_frame.paragraphs[-1].text)

doc2 = Document(WS / "refresh_brief.docx")
t = doc2.tables[0]
print("VERIFY brief: rows =", len(t.rows), "cols =", len(t.columns),
      "| header =", [c.text for c in t.rows[0].cells],
      "| row1 =", [c.text for c in t.rows[1].cells],
      "| rowN =", [c.text for c in t.rows[-1].cells])
action_cell = t.rows[1].cells[2].paragraphs[0]
print("  Action style:", action_cell.style.name,
      "| align:", action_cell.alignment,
      "| bold:", action_cell.runs[0].bold,
      "| size:", action_cell.runs[0].font.size)
styles = [s.name for s in doc2.styles]
print("  RefreshAction in styles:", "RefreshAction" in styles)
