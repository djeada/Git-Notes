"""Figures for notes/10_squashing_commits.md: python notes/resources/10_squashing_commits.py"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from gitviz import C, build, draw, save, use_style
from run_examples import run


def same_tree():
    """The branch of the note before and after the soft reset, with its tree hashes."""
    setup = (ROOT / "examples/10_squashing_commits.sh").read_text()
    # One letter for each message, in the order of the history.
    letters = {
        "Add net price": "A",
        "Add README": "B",
        "Add VAT": "V1",
        "wip": "V2",
        "typo": "V3",
        "fix, really": "V4",
        "Squashed": "S",
    }
    squash = """
git switch -q -c by-hand
git reset -q --soft $(git merge-base main HEAD)
git commit -qm Squashed
"""
    graph = build(setup + squash)
    trees = {}
    for line in run(["git log --all --format='%s%x09%t'"], setup + squash)[0].split("\n"):  # fmt: skip
        message, tree = line.split("\t")
        trees[letters[message]] = tree
    graph["commits"] = {
        letters[c]: [letters[p] for p in parents]
        for c, parents in graph["commits"].items()
    }
    graph["refs"] = {name: letters[at] for name, at in graph["refs"].items()}
    graph["at"] = letters[graph["at"]]
    where = {"A": (0, 0), "B": (1, 0), "S": (5.6, 0)}
    where |= {f"V{i}": (1 + i, 1) for i in (1, 2, 3, 4)}
    fig, ax = plt.subplots(figsize=(10.5, 3.9))
    names = graph["commits"]
    draw(
        ax,
        graph,
        {n: where[n][1] for n in names},
        x={n: where[n][0] for n in names},
        colours={"S": C.aqua},
        below=["main", "vat"],
    )
    same = trees["V4"]
    for commit, tree in trees.items():
        if commit in "AB":
            continue
        side = 1 if where[commit][1] else -1
        ax.annotate(f"tree {tree}", where[commit], (0, side * 21), textcoords="offset points", ha="center", va="bottom" if side > 0 else "top", family="monospace", fontsize=9, color=C.ink if tree == same else C.gray, weight="bold" if tree == same else "normal")  # fmt: skip
    ax.set(xlim=(-0.6, 6.4), ylim=(-0.8, 1.7))
    save(fig, __file__, "squash_same_tree.svg")


def merge_base():
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.2))
    start = """
c() { git commit -q --allow-empty -m "$1"; }
git init -q r; cd r
c A; c B; git switch -qc topic; c T1; c T2; git switch -q main
"""
    end = "; git switch -q topic; c T3; git switch -q main"
    where = {"A": (0, 0), "B": (1, 0), "T1": (2, 1), "T2": (3, 1), "T3": (5, 1)}
    where |= {"M": (4, 0), "S": (4, 0)}
    panels = [
        ("git merge --no-ff -q -m M topic", "After a real merge"),
        (
            "git merge -q --squash topic; git commit -q --allow-empty -m S",
            "After a squash merge",
        ),
    ]
    for ax, (merge, title) in zip(axes, panels):
        graph = build(start + merge + end)
        find = "git log -1 --format=%s $(git merge-base main topic)"
        base = run([start + merge + end, find])[1]
        names = graph["commits"]
        draw(
            ax,
            graph,
            {n: where[n][1] for n in names},
            x={n: where[n][0] for n in names},
            title=title,
            below=["main"],
        )
        x, y = where[base]
        ax.scatter(x, y, s=1150, facecolor="none", edgecolor=C.red, lw=2.2, zorder=5)
        ax.annotate("merge base", (x, y), (0, 22 if y else -36), textcoords="offset points", ha="center", color=C.red, weight="bold")  # fmt: skip
        ax.set(xlim=(-0.6, 5.6), ylim=(-0.9, 1.7))
    save(fig, __file__, "squash_merge_base.svg")


if __name__ == "__main__":
    use_style()
    same_tree()
    merge_base()
