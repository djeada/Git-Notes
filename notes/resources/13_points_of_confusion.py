"""Figures for notes/13: python notes/resources/13_points_of_confusion.py"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from gitviz import C, build, draw, save, use_style

COMMIT = 'c() { git commit -q --allow-empty -m "$1"; }\n'


def origin_main():
    base = (
        COMMIT
        + """
git init -q w; cd w; c A; c B; cd ..; git clone -q --bare w server.git
git clone -q server.git bob; git clone -q server.git mine
cd bob; c S; git push -q; cd ../mine
"""
    )
    stages = [
        ("After Bob's push", ""),
        ("After git fetch", "git fetch -q"),
        ("After git merge origin/main", "git merge -q origin/main"),
    ]
    fig, axes = plt.subplots(2, 3, figsize=(12, 3.9))
    script = base
    for col, (title, step) in enumerate(stages):
        script += step + "\n"
        for ax, where, names in (
            (axes[0, col], "cd ../server.git", ["main"]),
            (axes[1, col], "", ["main", "origin/main"]),
        ):
            graph = build(script + where)
            lanes = {name: 0 for name in graph["commits"]}
            draw(ax, graph, lanes, refs=names, below=["main"], colours={"S": C.orange})
            ax.set(xlim=(-0.6, 2.7), ylim=(-0.75, 0.75))
        axes[0, col].set_title(title)
    for ax, name in zip(axes[:, 0], ("server", "your clone")):
        ax.text(-0.75, 0, name, ha="right", va="center", color=C.gray)
    save(fig, __file__, "confusion_origin_main.svg")


def ours_theirs():
    base = COMMIT + "git init -q r; cd r; c A; git switch -qc topic; c 3g; git switch -q main; c 8g; "  # fmt: skip
    lanes = {"A": 0, "3g": 1, "8g": 0}
    x = {"A": 0, "3g": 1.3, "8g": 1.3}
    fig, axes = plt.subplots(1, 2, figsize=(10, 2.9))
    panels = [
        ("On topic: git merge main", "git switch -q topic", "3g", "8g"),
        ("On topic: git rebase main", "git switch -q --detach main", "8g", "3g"),
    ]
    for ax, (title, step, ours, theirs) in zip(axes, panels):
        draw(ax, build(base + step), lanes, x=x, title=title, below=["main", "HEAD"])
        for commit, side in ((ours, "ours"), (theirs, "theirs")):
            owner = "your commit" if commit == "3g" else "the others' commit"
            ax.text(1.75, lanes[commit] + 0.1, side, fontweight="bold", va="center", color=C.violet if side == "ours" else C.ink)  # fmt: skip
            ax.text(1.75, lanes[commit] - 0.17, owner, fontsize=9, va="center", color=C.gray)  # fmt: skip
        ax.set(xlim=(-0.4, 3), ylim=(-0.9, 1.6))
    save(fig, __file__, "confusion_ours_theirs.svg")


if __name__ == "__main__":
    use_style()
    origin_main()
    ours_theirs()
