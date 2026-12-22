"""Figures for notes/14_branching_strategies.md: python notes/resources/14_branching_strategies.py"""

import sys
from math import comb
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from gitviz import C, build, draw, save, use_style

FILES, PER_DAY = 400, 4
BASE = """
c() { git commit -q --allow-empty -m "$1"; }
m() { git merge -q --no-ff -m "$2" "$1"; }
git init -q r; cd r; c A; git tag v1.0
"""


def cost_of_waiting():
    days = range(1, 16)
    size = [PER_DAY * d for d in days]
    common = [k * k / FILES for k in size]
    daily = [d * PER_DAY**2 / FILES for d in days]
    overlap = [1 - comb(FILES - k, k) / comb(FILES, k) for k in size]
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 3.7))
    left.plot(days, common, color=C.orange, lw=2.2, marker="o", ms=4)
    left.plot(days, daily, color=C.blue, lw=2.2, marker="o", ms=4)
    left.text(11.6, 6.6, "one merge\nat the end", color=C.orange, ha="right", va="bottom")  # fmt: skip
    left.text(15, 1.0, "a merge every day, total", color=C.blue, ha="right")
    left.set_title("Files changed on both sides, average")
    right.plot(days, [100 * p for p in overlap], color=C.orange, lw=2.2, marker="o", ms=4)  # fmt: skip
    for d in (1, 5, 10):
        value = 100 * overlap[d - 1]
        right.annotate(f"{value:.0f} %", (d, value), (9, -9 if d > 1 else 0), textcoords="offset points", va="top" if d > 1 else "center")  # fmt: skip
    right.set_ylim(0, 106)
    right.set_title("Probability of any common file, in %")
    for ax in (left, right):
        ax.set_xlabel("days until the merge")
        ax.grid(axis="y", color="#ececec")
        ax.set_axisbelow(True)
    left.set_ylim(0)
    fig.tight_layout(w_pad=3)
    save(fig, __file__, "strategies_cost_of_waiting.svg")


def three_flows():
    fig, axes = plt.subplots(3, 1, figsize=(10.5, 8))
    github = build(
        BASE + "git switch -qc f; c F1; c F2; git switch -q main; m f M1\n"
        "git switch -qc x; c X; git switch -q main; m x M2; git switch -qc g; c G\n"
        "git switch -q main; git branch -qD f x"
    )
    lanes = {"A": 0, "F1": 1, "F2": 1, "M1": 0, "X": 1, "M2": 0, "G": 1}
    x = {"A": 0, "F1": 1, "F2": 2, "M1": 3, "X": 4, "M2": 5, "G": 6}
    draw(axes[0], github, lanes, x=x, refs=["main", "g"], below=["main"], title="GitHub flow: short branches, each merged by a pull request")  # fmt: skip

    trunk = build(BASE + "for i in F1 G1 F2 X G2 F3 H1; do c $i; done")
    names = list(trunk["commits"])
    colours = {n: C.orange for n in names if n[0] == "F"}
    colours |= {n: C.aqua for n in names if n[0] == "G"}
    draw(axes[1], trunk, {n: 0 for n in names}, refs=["main"], below=["main"], colours=colours, title="Trunk-based: small steps of several features, unfinished ones switched off")  # fmt: skip

    release = build(
        BASE + 'c F; c X; git switch -qc release/1.0 v1.0; c "X\'"; git tag v1.0.1\n'
        'git switch -q main; c G; git tag v1.1; git switch -qc release/1.1; c "Y\'"\n'
        "git tag v1.1.1; git switch -q main; c Y; c H"
    )
    lanes = {"A": 0, "F": 0, "X": 0, "X'": -1, "G": 0, "Y'": -1, "Y": 0, "H": 0}
    x = {"A": 0, "F": 1, "X": 2, "X'": 3, "G": 3, "Y": 4, "Y'": 5, "H": 5}
    draw(axes[2], release, lanes, x=x, below=["release/1.0", "release/1.1", "v1.0.1", "v1.1.1"], colours={"X'": C.orange, "Y'": C.orange}, title="Release branches: fixes are copied from main to the versions still in use")  # fmt: skip
    for source, copy in (("X", "X'"), ("Y", "Y'")):
        axes[2].annotate("", (x[copy], -1), (x[source], 0), arrowprops={"arrowstyle": "-|>", "color": C.orange, "ls": ":", "lw": 1.8, "shrinkA": 14, "shrinkB": 14})  # fmt: skip
    axes[2].text(2.62, -0.42, "cherry-pick", color=C.orange, fontsize=10, ha="left")
    for ax in axes:
        ax.set_xlim(-0.6, 7.4)
    save(fig, __file__, "strategies_three_flows.svg")


def git_flow():
    script = (
        BASE
        + """
    git switch -qc develop; c D; git switch -qc feature/F; c F; git switch -q develop; m feature/F M1
    git switch -q main; git switch -qc hotfix/1.0.1; c X; git switch -q main; m hotfix/1.0.1 H1; git tag v1.0.1
    git switch -q develop; m hotfix/1.0.1 M2; git switch -qc release/1.1; c R
    git switch -q develop; git switch -qc feature/G; c G; git switch -q main; m release/1.1 H2; git tag v1.1
    git switch -q develop; m release/1.1 M3; m feature/G M4
    """
    )
    graph = build(script)
    lanes = {"A": 0, "X": 1, "H1": 0, "R": 2, "H2": 0, "D": 3, "M1": 3, "M2": 3, "M3": 3, "M4": 3, "F": 4, "G": 4}  # fmt: skip
    x = {"A": 0, "D": 1, "F": 2, "M1": 3, "X": 3.4, "H1": 4.4, "M2": 5, "R": 6, "G": 6.2, "H2": 7, "M3": 7.4, "M4": 8.4}  # fmt: skip
    colour = {0: C.blue, 1: C.red, 2: C.orange, 3: C.aqua, 4: C.gray}
    fig, ax = plt.subplots(figsize=(11.5, 5.6))
    draw(ax, graph, lanes, x=x, refs=["v1.0", "v1.0.1", "v1.1"], below=["v1.0", "v1.0.1", "v1.1"], colours={k: colour[v] for k, v in lanes.items()})  # fmt: skip
    for lane, name in enumerate(["main", "hotfix/*", "release/*", "develop", "feature/*"]):  # fmt: skip
        ax.text(-0.7, lane, name, ha="right", va="center", family="monospace", color=colour[lane], fontweight="bold")  # fmt: skip
        ax.axhline(lane, color="#f0f0f0", lw=14, zorder=0)
    ax.set(xlim=(-2.1, 8.9), ylim=(-0.75, 4.4))
    save(fig, __file__, "strategies_git_flow.svg")


if __name__ == "__main__":
    use_style()
    cost_of_waiting()
    three_flows()
    git_flow()
