"""Figures for notes/05_head.md: python notes/resources/05_head.py"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from gitviz import C, build, draw, save, use_style

BASE = """
c() { git commit -q --allow-empty -m "$1"; }
git init -q r; cd r
c A; c B; git switch -qc soup; c S; git switch -q main; c C
"""
LANES = {"A": 0, "B": 0, "C": 0, "S": 1, "D": 0, "M": 0, "R": -1}
X = {"A": 0, "B": 1, "S": 2.5, "C": 2, "D": 3, "M": 4, "R": 3}


def pick(graph, table):
    return {name: table[name] for name in graph["commits"]}


def panel(ax, script, title, keep=(), **options):
    graph = build(BASE + script, keep)
    draw(ax, graph, pick(graph, LANES), x=pick(graph, X), title=title, **options)
    return graph


def commit_and_switch():
    fig, axes = plt.subplots(1, 3, figsize=(12, 2.7))
    panel(axes[0], "", "Before", below=["main"])
    panel(axes[1], "c D", "git commit: the branch moves", below=["main"])
    panel(axes[2], "c D; git switch -q soup", "git switch: HEAD moves", below=["main"])
    for ax in axes:
        ax.set(xlim=(-0.6, 3.6), ylim=(-0.9, 1.9))
    save(fig, __file__, "head_commit_and_switch.svg")


def relative_names():
    fig, ax = plt.subplots(figsize=(8.5, 3.2))
    x = {**X, "S": 3}
    graph = build(BASE + "c D; git merge -q --no-ff -m M soup")
    draw(ax, graph, pick(graph, LANES), x=pick(graph, x), refs=["main"], below=["main"])
    names = {
        "D": "HEAD~1\nHEAD^1",
        "C": "HEAD~2",
        "B": "HEAD~3\nHEAD^2~1",
        "A": "HEAD~4",
    }
    for commit, label in names.items():
        ax.annotate(label, (x[commit], 0), (0, -20), textcoords="offset points", ha="center", va="top", family="monospace", fontsize=10, color=C.ink)  # fmt: skip
    ax.annotate("HEAD^2", (x["S"], 1), (0, 20), textcoords="offset points", ha="center", va="bottom", family="monospace", fontsize=10, color=C.ink)  # fmt: skip
    ax.set(ylim=(-0.95, 1.6))
    save(fig, __file__, "head_relative_names.svg")


def detached_commit():
    fig, axes = plt.subplots(1, 3, figsize=(12, 2.7))
    away = "git switch -q --detach HEAD~1; c R"
    colour = {
        "colours": {"R": C.orange},
        "refs": ["main", "rye"],
        "below": ["rye", "HEAD"],
    }
    start = "git branch -qD soup; c D; "
    panel(axes[0], start + away, "Only HEAD leads to R", **colour)
    panel(axes[1], start + away + "; git switch -q main", "Nothing leads to R", keep=["HEAD@{1}"], **colour)  # fmt: skip
    panel(axes[2], start + away + "; git switch -q main; git branch rye HEAD@{1}", "A branch gives it a name", **colour)  # fmt: skip
    for ax in axes:
        ax.set(xlim=(-0.6, 3.6), ylim=(-1.9, 0.9))
    save(fig, __file__, "head_detached_commit.svg")


if __name__ == "__main__":
    use_style()
    commit_and_switch()
    relative_names()
    detached_commit()
