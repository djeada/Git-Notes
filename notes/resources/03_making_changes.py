"""Figures for notes/03_making_changes.md: python notes/resources/03_making_changes.py"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from gitviz import C, build, draw, save, use_style
from run_examples import run

PLACES = ["git show HEAD:f", "git show :f", "cat f"]
COLOURS = {"v1": C.gray, "v2": C.blue, "v3": C.orange}


def cell(ax, x, y, text, colour, filled=True):
    box = {"boxstyle": "round,pad=0.5", "fc": colour if filled else "white", "ec": colour}  # fmt: skip
    ax.text(x, y, text, ha="center", va="center", fontsize=10, color="white" if filled else colour, bbox=box)  # fmt: skip


def three_versions():
    """The contents are read back from a real repository after every step."""
    steps = [
        ("start", ":"),
        ("edit", "echo v2 > f"),
        ("git add", "git add f"),
        ("edit again", "echo v3 > f"),
        ("git commit", "git commit -qm B"),
    ]
    commands = [c for _, step in steps for c in [step, *PLACES, "git status --short"]]
    setup = "git init -q r; cd r; echo v1 > f; git add f; git commit -qm A"
    out = iter(run(commands, setup))
    fig, ax = plt.subplots(figsize=(9.5, 3.3))
    names = {"v1": "no yeast", "v2": "yeast", "v3": "yeast, seeds"}
    for col, (title, _) in enumerate(steps):
        next(out)
        ax.text(col, 0.72, title, ha="center", family="monospace" if "git" in title else None, fontweight="bold")  # fmt: skip
        for row in range(3):
            version = next(out)
            cell(ax, col, -row * 0.9, names[version], COLOURS[version])
        code = next(out)[:2].replace(" ", "·")
        ax.text(col, -2.65, code or "clean", ha="center", family="monospace" if code else None, fontsize=12, color=C.ink if code else C.gray)  # fmt: skip
    for y, name in zip((0, -0.9, -1.8), ("last commit", "staging area", "working directory")):  # fmt: skip
        ax.axhspan(y - 0.37, y + 0.37, color="#f3f5f8", zorder=0)
        ax.text(-0.6, y, name, ha="right", va="center")
    ax.text(-0.6, -2.65, "status --short", ha="right", family="monospace")
    ax.set(xlim=(-1.9, 4.5), ylim=(-2.9, 1))
    ax.axis("off")
    save(fig, __file__, "making_three_versions.svg")


def reset_modes():
    setup = "git init -q r; cd r; echo v1 > f; git add f; git commit -qm A; echo v2 > f; git commit -qam B"
    modes = ["--soft", "--mixed", "--hard"]
    fig, ax = plt.subplots(figsize=(8.5, 3))
    for col, mode in enumerate(["before", *modes]):
        step = ":" if mode == "before" else f"git reset {mode} HEAD~1"
        versions = run([step, *PLACES], setup)[1:]
        ax.text(col, 0.72, mode, ha="center", family="monospace" if col else None, fontweight="bold")  # fmt: skip
        for row, version in enumerate(versions):
            back = version == "v1"
            cell(ax, col, -row * 0.9, "without cake" if back else "with cake", C.gray if back else C.blue, not back)  # fmt: skip
    for y, name in zip((0, -0.9, -1.8), ("branch", "staging area", "working directory")):  # fmt: skip
        ax.axhspan(y - 0.37, y + 0.37, color="#f3f5f8", zorder=0)
        ax.text(-0.6, y, name, ha="right", va="center")
    ax.set(xlim=(-1.9, 3.5), ylim=(-2.25, 1))
    ax.axis("off")
    ax.set_title("git reset HEAD~1")
    save(fig, __file__, "making_reset_modes.svg")


def reset_revert():
    base = "c() { git commit -q --allow-empty -m $1; }; git init -q r; cd r; c A; c B; c C; "
    lanes = {"A": 0, "B": 0, "C": 0, "-C": 0}
    fig, axes = plt.subplots(1, 3, figsize=(12, 2))
    draw(axes[0], build(base), {k: 0 for k in "ABC"}, title="Before")
    reset = build(base + "git reset -q --hard HEAD~1", keep=["ORIG_HEAD"])
    draw(axes[1], reset, {k: 0 for k in "ABC"}, title="git reset HEAD~1")
    draw(axes[2], build(base + "c -C"), lanes, title="git revert HEAD", colours={"-C": C.orange})  # fmt: skip
    for ax in axes:
        ax.set(xlim=(-0.6, 3.6), ylim=(-0.5, 0.9))
    save(fig, __file__, "making_reset_revert.svg")


if __name__ == "__main__":
    use_style()
    three_versions()
    reset_modes()
    reset_revert()
