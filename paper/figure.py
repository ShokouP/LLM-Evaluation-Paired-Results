"""Render the two feasible tests around the cutoff and the full p-value series.
Optional build dependency: ReportLab. The prebuilt figure is included in the source package.
"""

import csv
from fractions import Fraction
from pathlib import Path

import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

folder = Path(__file__).resolve().parent
source = folder.parent / "results" / "possible_pairs.csv"
with source.open(encoding="utf-8-sig") as f:
    series = {
        int(r["H"]): float(Fraction(r["p_fraction"]))
        for r in csv.DictReader(f)
        if r["A"] == "DISC" and r["B"] == "Self-Refine"
    }
assert list(series) == list(range(8, 55, 2)) and series[12] < 0.05 < series[14]
for label, name in [("body", "Vera.ttf"), ("strong", "VeraBd.ttf")]:
    pdfmetrics.registerFont(
        TTFont(label, str(Path(reportlab.__file__).parent / "fonts" / name))
    )
c = canvas.Canvas(str(folder / "discordance.pdf"), pagesize=(520, 176), invariant=True)
c.setTitle("Exact paired tests compatible with an eight-item gap")
c.setAuthor("Shokou")
ink, blue, quiet, pale, orange, grid = [
    HexColor(t)
    for t in ["#162e43", "#12685F", "#496377", "#EFF6F5", "#AA451B", "#CBD8DD"]
]


def label(x, y, t, size=10, font="body", color=ink, align="left"):
    c.setFont(font, size)
    c.setFillColor(color)
    {"left": c.drawString, "right": c.drawRightString, "center": c.drawCentredString}[
        align
    ](x, y, t)


def line(x, y, x2, y2, color=grid, weight=0.65):
    c.setStrokeColor(color)
    c.setLineWidth(weight)
    c.line(x, y, x2, y2)


xx = lambda h: 35 + (h - 8) * 6.28
yy = lambda p: 34 + p * 318
label(0, 161, "Two-sided exact p", 10, "strong")
for k in [0, 0.05, 0.1, 0.2, 0.3]:
    y = yy(k)
    color = orange if k == 0.05 else quiet
    label(27, y - 3.2, format(k, ".2f"), 9, "body", color, "right")
    if k == 0.05:
        c.setDash(3, 2)
    line(32, y, 327, y, orange if k == 0.05 else grid, 1 if k == 0.05 else 0.5)
    c.setDash()
for h in [8, 14, 22, 30, 38, 46, 54]:
    label(xx(h), 19, str(h), 9, "body", quiet, "center")
for h, p in series.items():
    c.setFillColor(blue if p < 0.05 else ink)
    c.circle(xx(h), yy(p), 2.85 if h in (12, 14) else 2.35, fill=1, stroke=0)
label(
    180,
    3,
    "Items answered correctly by only one method (H)",
    9.5,
    "body",
    ink,
    "center",
)
c.setFillColor(pale)
c.roundRect(348, 6, 172, 161, 7, fill=1, stroke=0)
label(360, 146, "Same gap, different test", 10.0, "strong")
label(360, 128, "DISC wins 8 more items.", 9.4, "body", quiet)
for y, h in [(101, 12), (51, 14)]:
    label(360, y, "H = " + str(h), 11, "strong", blue if h == 12 else ink)
    label(
        507, y, f"p = {series[h]:.5f}", 10, "strong", blue if h == 12 else ink, "right"
    )
    label(
        360,
        y - 18,
        f"{(h + 8) // 2} DISC only, {(h - 8) // 2} Self-Refine only",
        8.8,
        "body",
        quiet,
    )
line(360, 69, 507, 69)
c.showPage()
c.save()
