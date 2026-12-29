"""Draws every chart and diagram used in the project report (report/figures/*.png).

Run from the project folder:  .venv\\Scripts\\python report\\make_report_figures.py
Numbers come from work_stock/results (stock demonstration set, test split) and
work_large_bench.log (timing on the 150-item synthetic set).
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, FancyArrowPatch
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "figures"
OUT.mkdir(exist_ok=True)

# Default validated categorical slots (dataviz palette): slot 1 blue, slot 2 orange.
BLUE, ORANGE = "#257de0", "#f47230"
BLUE_DK, BLUE_LT = "#1757ac", "#eaf2fc"
ORANGE_LT = "#fff1e8"
INK, INK2, GRID = "#1f2933", "#5b6673", "#d9dee4"

plt.rcParams.update({
    "font.family": "Times New Roman", "font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlesize": 10.5, "axes.titleweight": "bold", "savefig.dpi": 220, "savefig.bbox": "tight",
    "savefig.pad_inches": 0.05,
})


def save(fig, name):
    fig.savefig(OUT / name)
    plt.close(fig)
    print("wrote", name)


def grid_y(ax):
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_axisbelow(True)


def grid_x(ax):
    ax.grid(axis="x", color=GRID, lw=0.6)
    ax.set_axisbelow(True)


# ------------------------------------------------------------------ diagram helpers
def box(ax, x, y, w, h, text, kind="proc", fs=9.5):
    fs = fs * 0.86
    """kind: proc (process), term (start/end), data (store), dec (decision diamond), note."""
    if kind == "dec":
        pts = [(x, y + h / 2), (x + w / 2, y), (x, y - h / 2), (x - w / 2, y)]
        ax.add_patch(Polygon(pts, closed=True, fc=ORANGE_LT, ec=ORANGE, lw=1.2))
        ax.text(x, y, text, ha="center", va="center", fontsize=fs, color=INK, wrap=True)
        return
    style = {"proc": (BLUE_LT, BLUE, INK, "round,pad=0.02,rounding_size=0.08"),
             "term": (BLUE_DK, BLUE_DK, "white", "round,pad=0.02,rounding_size=0.35"),
             "data": ("#f4f6f8", INK2, INK, "round,pad=0.02,rounding_size=0.02"),
             "note": ("white", GRID, INK2, "round,pad=0.02,rounding_size=0.05")}[kind]
    fc, ec, tc, bs = style
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle=bs, fc=fc, ec=ec, lw=1.2))
    ax.text(x, y, text, ha="center", va="center", fontsize=fs, color=tc,
            fontweight="bold" if kind == "term" else "normal")


def arrow(ax, p, q, label=None, lpos=0.5, loff=(0.08, 0), rad=0.0, color=INK2):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=11, lw=1.1, color=color,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))
    if label:
        mx, my = p[0] + (q[0] - p[0]) * lpos + loff[0], p[1] + (q[1] - p[1]) * lpos + loff[1]
        ax.text(mx, my, label, fontsize=8.5, color=INK2, ha="left", va="center", style="italic")


def poly_arrow(ax, pts, label=None, li=0, loff=(0.06, 0.1)):
    for a, b in zip(pts[:-2], pts[1:-1]):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=INK2, lw=1.1)
    arrow(ax, pts[-2], pts[-1])
    if label:
        ax.text(pts[li][0] + loff[0], pts[li][1] + loff[1], label, fontsize=8.5, color=INK2, style="italic")


def canvas(w, h, xlim, ylim):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    return fig, ax


# ------------------------------------------------------------------ Chapter 1
def fig_methodology():
    fig, ax = canvas(6.4, 2.6, (0, 13), (0, 5.2))
    steps = [("Study the\nproblem", "Campus visits,\nliterature review"),
             ("Build the\ndata", "99 items, 291 photos,\ncategory & campus trees"),
             ("Build the\nmodels", "Retrieval, same-object\ncheck, ranker,\nclassifier, owner check"),
             ("Build the\napplication", "FastAPI server,\nStreamlit web page"),
             ("Evaluate", "Six experiments,\nitem-level split")]
    for i, (t, sub) in enumerate(steps):
        x = 1.3 + i * 2.6
        box(ax, x, 3.7, 2.1, 1.3, t, "term" if i in (0, 4) else "proc", fs=10)
        box(ax, x, 1.5, 2.5, 1.75, sub, "note", fs=8.2)
        ax.plot([x, x], [3.05, 2.38], color=GRID, lw=1)
        if i < 4:
            arrow(ax, (x + 1.05, 3.7), (x + 1.55, 3.7))
    save(fig, "fig1_1_methodology.png")


# ------------------------------------------------------------------ Chapter 2
def fig_dual_encoder():
    fig, ax = canvas(6.4, 2.9, (0, 13), (0, 6))
    box(ax, 1.5, 4.6, 2.6, 1.0, '"black Milton bottle\nwith a NASA sticker"', "data", fs=8.5)
    box(ax, 1.5, 1.4, 2.6, 1.0, "Finder's photo\n(224 × 224 pixels)", "data", fs=8.5)
    box(ax, 4.9, 4.6, 2.9, 1.0, "Text encoder\n(12 transformer layers)", fs=9)
    box(ax, 4.9, 1.4, 2.9, 1.0, "Image encoder\n(ViT, 16 × 16 patches)", fs=9)
    box(ax, 8.2, 4.6, 2.1, 1.0, "Text vector t\n768 numbers", "note", fs=8.5)
    box(ax, 8.2, 1.4, 2.1, 1.0, "Photo vector v\n768 numbers", "note", fs=8.5)
    box(ax, 11.4, 3.0, 2.4, 1.3, "Cosine similarity\ns = cos(t, v)", "term", fs=9)
    for y in (4.6, 1.4):
        arrow(ax, (2.8, y), (3.45, y))
        arrow(ax, (6.35, y), (7.15, y))
    arrow(ax, (9.25, 4.4), (10.2, 3.4))
    arrow(ax, (9.25, 1.6), (10.2, 2.6))
    ax.text(4.9, 3.0, "Both encoders are trained together on\nimage–caption pairs (sigmoid loss)",
            ha="center", va="center", fontsize=8.5, color=INK2, style="italic")
    save(fig, "fig2_1_dual_encoder.png")


def fig_verification():
    fig, ax = canvas(6.4, 3.0, (0, 13), (0, 6.2))
    box(ax, 1.25, 4.9, 2.1, 0.9, "Owner's photo", "data", fs=9)
    box(ax, 1.25, 3.3, 2.1, 0.9, "Finder's photo", "data", fs=9)
    box(ax, 3.9, 4.1, 2.35, 1.3, "U2-Net:\ncut out the object,\ngrey background", fs=8.5)
    box(ax, 6.55, 4.1, 2.35, 1.3, "DISK: up to 1024\nkeypoints each\n(640 px)", fs=8.5)
    box(ax, 9.15, 4.1, 2.2, 1.3, "LightGlue:\npair the\nkeypoints", fs=8.5)
    box(ax, 11.75, 4.1, 2.35, 1.3, "MAGSAC check:\nkeep pairs that\nfit one 3-D object", fs=8.5)
    for (a, b) in ((2.3, 2.8), ):
        pass
    arrow(ax, (2.3, 4.9), (2.8, 4.35))
    arrow(ax, (2.3, 3.3), (2.8, 3.85))
    arrow(ax, (5.08, 4.1), (5.37, 4.1))
    arrow(ax, (7.73, 4.1), (8.05, 4.1))
    arrow(ax, (10.25, 4.1), (10.57, 4.1))
    box(ax, 11.7, 1.6, 2.4, 1.3, "inliers ≥ 100?", "dec", fs=9)
    arrow(ax, (11.7, 3.45), (11.7, 2.25))
    box(ax, 8.4, 1.6, 2.6, 0.95, '"Same object as\nyour photo"', "term", fs=8.5)
    box(ax, 11.0, 0.25, 3.7, 0.5, "otherwise keep the DINOv2 + ranker order", "note", fs=8)
    arrow(ax, (10.5, 1.6), (9.7, 1.6), "yes", 0.5, (-0.3, 0.25))
    ax.text(11.85, 0.62, "no", fontsize=8.5, color=INK2, style="italic")
    arrow(ax, (11.7, 0.95), (11.7, 0.5))
    save(fig, "fig2_2_verification.png")


def fig_tree():
    fig, ax = canvas(6.4, 2.7, (0, 13), (0, 5.6))
    nodes = {"All": (6.5, 4.9), "Electronics": (3.0, 3.3), "Clothing": (10.0, 3.3),
             "Chargers &\ncables": (1.2, 1.2), "Power banks": (3.4, 1.2), "Earphones &\nheadphones": (5.6, 1.2),
             "Jackets &\nhoodies": (8.9, 1.2), "Caps": (11.1, 1.2)}
    edges = [("All", "Electronics"), ("All", "Clothing"), ("Electronics", "Chargers &\ncables"),
             ("Electronics", "Power banks"), ("Electronics", "Earphones &\nheadphones"),
             ("Clothing", "Jackets &\nhoodies"), ("Clothing", "Caps")]
    for a, b in edges:
        (x1, y1), (x2, y2) = nodes[a], nodes[b]
        ax.plot([x1, x2], [y1 - 0.4, y2 + 0.45], color=INK2, lw=1)
    for n, (x, y) in nodes.items():
        box(ax, x, y, 2.0, 0.85, n, "term" if n == "All" else "proc", fs=8.5)
    ax.text(2.3, 0.15, "d(Chargers, Power banks) = 2", fontsize=8.5, ha="center", color=BLUE_DK)
    ax.text(8.4, 0.15, "d(Chargers, Jackets) = 4", fontsize=8.5, ha="center", color=ORANGE)
    save(fig, "fig2_3_tree.png")


# ------------------------------------------------------------------ Chapter 4
def fig_architecture():
    fig, ax = canvas(6.4, 4.5, (0, 13), (-0.3, 9.2))
    layers = [(8.3, "Browser", "Student or staff member on a phone or laptop", "term"),
              (6.5, "Web page  (Streamlit, port 8501)", "Two panels: 'I lost something' and 'I found something'\nNo AI runs here; it only draws screens", "proc"),
              (4.5, "API server  (FastAPI, port 8000)", "GET /taxonomy · POST /found · POST /search\nGET /image/{id} · GET /claim/{id} · POST /claim/{id}", "proc"),
              (2.4, "SmartFind engine  (pipeline.py)", "SigLIP · DINOv2 · U2-Net · DISK + LightGlue · LightGBM ranker\ncategory classifier · MiniLM · DeBERTa NLI · SmolVLM", "proc"),
              (0.6, "Storage", "found.json, claims.json, embeddings.npz, photos\n(or PostgreSQL + pgvector)", "data")]
    for y, t, sub, k in layers:
        h = 0.9 if k == "term" else 1.45
        box(ax, 6.5, y, 12.4, h, "", k)
        ax.text(0.6, y + (0.0 if k == "term" else 0.3), t, fontsize=10, fontweight="bold",
                color="white" if k == "term" else INK, va="center")
        ax.text(12.4, y + (0.0 if k == "term" else -0.28) if k != "term" else y, sub if k != "term" else sub,
                fontsize=8.3, color="white" if k == "term" else INK2, va="center", ha="right")
    for y1, y2, lab in ((7.85, 7.23, "Streamlit live connection"), (5.77, 5.23, "HTTP: form fields and photos in, JSON out"),
                        (3.77, 3.13, "Python function calls (same program)"), (1.67, 1.32, "read / write")):
        arrow(ax, (6.5, y1), (6.5, y2))
        ax.text(6.7, (y1 + y2) / 2, lab, fontsize=8, color=INK2, style="italic", va="center")
    save(fig, "fig4_1_architecture.png")


def fig_upload_flow():
    fig, ax = canvas(6.4, 6.0, (0, 13), (0, 12.4))
    X = 4.2
    box(ax, X, 11.6, 4.0, 0.8, "Finder submits photo,\nplace and time", "term", fs=9)
    box(ax, X, 10.2, 4.5, 0.9, "Save public copy, private original\nand hidden-detail close-up", fs=8.8)
    box(ax, X, 8.75, 4.5, 0.9, "SigLIP and DINOv2 embeddings\n+ colour probabilities", fs=8.8)
    box(ax, X, 7.3, 4.5, 0.9, "Category classifier picks\nthe category", fs=8.8)
    box(ax, X, 5.75, 3.6, 1.3, "Finder wrote an\nowner question?", "dec", fs=8.8)
    box(ax, 10.2, 5.75, 4.2, 0.9, "SmolVLM writes a question\nfrom the close-up", fs=8.8)
    box(ax, X, 4.15, 4.5, 0.9, "U2-Net cut-out, DISK keypoints\nsaved to the cache", fs=8.8)
    box(ax, X, 2.65, 3.6, 1.3, "DINOv2 similarity to a\nsaved item ≥ 0.85?", "dec", fs=8.8)
    box(ax, 10.2, 2.65, 4.2, 0.9, "Show 'possible duplicate'\nwarning", fs=8.8)
    box(ax, X, 0.75, 4.0, 0.8, "Item saved as F0105,\nstatus 'open'", "term", fs=9)
    for a, b in ((11.2, 10.65), (9.75, 9.2), (8.3, 7.75), (6.85, 6.4), (5.1, 4.6), (3.7, 3.3), (2.0, 1.15)):
        arrow(ax, (X, a), (X, b))
    ax.text(X + 0.15, 4.85, "yes", fontsize=8.5, color=INK2, style="italic")
    ax.text(X + 0.15, 1.6, "no", fontsize=8.5, color=INK2, style="italic")
    arrow(ax, (X + 1.8, 5.75), (8.1, 5.75), "no", 0.35, (0, 0.22))
    poly_arrow(ax, [(10.2, 5.3), (10.2, 4.85), (X + 0.6, 4.85), (X + 0.6, 4.6)])
    arrow(ax, (X + 1.8, 2.65), (8.1, 2.65), "yes", 0.35, (0, 0.22))
    poly_arrow(ax, [(10.2, 2.2), (10.2, 1.6), (X + 0.6, 1.6), (X + 0.6, 1.15)])
    save(fig, "fig4_2_upload_flow.png")


def fig_search_flow():
    fig, ax = canvas(6.4, 6.4, (0, 13), (0, 13.2))
    X = 4.2
    box(ax, X, 12.4, 4.5, 0.8, "Owner types a description\n(+ category, place, time, photo)", "term", fs=8.8)
    box(ax, X, 11.0, 4.5, 0.9, "SigLIP text vector; cosine with\nevery saved photo vector", fs=8.8)
    box(ax, X, 9.6, 4.5, 0.9, "Shortlist the 50 most\nsimilar items", fs=8.8)
    box(ax, X, 8.1, 4.5, 0.9, "Seven clues per item: similarity,\ngap, rank, category, place, time, colour", fs=8.5)
    box(ax, X, 6.8, 4.5, 0.9, "LightGBM LambdaRank score\n(tie-break by similarity)", fs=8.8)
    box(ax, X, 5.25, 3.4, 1.3, "Owner gave\na photo?", "dec", fs=8.8)
    box(ax, 10.2, 5.25, 4.2, 0.9, "Add z-scored DINOv2 similarity\nto the z-scored ranker score", fs=8.5)
    box(ax, 10.2, 3.75, 4.2, 0.9, "Top 10: cut-out + LightGlue;\n≥ 100 inliers move to the top", fs=8.5)
    box(ax, X, 2.2, 4.5, 0.9, "Show the top 10 as cards with\npublic photo, place and time", fs=8.8)
    box(ax, X, 0.7, 4.0, 0.8, "Owner presses\n'This is mine'", "term", fs=9)
    for a, b in ((12.0, 11.45), (10.55, 10.05), (9.15, 8.65), (7.75, 7.25), (6.35, 5.9), (4.6, 2.65), (1.75, 1.1)):
        arrow(ax, (X, a), (X, b))
    ax.text(X + 0.15, 4.2, "no", fontsize=8.5, color=INK2, style="italic")
    arrow(ax, (X + 1.7, 5.25), (8.1, 5.25), "yes", 0.35, (0, 0.22))
    arrow(ax, (10.2, 4.8), (10.2, 4.2))
    poly_arrow(ax, [(10.2, 3.3), (10.2, 2.95), (X + 0.6, 2.95), (X + 0.6, 2.65)])
    save(fig, "fig4_3_search_flow.png")


def fig_claim_flow():
    fig, ax = canvas(6.4, 5.4, (0, 13), (0, 11.2))
    X = 4.2
    box(ax, X, 10.4, 4.0, 0.8, "Claimant opens an item", "term", fs=9)
    box(ax, X, 8.9, 3.4, 1.3, "3 wrong answers\nalready?", "dec", fs=8.8)
    box(ax, 10.2, 8.9, 4.2, 0.9, "Locked: go to the\nadmin office", "term", fs=8.8)
    box(ax, X, 7.4, 4.5, 0.9, "Show the hidden question\n(answer stays on the server)", fs=8.8)
    box(ax, X, 5.95, 3.4, 1.3, "Answer longer\nthan 12 words?", "dec", fs=8.8)
    box(ax, X, 4.4, 3.9, 0.95, "S = max(spelling, meaning)\n× guess penalties", fs=8.8)
    box(ax, X, 2.85, 3.0, 1.3, "S ≥ 0.75?", "dec", fs=9)
    box(ax, 10.2, 2.85, 4.2, 0.9, "Record the failed claim", fs=8.8)
    box(ax, X, 1.0, 3.6, 0.9, "Mark item 'returned';\ntell the owner to collect it", "term", fs=8.8)
    for a, b in ((10.2, 9.55), (8.25, 7.85), (6.95, 6.6), (5.3, 4.88), (3.92, 3.5), (2.2, 1.45)):
        arrow(ax, (X, a), (X, b))
    ax.text(X + 0.15, 8.05, "no", fontsize=8.5, color=INK2, style="italic")
    ax.text(X + 0.15, 5.1, "no", fontsize=8.5, color=INK2, style="italic")
    ax.text(X + 0.15, 1.85, "yes", fontsize=8.5, color=INK2, style="italic")
    arrow(ax, (X + 1.7, 8.9), (8.1, 8.9), "yes", 0.35, (0, 0.22))
    poly_arrow(ax, [(X + 1.7, 5.95), (7.0, 5.95), (7.0, 3.1), (8.1, 3.1)], "yes (rejected)", 0, (0.15, 0.2))
    arrow(ax, (X + 1.5, 2.85), (8.1, 2.85), "no", 0.4, (0, -0.22))
    poly_arrow(ax, [(10.2, 3.3), (10.2, 7.4), (X + 1.9, 7.4)], "ask again", 1, (0.12, -0.5))
    save(fig, "fig4_4_claim_flow.png")


def fig_classifier_net():
    fig, ax = canvas(6.4, 2.4, (0, 13), (0, 5))
    box(ax, 1.3, 3.6, 2.2, 0.9, "SigLIP vector\n768", "data", fs=8.8)
    box(ax, 1.3, 1.4, 2.2, 0.9, "DINOv2 vector\n768", "data", fs=8.8)
    box(ax, 4.2, 2.5, 2.0, 1.3, "Join\n1536 inputs", "note", fs=8.8)
    box(ax, 7.0, 2.5, 2.6, 1.6, "Dropout 0.1\nLinear 1536→256\nGELU", fs=8.8)
    box(ax, 9.85, 2.5, 2.4, 1.6, "Dropout 0.3\nLinear 256→39", fs=8.8)
    box(ax, 12.0, 2.5, 1.7, 1.6, "Softmax\n39 leaf\ncategories", "term", fs=8.5)
    arrow(ax, (2.4, 3.4), (3.2, 2.85))
    arrow(ax, (2.4, 1.6), (3.2, 2.15))
    arrow(ax, (5.2, 2.5), (5.85, 2.5))
    arrow(ax, (8.3, 2.5), (8.65, 2.5))
    arrow(ax, (11.05, 2.5), (11.15, 2.5))
    ax.text(8.4, 0.35, "Trained with tree-distance soft targets (β = 1.5) + 0.5 × top-level loss; AdamW, lr 0.001",
            ha="center", fontsize=8.3, color=INK2, style="italic")
    save(fig, "fig4_5_classifier_net.png")


def fig_campus_tree():
    fig, ax = canvas(6.4, 2.8, (0, 13), (0, 5.8))
    box(ax, 6.5, 5.15, 2.4, 0.8, "RVCE campus", "term", fs=9)
    places = [(1.4, "CSE Dept"), (4.4, "Library"), (7.4, "Mingos\nCanteen"), (10.6, "Parking")]
    for x, n in places:
        ax.plot([6.5, x], [4.75, 3.95], color=INK2, lw=1)
        box(ax, x, 3.55, 2.0, 0.8, n, fs=8.8)
    floors = {1.4: ["G", "1", "…", "4"], 4.4: ["G", "1", "…", "4"],
              7.4: ["Ground"], 10.6: ["Open area"]}
    for x, fl in floors.items():
        n = len(fl)
        xs = [x] if n == 1 else [x - 1.05 + i * 0.7 for i in range(n)]
        for xi, f in zip(xs, fl):
            ax.plot([x, xi], [3.15, 2.15], color=INK2, lw=0.8)
            box(ax, xi, 1.8, 0.62 if n > 1 else 1.6, 0.7, f, "note", fs=7.5)
    ax.text(6.5, 0.3, "Same floor: 0 steps · other floor of the same building: 2 · another place: 4"
            "\n(G = ground floor, 1–4 = upper floors; 31 places, 107 choices)", ha="center", fontsize=8.5, color=INK2)
    save(fig, "fig4_6_campus_tree.png")


# ------------------------------------------------------------------ Chapter 6 (data charts)
def bar_labels(ax, bars, fmt="{:.3f}", dy=0.012):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + dy, fmt.format(b.get_height()),
                ha="center", va="bottom", fontsize=8.5, color=INK)


def fig_dataset():
    it = pd.read_csv(ROOT / "data/stock_demo/items.csv")
    vc = it.category.value_counts().sort_values()
    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    bars = ax.barh(vc.index, vc.values, color=BLUE, height=0.62)
    for b in bars:
        ax.text(b.get_width() + 0.2, b.get_y() + b.get_height() / 2, str(int(b.get_width())),
                va="center", fontsize=8.5, color=INK)
    ax.set_xlabel("Number of items (99 in total)")
    grid_x(ax)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    save(fig, "fig6_1_dataset.png")


def fig_retrieval():
    methods = ["Text only\n(MiniLM)", "Zero-shot\nCLIP", "Zero-shot\nSigLIP"]
    r1, la = [0.759, 0.793, 0.931], [0.725, 0.750, 0.900]
    fig, ax = plt.subplots(figsize=(6.0, 3.0))
    x = range(len(methods))
    b1 = ax.bar([i - 0.19 for i in x], r1, 0.36, color=BLUE, label="R@1, all queries")
    b2 = ax.bar([i + 0.19 for i in x], la, 0.36, color=ORANGE, label="R@1, look-alike items")
    bar_labels(ax, b1); bar_labels(ax, b2)
    ax.set_xticks(list(x), methods)
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("Recall@1")
    grid_y(ax)
    ax.legend(frameon=False, loc="upper left", fontsize=8.5, ncol=2)
    save(fig, "fig6_2_retrieval.png")


def fig_inliers():
    stats = {"Same object\n(57 pairs)": dict(whislo=2, q1=148, med=445, q3=545, whishi=799),
             "Different object\n(513 pairs)": dict(whislo=0, q1=3, med=8, q3=11, whishi=33)}
    fig, ax = plt.subplots(figsize=(6.0, 2.4))
    bxp = [dict(label=k, fliers=[], **v) for k, v in stats.items()]
    bp = ax.bxp(bxp, orientation="horizontal", showfliers=False, patch_artist=True, widths=0.5)
    for patch, c in zip(bp["boxes"], (BLUE, ORANGE)):
        patch.set(facecolor=c, edgecolor=INK2, alpha=0.9)
    for m in bp["medians"]:
        m.set(color="white", lw=2)
    ax.axvline(100, color=INK, ls="--", lw=1)
    ax.text(104, 2.42, "threshold = 100 inliers", fontsize=8.5, color=INK, va="bottom")
    ax.text(445, 1.33, "median 445", fontsize=8.5, color=INK, ha="center")
    ax.text(40, 1.72, "max 33", fontsize=8.5, color=INK)
    ax.set_xlabel("LightGlue inliers between the query photo and a candidate")
    ax.set_xlim(0, 820)
    ax.set_ylim(0.5, 2.75)
    grid_x(ax)
    save(fig, "fig6_3_inliers.png")


def fig_ranking():
    methods = ["Similarity only", "Hand-set weights*", "Logistic regression*", "LambdaRank (app)",
               "LambdaRank, no tie-break"]
    r1 = [0.931, 1.000, 1.000, 0.948, 0.810]
    fig, ax = plt.subplots(figsize=(6.0, 2.6))
    colors = [BLUE if m == "LambdaRank (app)" else "#9dc8f7" for m in methods]
    bars = ax.barh(methods[::-1], r1[::-1], color=colors[::-1], height=0.6)
    for b in bars:
        ax.text(b.get_width() + 0.005, b.get_y() + b.get_height() / 2, f"{b.get_width():.3f}",
                va="center", fontsize=8.5, color=INK)
    ax.set_xlim(0.7, 1.04)
    ax.set_xlabel("Recall@1 on 58 test queries   (* uses the simulated place and time clues)")
    grid_x(ax)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    save(fig, "fig6_4_ranking.png")


def fig_classifier():
    methods = ["Decision\ntree", "Naive\nBayes", "Zero-shot\nSigLIP", "Flat\nMLP", "Hierarchy-\naware MLP"]
    acc, hf1 = [0.337, 0.651, 0.872, 0.930, 0.907], [0.442, 0.709, 0.890, 0.930, 0.913]
    fig, ax = plt.subplots(figsize=(6.0, 3.0))
    x = range(len(methods))
    b1 = ax.bar([i - 0.19 for i in x], acc, 0.36, color=BLUE, label="Accuracy")
    b2 = ax.bar([i + 0.19 for i in x], hf1, 0.36, color=ORANGE, label="Hierarchical F1")
    bar_labels(ax, b1, dy=0.01); bar_labels(ax, b2, dy=0.01)
    for t in ax.texts:
        t.set_fontsize(7.5)
    ax.set_xticks(list(x), methods)
    ax.set_ylim(0, 1.08)
    ax.set_ylabel("Score on 86 test photos")
    grid_y(ax)
    ax.legend(frameon=False, loc="upper left", fontsize=8.5, ncol=2)
    save(fig, "fig6_5_classifier.png")


def fig_owner():
    thr = [0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95]
    tar = [1.000, 1.000, 0.978, 0.978, 0.978, 0.978, 0.957, 0.913, 0.891, 0.891]
    far = [0.023, 0.017, 0.017, 0.012, 0.012, 0.006, 0.006, 0.000, 0.000, 0.000]
    fig, axs = plt.subplots(1, 2, figsize=(6.2, 2.6))
    for ax, y, c, t, lim in ((axs[0], tar, BLUE, "Real owners accepted (TAR)", (0.85, 1.01)),
                             (axs[1], far, ORANGE, "Impostors accepted (FAR)", (0, 0.026))):
        ax.plot(thr, y, color=c, lw=2, marker="o", ms=4.5, mec="white", mew=1)
        ax.axvline(0.75, color=INK, ls="--", lw=0.9)
        ax.set_title(t)
        ax.set_xlabel("Acceptance threshold")
        ax.set_ylim(*lim)
        grid_y(ax)
    axs[0].text(0.765, 0.86, "0.75 used", fontsize=8.5, color=INK)
    axs[0].annotate("0.978", (0.75, 0.978), (0.80, 0.995), fontsize=8.5, color=INK,
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=0.7))
    axs[1].annotate("0.006", (0.75, 0.006), (0.80, 0.014), fontsize=8.5, color=INK,
                    arrowprops=dict(arrowstyle="-", color=INK2, lw=0.7))
    fig.tight_layout(w_pad=2.5)
    save(fig, "fig6_6_owner.png")


def fig_latency():
    acts = ["Text search", "Upload a found item", "Search with a photo"]
    secs = [2, 4, 7]
    fig, ax = plt.subplots(figsize=(6.0, 1.9))
    bars = ax.barh(acts, secs, color=BLUE, height=0.55)
    for b in bars:
        ax.text(b.get_width() + 0.1, b.get_y() + b.get_height() / 2, f"about {int(b.get_width())} s",
                va="center", fontsize=8.5, color=INK)
    ax.set_xlim(0, 8.6)
    ax.set_xlabel("Seconds per action on the laptop CPU (after the models are loaded)")
    grid_x(ax)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    save(fig, "fig6_7_latency.png")


def fig_benchmark():
    stages = ["exp1 retrieval", "exp3 DINOv2 + LightGlue", "Duplicate clustering", "exp5 classifier",
              "exp4 ranking", "exp6 owner check", "Fine-tune CLIP (10 epochs)", "Fine-tune SigLIP (1 epoch)"]
    mins = [0.59, 16.13, 0.48, 1.38, 0.20, 0.12, 3.36, 1.65]
    ram = [1.19, 2.39, 2.40, 2.85, 2.85, 2.85, 3.69, 5.23]
    fig, axs = plt.subplots(1, 2, figsize=(6.3, 2.9), sharey=True)
    for ax, v, t, fmt in ((axs[0], mins, "Minutes", "{:.2f}"), (axs[1], ram, "Peak RAM (GB)", "{:.2f}")):
        bars = ax.barh(stages[::-1], v[::-1], color=BLUE, height=0.6)
        for b in bars:
            ax.text(b.get_width() + max(v) * 0.02, b.get_y() + b.get_height() / 2, fmt.format(b.get_width()),
                    va="center", fontsize=8, color=INK)
        ax.set_title(t)
        ax.set_xlim(0, max(v) * 1.22)
        grid_x(ax)
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0)
    fig.tight_layout(w_pad=1.5)
    save(fig, "fig6_8_benchmark.png")


if __name__ == "__main__":
    for f in (fig_methodology, fig_dual_encoder, fig_verification, fig_tree, fig_architecture,
              fig_upload_flow, fig_search_flow, fig_claim_flow, fig_classifier_net, fig_campus_tree,
              fig_dataset, fig_retrieval, fig_inliers, fig_ranking, fig_classifier, fig_owner,
              fig_latency, fig_benchmark):
        f()
