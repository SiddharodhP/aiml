"""Draws the three figures of the IEEE paper into paper/ (PNG, 600 dpi).
Run: .venv\\Scripts\\python paper\\make_figures.py"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).parent
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
                     "font.size": 7.5, "axes.linewidth": 0.6})
INK, BLUE, AMBER, SOFT, GREY = "#16263A", "#1B4F8F", "#E0A91C", "#DCE6F2", "#7F93A8"


# ---------------------------------------------------------------- Fig. 1: system overview
def box(ax, x, y, w, h, text, fill="white", edge=GREY, bold=False):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=fill, ec=edge, lw=0.7))
    ax.text(x, y, text, ha="center", va="center", color=INK, fontweight="bold" if bold else "normal",
            linespacing=1.15)


def arrow(ax, x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", lw=0.7, color=GREY, shrinkA=0, shrinkB=0, mutation_scale=7))


fig, ax = plt.subplots(figsize=(3.5, 3.55))
ax.set_xlim(0, 10); ax.set_ylim(1.0, 10.6); ax.axis("off")
L, R, W, H = 2.45, 7.55, 4.5, 0.82
ax.text(L, 10.35, "Finder (upload)", ha="center", fontweight="bold", color=BLUE)
ax.text(R, 10.35, "Owner (search and claim)", ha="center", fontweight="bold", color=BLUE)
left = [(9.4, "Photo, place, time\n(+ hidden-detail close-up)", "#FFF3CC"),
        (8.15, "SigLIP + DINOv2\nembeddings", SOFT),
        (6.9, "Hierarchy-aware\ncategory classifier", "white"),
        (5.65, "U2-Net cut-out +\nDISK keypoints", "white"),
        (4.4, "SmolVLM owner question\n(if none given)", "white"),
        (2.75, "Item store\n(files or pgvector)", "#DDF1E9")]
right = [(9.4, "Description\n(+ optional photo)", "#FFF3CC"),
         (8.15, "SigLIP text-photo\nshortlist (top 50)", SOFT),
         (6.9, "Ranking clues +\nLightGBM LambdaRank", SOFT),
         (5.65, "DINOv2 + LightGlue +\nRANSAC (top 10)", "white"),
         (4.4, "Ranked results\n(same-object first)", "white"),
         (3.15, "Owner check:\nspelling + NLI meaning", "white"),
         (1.6, "Handover, or lock\nafter 3 wrong answers", "#DDF1E9")]
for col, items in ((L, left), (R, right)):
    for i, (y, t, f) in enumerate(items):
        box(ax, col, y, W, H if col == R or i < 5 else 1.0, t, fill=f)
        if i:
            arrow(ax, col, items[i - 1][0] - H / 2, col, y + (H if col == R or i < 5 else 1.0) / 2)
arrow(ax, L + W / 2, 2.75, R - W / 2, 8.15 - 0.2)          # store feeds the shortlist
fig.savefig(OUT / "fig1_overview.png", dpi=600, bbox_inches="tight", pad_inches=0.02)
plt.close(fig)


# ---------------------------------------------------------------- Fig. 2: text-to-photo retrieval
methods = ["Text only\n(MiniLM)", "Zero-shot\nCLIP", "Zero-shot\nSigLIP"]
r1, la = [0.759, 0.793, 0.931], [0.725, 0.750, 0.900]
LAB = {0.759: "0.76", 0.793: "0.79", 0.931: "0.93", 0.725: "0.73", 0.750: "0.75", 0.900: "0.90"}
fig, ax = plt.subplots(figsize=(3.5, 1.85))
xs = range(len(methods)); w = 0.36
b1 = ax.bar([x - w / 2 - 0.01 for x in xs], r1, w, color=BLUE, label="R@1 (all queries)")
b2 = ax.bar([x + w / 2 + 0.01 for x in xs], la, w, color=AMBER, hatch="////", edgecolor="white", lw=0,
            label="R@1 (look-alike items)")
for bars in (b1, b2):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.012, LAB[round(b.get_height(), 3)],
                ha="center", va="bottom", fontsize=6.5, color=INK)
ax.set_xticks(list(xs)); ax.set_xticklabels(methods)
ax.set_ylim(0.5, 1.02); ax.set_ylabel("Recall@1")
ax.spines[["top", "right"]].set_visible(False)
ax.yaxis.grid(True, lw=0.4, color="#CFD8E1"); ax.set_axisbelow(True)
ax.legend(frameon=False, loc="upper left", fontsize=6.5, ncol=2, bbox_to_anchor=(0, 1.13))
fig.savefig(OUT / "fig2_retrieval.png", dpi=600, bbox_inches="tight", pad_inches=0.02)
plt.close(fig)


# ---------------------------------------------------------------- Fig. 3: LightGlue inlier counts
stats = [dict(label="Same object\n(n = 57)", whislo=2, q1=148, med=445, q3=545, whishi=799, fliers=[]),
         dict(label="Different object\n(n = 513)", whislo=0, q1=3, med=8, q3=11, whishi=33, fliers=[])]
fig, ax = plt.subplots(figsize=(3.5, 1.7))
bp = ax.bxp(stats, orientation="horizontal", widths=0.5, patch_artist=True, showfliers=False)
for patch, c in zip(bp["boxes"], (BLUE, AMBER)):
    patch.set(facecolor=c, edgecolor=INK, lw=0.6)
for k in ("whiskers", "caps", "medians"):
    for line in bp[k]:
        line.set(color=INK, lw=0.7)
ax.axvline(100, color=INK, lw=0.7, ls="--")
ax.text(104, 2.42, "threshold = 100", fontsize=6.5, va="center")
ax.set_xlabel("Geometrically verified keypoint matches (inliers)")
ax.set_xlim(-10, 820); ax.set_ylim(0.5, 2.6)
ax.spines[["top", "right"]].set_visible(False)
fig.savefig(OUT / "fig3_inliers.png", dpi=600, bbox_inches="tight", pad_inches=0.02)
plt.close(fig)
print("figures written to", OUT)
