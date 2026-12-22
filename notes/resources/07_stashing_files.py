"""Figures for notes/07_stashing_files.md: python notes/resources/07_stashing_files.py"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from gitviz import C, build, draw, save, use_style
from run_examples import run

SETUP = (ROOT / "examples/07_stashing_files.sh").read_text()


def what_is_taken():
    """Run each command on the four changes of the note and see which ones disappear."""
    files = {
        "letter.txt": "staged",
        "events.txt": "unstaged",
        "captions.txt": "untracked",
        "preview.html": "ignored",
    }
    options = ["", " -u", " -a", " -- events.txt", " --staged", " --keep-index"]
    fig, ax = plt.subplots(figsize=(9.5, 3.9))
    for row, option in enumerate(options):
        commands = [f"git stash push -q{option}", "git status --short --ignored"]
        left = run(commands, SETUP)[1]
        ax.text(-0.65, row, f"git stash push{option}", va="center", ha="right", family="monospace", fontsize=10.5, color=C.ink)  # fmt: skip
        for column, file in enumerate(files):
            taken = file not in left
            ax.add_patch(plt.Rectangle((column - 0.48, row - 0.44), 0.96, 0.88, fc=C.blue if taken else "#eef1f5", ec="none"))  # fmt: skip
            ax.text(column, row, "stashed" if taken else "stays", ha="center", va="center", color="white" if taken else C.gray, fontsize=10.5)  # fmt: skip
    for column, (file, state) in enumerate(files.items()):
        ax.text(column, -0.95, state, ha="center", weight="bold", fontsize=11.5)
        ax.text(column, -0.62, file, ha="center", family="monospace", fontsize=9, color=C.gray)  # fmt: skip
    ax.set(xlim=(-3.4, 3.55), ylim=(len(options) - 0.5, -1.2))
    ax.axis("off")
    save(fig, __file__, "stash_what_is_taken.svg")


def is_a_commit():
    graph = build(
        """
git init -q r; cd r; echo 1 > a; echo 1 > b; git add .; git commit -qm A
echo 2 > a; git commit -qam B
echo 3 > a; git add a; echo 3 > b; echo 3 > new; git stash push -q -u -m x
""",
    )
    # git names these commits itself; shorten the names to one letter.
    short = {}
    for subject in graph["commits"]:
        first = subject.split()[0]
        short[subject] = {"On": "W", "index": "I", "untracked": "U"}.get(first, subject)
    graph["commits"] = {
        short[name]: [short[p] for p in parents]
        for name, parents in graph["commits"].items()
    }
    graph["refs"] = {
        ref.replace("refs/", ""): short[at] for ref, at in graph["refs"].items()
    }
    graph["at"] = short[graph["at"]]
    where = {"A": (0, 0), "B": (1, 0), "I": (2.2, 1), "W": (3.6, 0), "U": (2.2, -1)}
    fig, ax = plt.subplots(figsize=(9.5, 3.9))
    names = graph["commits"]
    draw(
        ax,
        graph,
        {n: where[n][1] for n in names},
        x={n: where[n][0] for n in names},
        colours=dict.fromkeys("WIU", C.orange),
        below=["main"],
    )
    notes = {
        "W": "your files as they were",
        "I": "what was staged",
        "U": "untracked files (only with -u)",
    }
    for commit, text in notes.items():
        ax.annotate(text, where[commit], (20, 0), textcoords="offset points", va="center", fontsize=10.5, color=C.ink)  # fmt: skip
    ax.set(xlim=(-0.6, 5.4), ylim=(-1.5, 1.5))
    save(fig, __file__, "stash_is_a_commit.svg")


if __name__ == "__main__":
    use_style()
    what_is_taken()
    is_a_commit()
