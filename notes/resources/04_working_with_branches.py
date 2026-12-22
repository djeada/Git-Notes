"""Figures for notes/04_working_with_branches.md: python notes/resources/04_working_with_branches.py"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from gitviz import C, build, draw, save, use_style
from run_examples import run

BASE = """
c() { git commit -q --allow-empty -m "$1"; }
git init -q r; cd r
"""


def panel(ax, script, where, title, **options):
    """Draw the graph of ``script``; ``where`` gives (column, lane) of each commit."""
    graph = build(BASE + script)
    x = {name: where[name][0] for name in graph["commits"]}
    lanes = {name: where[name][1] for name in graph["commits"]}
    draw(ax, graph, lanes, x=x, title=title, **options)


def three_merges():
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 2.9))
    start = "c A; c B; git switch -qc topic; c T1; c T2; git switch -q main; "
    spots = {"A": (0, 0), "B": (1, 0), "T1": (2, 1), "T2": (3, 1), "M": (4, 0)}
    flat = spots | {"T1": (2, 0), "T2": (3, 0)}
    colours = {"T1": C.orange, "T2": C.orange}
    panel(axes[0], start + "git merge -q topic", flat, "Fast-forward", colours=colours, below=["main"])  # fmt: skip
    panel(axes[1], start + "git merge -q --no-ff -m M topic", spots, "--no-ff", below=["main"])  # fmt: skip
    panel(axes[2], start + "c C; git merge -q -m M topic", spots | {"C": (2.5, 0)}, "main had moved on", below=["main"])  # fmt: skip
    for ax in axes:
        ax.set(xlim=(-0.6, 4.7), ylim=(-1, 1.9))
    save(fig, __file__, "branches_three_merges.svg")


def rebase():
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 2.9))
    start = "c A; c B; git switch -qc groups; c G1; c G2; git switch -q main; c C; "
    # Each copy gets a prime, so that the figure can tell it from the original.
    copy = (
        "git switch -q groups; git rebase -q main --exec 'git commit -q --amend"
        ' --allow-empty -m "$(git log -1 --format=%s%x27)"\''
    )
    keep = ["groups@{1}"]
    spots = {"A": (0, 0), "B": (1, 0), "C": (2, 0), "G1": (2, 1), "G2": (3, 1)}
    spots |= {"G1'": (3, 0), "G2'": (4, 0)}
    colours = {"G1'": C.orange, "G2'": C.orange}
    scripts = [
        (start + "git switch -q groups", "Before", []),
        (start + copy, "git rebase main: two copies", keep),
        (
            start + copy + "; git switch -q main; git merge -q groups",
            "Then main fast-forwards",
            keep,
        ),
    ]
    for ax, (script, title, kept) in zip(axes, scripts):
        graph = build(BASE + script, kept)
        names = graph["commits"]
        draw(
            ax,
            graph,
            {n: spots[n][1] for n in names},
            x={n: spots[n][0] for n in names},
            title=title,
            colours=colours,
            below=["main"] + ["groups"] * bool(kept),
        )
        ax.set(xlim=(-0.6, 4.7), ylim=(-1.1, 1.8))
    save(fig, __file__, "branches_rebase.svg")


def three_way():
    """The four versions of price.sh around the first real merge of the note."""
    setup = (ROOT / "examples/04_working_with_branches.sh").read_text()
    steps = [
        "git switch -qc child-price; sed -i 's/child=20/child=15/' price.sh; git commit -qam C",
        "git switch -qc breakfast; echo 'echo \"with breakfast: $((total + 3 * 8)) EUR\"' >> price.sh; git commit -qam B",
        "git switch -qC main child-price; sed -i 's/adult=40/adult=45/' price.sh; git commit -qam A",
        "git merge -q -m M breakfast",
    ]
    show = [f"git show {r}:price.sh" for r in ("child-price", "main^1", "breakfast", "main")]  # fmt: skip
    base, ours, theirs, merged = (t.split("\n") for t in run(steps + show, setup)[4:])
    fig, axes = plt.subplots(2, 2, figsize=(11, 5.2))
    columns = [
        ("Merge base", base, C.ink),
        ("main", ours, C.blue),
        ("breakfast", theirs, C.orange),
        ("Result", merged, C.ink),
    ]
    for ax, (title, lines, colour) in zip(axes.flat, columns):
        for row in range(len(merged)):
            line = lines[row] if row < len(lines) else ""
            source = ours if line in ours and line not in base else theirs
            new = line not in base
            shade = {id(ours): C.blue, id(theirs): C.orange}[id(source)]
            if new:
                ax.axhspan(row - 0.5, row + 0.5, color=shade, alpha=0.2, lw=0)
            ax.text(0.02, row, line, va="center", family="monospace", fontsize=10, color=C.ink)  # fmt: skip
        ax.set(xlim=(0, 1), ylim=(len(merged) - 0.4, -0.6), xticks=[], yticks=[])
        for side in ax.spines.values():
            side.set(visible=True, color=C.light)
        ax.set_title(title, color=colour)
    fig.subplots_adjust(wspace=0.04, hspace=0.3)
    save(fig, __file__, "branches_three_way.svg")


if __name__ == "__main__":
    use_style()
    three_merges()
    three_way()
    rebase()
