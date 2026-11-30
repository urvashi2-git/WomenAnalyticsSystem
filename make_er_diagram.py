#!/usr/bin/env python3
"""Regenerates ER_diagram.png (needs matplotlib: pip install matplotlib)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

TABLES = {
    "states": ([("PK", "state_id", "INT"), ("UQ", "state_name", "VARCHAR(100)"), ("", "state_type", "ENUM('State','Union Territory')")], (0.2, 4.3)),
    "crime_categories": ([("PK", "category_id", "INT"), ("UQ", "category_name", "VARCHAR(100)"), ("", "ipc_section", "VARCHAR(30)"),
                          ("", "category_group", "VARCHAR(50)"), ("", "description", "VARCHAR(255)")], (9.6, 4.3)),
    "crime_statistics": ([("PK", "stat_id", "INT"), ("FK", "state_id", "INT  -> states"), ("FK", "category_id", "INT  -> crime_categories"),
                          ("UQ", "crime_year", "SMALLINT (2000-2100)"), ("", "cases_reported", "INT (>= 0)"),
                          ("", "data_source", "VARCHAR(255)"), ("", "remarks", "VARCHAR(255)")], (5.25, 0.4)),
}
W, ROW = 4.6, 0.42
fig, ax = plt.subplots(figsize=(15, 8.5)); ax.set_xlim(0, 15); ax.set_ylim(0, 9); ax.axis("off")
boxes = {}
for name, (cols, (x, y)) in TABLES.items():
    h = ROW * (len(cols) + 1)
    top = y + h
    ax.add_patch(FancyBboxPatch((x, y), W + 0.6, h, boxstyle="round,pad=0.02", fc="#fdf2f8", ec="#9d174d", lw=2))
    ax.add_patch(FancyBboxPatch((x, top - ROW), W + 0.6, ROW, boxstyle="round,pad=0.02", fc="#9d174d", ec="#9d174d"))
    ax.text(x + (W + 0.6) / 2, top - ROW / 2, name, color="white", ha="center", va="center", fontsize=13, fontweight="bold")
    for i, (key, col, typ) in enumerate(cols):
        yy = top - ROW * (i + 1.5)
        ax.text(x + 0.12, yy, key, fontsize=9.5, fontweight="bold", color="#9d174d", va="center")
        ax.text(x + 0.62, yy, col, fontsize=10.5, va="center", fontweight="bold" if key == "PK" else "normal")
        ax.text(x + 2.35, yy, typ, fontsize=8.5, va="center", color="#444")
    boxes[name] = (x, y, W + 0.6, h)

def link(src, dst, y_src, y_dst, side_src, side_dst):
    xs = boxes[src][0] + (boxes[src][2] if side_src == "r" else 0)
    xd = boxes[dst][0] + (boxes[dst][2] if side_dst == "r" else 0)
    ax.annotate("", xy=(xd, y_dst), xytext=(xs, y_src), arrowprops=dict(arrowstyle="-|>", color="#1f2937", lw=1.8,
                connectionstyle="arc3,rad=0.0"))

sx, sy, sw, sh = boxes["states"]; cx, cy, cw, ch = boxes["crime_categories"]; tx, ty, tw, th = boxes["crime_statistics"]
link("crime_statistics", "states", ty + th - ROW * 2.5, sy + sh - ROW * 1.5, "l", "r") if False else None
ax.annotate("", xy=(sx + sw / 2, sy), xytext=(tx, ty + th - ROW * 2.5), arrowprops=dict(arrowstyle="-|>", color="#1f2937", lw=1.8))
ax.annotate("", xy=(cx + cw / 2, cy), xytext=(tx + tw, ty + th - ROW * 3.5), arrowprops=dict(arrowstyle="-|>", color="#1f2937", lw=1.8))
ax.text(1.9, 3.35, "N : 1\nstate_id", fontsize=10, color="#1f2937", ha="center")
ax.text(12.4, 3.35, "N : 1\ncategory_id", fontsize=10, color="#1f2937", ha="center")
ax.text(7.5, 8.55, "HerAnalytics - Entity Relationship Diagram (database: heranalytics)", ha="center", fontsize=16, fontweight="bold")
ax.text(7.5, 8.1, "PK = primary key   FK = foreign key (ON UPDATE CASCADE, ON DELETE RESTRICT)   UQ = unique   |   UNIQUE(state_id, category_id, crime_year)",
        ha="center", fontsize=9.5, color="#444")
plt.savefig("ER_diagram.png", dpi=150, bbox_inches="tight", facecolor="white")
print("wrote ER_diagram.png")
