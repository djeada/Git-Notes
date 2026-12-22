"""Figures for notes/06_tags.md: python notes/resources/06_tags.py"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from gitviz import C, build, draw, save, use_style
from run_examples import run


def two_kinds():
    """The objects behind before-cleanup and v1.1.0, with the hashes of the note."""
    setup = (ROOT / "examples/06_tags.sh").read_text()
    commands = [
        "git log --oneline; git tag",  # the clock runs with every git command
        'git tag -a v1.1.0 -m "Walking time includes the climb" HEAD~2',
        "git tag before-cleanup",
        "git rev-parse --short v1.1.0",
        "git rev-parse --short v1.1.0^{commit}",
        "git rev-parse --short before-cleanup",
    ]
    tag, released, latest = run(commands, setup)[3:]
    fig, ax = plt.subplots(figsize=(10, 3.4))

    def box(x, y, width, head, lines, colour):
        ax.add_patch(plt.Rectangle((x, y - 0.42), width, 0.84, fc="white", ec=colour, lw=1.8))  # fmt: skip
        ax.text(x + 0.1, y + 0.36, head, va="top", weight="bold", color=colour, fontsize=10.5)  # fmt: skip
        ax.text(x + 0.1, y + 0.1, "\n".join(lines), va="top", family="monospace", fontsize=9.5, color=C.ink)  # fmt: skip

    def name(x, y, text):
        ax.text(x, y, text, ha="center", va="center", fontsize=10.5, color=C.ink, bbox={"boxstyle": "round,pad=0.35", "fc": "#eef1f5", "ec": "none"})  # fmt: skip

    def arrow(x0, x1, y):
        ax.annotate("", (x1, y), (x0, y), arrowprops={"arrowstyle": "-|>", "color": C.gray, "lw": 1.6})  # fmt: skip

    name(0.9, 1.2, "before-cleanup")
    arrow(1.75, 6.4, 1.2)
    box(6.45, 1.2, 2.6, f"commit {latest}", ["Add README"], C.blue)
    name(0.9, 0, "v1.1.0")
    arrow(1.4, 2.35, 0)
    box(2.4, 0, 2.9, f"tag object {tag}", ["tagger Ada, date", "message"], C.orange)
    arrow(5.35, 6.4, 0)
    box(6.45, 0, 2.6, f"commit {released}", ["Add time for", "the climb"], C.blue)
    ax.set(xlim=(0, 9.2), ylim=(-0.6, 2.05))
    for x, title in ((0.9, "Name"), (3.85, "Tag object"), (7.75, "Commit")):
        ax.text(x, 1.85, title, ha="center", weight="bold", fontsize=12)
    ax.axis("off")
    save(fig, __file__, "tags_two_kinds.svg")


def describe():
    script = """
c() { git commit -q --allow-empty -m "$1"; }
git init -q r; cd r
c A; git tag -a v1.0.0 -m x; c B; c C; git tag -a v1.1.0 -m x
git switch -qc fix; c F; git tag -a v1.1.1 -m x; c G; git switch -q main; c D; c E
"""
    graph = build(script)
    where = {"A": (0, 0), "B": (1, 0), "C": (2, 0), "D": (3, 0), "E": (4, 0)}
    where |= {"F": (3, 1), "G": (4, 1)}
    fig, ax = plt.subplots(figsize=(10.5, 3.6))
    names = graph["commits"]
    draw(ax, graph, {n: where[n][1] for n in names}, x={n: where[n][0] for n in names})
    texts = run(
        [script]
        + [f"git describe $(git log --all --format=%h --grep='^{n}$')" for n in names]
    )[1:]
    for commit, text in zip(names, texts):
        ax.annotate(text, where[commit], (0, -21), textcoords="offset points", ha="center", va="top", family="monospace", fontsize=9.5, color=C.ink)  # fmt: skip
    ax.set(xlim=(-0.6, 4.7), ylim=(-0.6, 1.7))
    save(fig, __file__, "tags_describe.svg")


if __name__ == "__main__":
    use_style()
    two_kinds()
    describe()
