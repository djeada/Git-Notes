"""Figures for notes/15_mono_and_multi_repo.md: python notes/resources/15_mono_and_multi_repo.py"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from gitviz import C, save, use_style


def chain(ax, y, xs, colours):
    """A line of commits at height y; colours maps an index to a colour."""
    for i, x in enumerate(xs):
        if i:
            ax.annotate("", (xs[i - 1], y), (x, y), arrowprops={"arrowstyle": "-|>", "color": "#9a9a9a", "lw": 1.6, "shrinkA": 12, "shrinkB": 12}, zorder=1)  # fmt: skip
        ax.scatter(x, y, s=430, color=colours.get(i, "#c9ced6"), zorder=2)


def rename():
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 3.9), gridspec_kw={"width_ratios": [1, 1.75]})  # fmt: skip
    chain(left, 1, [0, 1, 2], {1: C.orange})
    left.text(1, 1.42, "library, shop and bank\nrenamed together", ha="center", va="bottom", color=C.orange)  # fmt: skip
    left.set_title("Monorepo: one commit")
    left.set(xlim=(-0.6, 2.6), ylim=(-0.6, 2.5))
    rows = {"money": 2, "shop": 1, "bank": 0}
    chain(right, 2, [0, 1, 5], {1: C.orange, 2: C.orange})
    chain(right, 1, [0, 2], {1: C.orange})
    chain(right, 0, [0, 1.6, 3, 4], {3: C.orange})
    for name, y in rows.items():
        right.text(-0.45, y, name, ha="right", va="center", fontweight="bold", color=C.gray)  # fmt: skip
    notes = {(5, 2): "old name\nremoved", (2, 1): "uses the\nnew name", (4, 0): "uses the\nnew name"}  # fmt: skip
    for (x, y), text in notes.items():
        right.text(x + 0.28, y, text, ha="left", va="center", color=C.orange, fontsize=10)  # fmt: skip
    right.text(1, 2.27, "both names", ha="center", color=C.orange, fontsize=10)
    right.annotate("", (5.9, -0.55), (0, -0.55), arrowprops={"arrowstyle": "-|>", "color": C.gray, "lw": 1.2})  # fmt: skip
    right.text(5.9, -0.68, "time", ha="right", va="top", color=C.gray)
    right.set_title("Three repositories: four commits, in this order")
    right.set(xlim=(-1.3, 6.2), ylim=(-0.95, 2.5))
    for ax in (left, right):
        ax.axis("off")
    save(fig, __file__, "repos_rename.svg")


def submodule():
    fig, ax = plt.subplots(figsize=(10, 3.7))
    for x, w, name in ((0, 4.3, "shop.git"), (5.6, 4.3, "money.git")):
        ax.add_patch(FancyBboxPatch((x, 0), w, 3, boxstyle="round,pad=0,rounding_size=0.12", fc="#f5f6f8", ec=C.light))  # fmt: skip
        ax.text(x + 0.2, 2.72, name, fontweight="bold", color=C.gray, va="center")
    rows = [("100644 blob", "shop.sh", C.ink), ("100644 blob", ".gitmodules", C.ink), ("160000 commit", "libs/money", C.orange)]  # fmt: skip
    ax.text(0.3, 2.25, "tree of the newest commit", color=C.gray, fontsize=10)
    for i, (kind, name, colour) in enumerate(rows):
        y = 1.75 - 0.6 * i
        ax.text(0.3, y, kind, family="monospace", va="center", color=colour)
        ax.text(2.55, y, name, family="monospace", va="center", color=colour)
    xs = [6.3, 7.3, 8.3, 9.3]
    chain(ax, 1.5, xs, {1: C.orange})
    ax.annotate("", (xs[1] - 0.1, 1.33), (4.05, 0.55), arrowprops={"arrowstyle": "-|>", "color": C.orange, "lw": 2, "shrinkB": 8, "connectionstyle": "arc3,rad=0.2"})  # fmt: skip
    ax.text(xs[1], 2.0, "the one\nthe shop uses", ha="center", va="center", fontsize=9.5, color=C.orange)  # fmt: skip
    ax.text(xs[3], 2.0, "main", ha="center", va="center", fontsize=9.5, bbox={"boxstyle": "round,pad=0.25", "fc": "#e4e8ee", "ec": "none"})  # fmt: skip
    ax.set(xlim=(-0.1, 10), ylim=(-0.1, 3.1))
    ax.axis("off")
    save(fig, __file__, "repos_submodule.svg")


def clone_kinds():
    kinds = [
        ("full", range(5), range(5), {0, 1, 2, 3}),
        ("--depth 1", [4], [4], {0, 1, 2, 3}),
        ("--filter=blob:none", range(5), [4], {0, 1, 2, 3}),
        ("full + sparse checkout", range(5), range(5), {0, 1}),
    ]
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.6))
    colours = {"commits": C.blue, "trees": C.aqua, "contents": C.orange}
    for ax, (title, history, contents, files) in zip(axes, kinds):
        for row, (kind, colour) in enumerate(colours.items()):
            have = contents if kind == "contents" else history
            for x in range(5):
                ax.scatter(x, 2 - row, s=150, marker="o" if row == 0 else "s", facecolor=colour if x in have else "white", edgecolor=colour if x in have else C.light, linewidth=1.4)  # fmt: skip
        for i in range(4):
            on = i in files
            ax.add_patch(FancyBboxPatch((i * 1.1, -1.75), 0.8, 0.6, boxstyle="round,pad=0,rounding_size=0.08", fc=C.gray if on else "white", ec=C.gray if on else C.light, lw=1.4))  # fmt: skip
        ax.set_title(title, fontsize=11.5)
        ax.set(xlim=(-0.5, 4.6), ylim=(-2.4, 2.5))
        ax.axis("off")
    for row, kind in enumerate(colours):
        axes[0].text(-0.6, 2 - row, kind, ha="right", va="center", color=C.gray)
    axes[0].text(-0.6, -1.45, "files on disk", ha="right", va="center", color=C.gray)
    axes[0].annotate("newest", (4, 0), (0, -13), textcoords="offset points", ha="center", va="top", fontsize=9, color=C.gray)  # fmt: skip
    save(fig, __file__, "repos_clone_kinds.svg")


if __name__ == "__main__":
    use_style()
    rename()
    submodule()
    clone_kinds()
