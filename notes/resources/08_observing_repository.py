"""Figures for notes/08: python notes/resources/08_observing_repository.py"""

import re
import sys
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from gitviz import C, build, draw, save, use_style
from run_examples import run

SETUP = Path(__file__).resolve().parents[2] / "examples" / (Path(__file__).stem + ".sh")


def diff_pairs():
    fig, ax = plt.subplots(figsize=(8.5, 2.9))
    places = [("last commit", C.blue), ("staging area", C.aqua), ("working directory", C.orange)]  # fmt: skip
    for i, (name, colour) in enumerate(places):
        ax.plot([i, i], [0.1, 2.5], color=colour, lw=3, solid_capstyle="round")
        ax.text(i, 2.65, name, ha="center", fontweight="bold")
    pairs = [
        (0, 1, 1.9, "git diff --staged", "what will be committed"),
        (1, 2, 1.9, "git diff", "what you could still add"),
        (0, 2, 0.75, "git diff HEAD", "both together"),
    ]
    for a, b, y, command, meaning in pairs:
        ax.annotate("", (b, y), (a, y), arrowprops={"arrowstyle": "<|-|>", "color": C.ink, "lw": 1.5, "shrinkA": 5, "shrinkB": 5})  # fmt: skip
        box = {"fc": "white", "ec": "none", "pad": 1}
        ax.text((a + b) / 2, y + 0.13, command, ha="center", family="monospace", fontsize=11, bbox=box, zorder=3)  # fmt: skip
        ax.text((a + b) / 2, y - 0.14, meaning, ha="center", va="top", color=C.gray, fontsize=9.5, bbox=box, zorder=3)  # fmt: skip
    ax.set(xlim=(-0.35, 2.4), ylim=(0, 2.95))
    ax.axis("off")
    save(fig, __file__, "observing_diff_pairs.svg")


def dots():
    graph = build("""
c() { git commit -q --allow-empty -m "$1"; }
git init -q r; cd r; c A; c B; git switch -qc discount; c E; c F
git switch -q main; c C; c D
""")
    lanes = {"A": 0, "B": 0, "C": 0, "D": 0, "E": 1, "F": 1}
    x = {"A": 0, "B": 1, "C": 2, "D": 3, "E": 2, "F": 3}
    pale = "#c4c8ce"
    panels = [
        ("git log main..discount", "EF", None, "lists E and F"),
        ("git diff main..discount", "DF", "D", "compares D with F"),
        ("git diff main...discount", "BF", "B", "compares B with F"),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(12, 3))
    for ax, (title, marked, start, text) in zip(axes, panels):
        colours = {n: (C.orange if n in "EF" else C.blue) if n in marked else pale for n in lanes}  # fmt: skip
        draw(ax, graph, lanes, x=x, title=title, colours=colours, below=["main"])
        ax.title.set_family("monospace")
        if start:
            bend = "arc3,rad=0.12" if start == "B" else "arc3,rad=0.45"
            ax.annotate("", (x["F"], 1), (x[start], 0), arrowprops={"arrowstyle": "<|-|>", "color": C.red, "lw": 2, "shrinkA": 15, "shrinkB": 15, "connectionstyle": bend}, zorder=5)  # fmt: skip
        ax.text(0, -1.0, text, color=C.gray)
        ax.set(xlim=(-0.6, 3.9), ylim=(-1.15, 1.95))
    save(fig, __file__, "observing_dots.svg")


def bisect():
    """Run the bisection of the note and plot the candidates it still has."""
    commands = [
        "git rev-list --reverse v1.0..main",
        "echo 'test \"$(echo tea 10.00 | ./total.sh)\" = 11.90' > ~/check.sh",
        "git bisect start main v1.0; git bisect run sh ~/check.sh",
        "git bisect log",
    ]
    hashes, _, _, log = run(commands, SETUP.read_text())
    order = {h: i for i, h in enumerate(hashes.split(), 1)}
    steps = re.findall(r"^# (good|bad): \[(\w+)\] (.*)$", log, flags=re.MULTILINE)
    low, high = 0, len(order)
    fig, ax = plt.subplots(figsize=(9, 3.6))
    row = 0
    ax.barh(row, high - low, left=low + 0.5, height=0.5, color="#dfe6ee")
    ax.text(high + 1, row, f"{high - low} candidates", va="center", color=C.gray)
    for verdict, commit, subject in steps:
        if commit not in order or order[commit] == len(order):
            continue
        here = order[commit]
        colour = C.red if verdict == "bad" else C.aqua
        ax.scatter(here, row, s=90, color=colour, zorder=3)
        ax.annotate(f"{subject}: {verdict}", (here, row), (0, -8), textcoords="offset points", ha="center", va="top", fontsize=8.5, color=colour)  # fmt: skip
        low, high = (low, here) if verdict == "bad" else (here, high)
        row -= 1
        ax.barh(row, high - low, left=low + 0.5, height=0.5, color="#dfe6ee")
        count = high - low
        ax.text(len(order) + 1, row, f"{count} candidate{'s' * (count > 1)}", va="center", color=C.gray)  # fmt: skip
    print(f"{-row} tests, found number {high}")
    ax.scatter(high, row, s=90, color=C.red, zorder=3)
    ax.text(high + 1.2, row, "Indent total.sh", va="center", color=C.red)
    ax.spines["left"].set_visible(False)
    ax.set(yticks=[], xlim=(0, 47), xticks=[1, 10, 20, 30, 38], ylim=(row - 0.6, 0.5))
    ax.set_xlabel("commits after v1.0, oldest first", loc="left")
    ax.set_title("Every test halves the range in which the mistake can be")
    save(fig, __file__, "observing_bisect.svg")


if __name__ == "__main__":
    use_style()
    diff_pairs()
    dots()
    bisect()
