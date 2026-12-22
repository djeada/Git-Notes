"""Figures for notes/16_dangerous_commands.md: python notes/resources/16_dangerous_commands.py"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from gitviz import C, draw, save, use_style
from run_examples import run

# One repository with each kind of work.
SETUP = """
git init -q r; cd r
echo base > staged.txt; echo base > edited.txt; git add .; git commit -qm A
echo COMMITTED > committed.txt; git add .; git commit -qm B
echo STAGED > staged.txt; git add staged.txt
echo EDITED > edited.txt
echo NEW > new.txt
"""
# Where is a word now? In the files or a commit that a branch reaches: "stays".
# Somewhere in the object store: "can be found". Otherwise: "gone".
FIND = r"""
find_word() {
    if grep -rqs --exclude-dir=.git "$1" . || git grep -q --cached "$1" ||
        git grep -q "$1" $(git rev-list --branches); then echo stays
    elif git cat-file --batch-all-objects --batch-check='%(objectname) %(objecttype)' |
        while read -r id type; do
            [ "$type" = blob ] && git cat-file -p "$id"
        done | grep -q "$1"; then echo findable
    else echo gone; fi
}
"""
COMMANDS = [
    ("git restore .", "git restore ."),
    ("git clean -fd", "git clean -fd"),
    ("git reset --hard", "git reset --hard"),
    ("git reset --hard HEAD~1", "git reset --hard HEAD~1"),
    ("git stash -u; git stash drop", "git stash -u; git stash drop"),
    (
        "git reset --hard HEAD~1, then\nreflog expire and gc --prune=now",
        "git reset --hard HEAD~1; git reflog expire --expire=now --all; git gc --prune=now",
    ),
]


def what_survives():
    kinds = ["COMMITTED", "STAGED", "EDITED", "NEW"]
    heads = ["committed", "staged", "edited,\nnot staged", "new file"]
    looks = {
        "stays": ("#eef1f5", C.gray, "stays"),
        "findable": (C.orange, "white", "can be found"),
        "gone": (C.red, "white", "gone"),
    }
    fig, ax = plt.subplots(figsize=(10, 4.3))
    for row, (label, command) in enumerate(COMMANDS):
        found = run(
            [f"{{ {command}; }} > /dev/null 2>&1"] + [f"find_word {k}" for k in kinds],
            SETUP + FIND,
        )[1:]
        ax.text(-0.65, row, label, va="center", ha="right", family="monospace", fontsize=10, color=C.ink)  # fmt: skip
        for column, state in enumerate(found):
            fill, ink, text = looks[state]
            ax.add_patch(plt.Rectangle((column - 0.48, row - 0.44), 0.96, 0.88, fc=fill, ec="none"))  # fmt: skip
            ax.text(column, row, text, ha="center", va="center", color=ink, fontsize=10.5)  # fmt: skip
    for column, head in enumerate(heads):
        ax.text(column, -0.62, head, ha="center", va="bottom", weight="bold", fontsize=11.5)  # fmt: skip
    ax.set(xlim=(-3.5, 3.55), ylim=(len(COMMANDS) - 0.5, -1.4))
    ax.axis("off")
    save(fig, __file__, "danger_what_survives.svg")


def how_long():
    rows = [
        ("Edit that was never staged", 0, C.red),
        ("Staged content, dropped stash", 14, C.orange),
        ("Commit that is on no branch", 30, C.orange),
        ("Commit on a branch or under a tag", 47, C.blue),
    ]
    fig, ax = plt.subplots(figsize=(9.5, 2.9))
    for row, (label, days, colour) in enumerate(rows):
        ax.barh(row, max(days, 0.25), color=colour, height=0.6)
        ax.text(-0.8, row, label, ha="right", va="center", color=C.ink)
        text = {0: "gone at once", 47: ""}.get(days, f"{days} days")
        ax.text(days + 0.8, row, text, va="center", color=C.ink)
    ax.text(23.5, 3, "no limit", ha="center", va="center", color="white", weight="bold")
    ax.set(xlim=(0, 47), ylim=(3.6, -0.6), yticks=[], xticks=[0, 14, 30])
    ax.set_xlabel("days after the accident (default settings)")
    ax.spines["left"].set_visible(False)
    save(fig, __file__, "danger_how_long.svg")


def filter_history():
    """The history of ``tool`` in the note, with the copies that filter-branch made."""
    setup = (ROOT / "examples/16_dangerous_commands.sh").read_text() + "cd ~/tool\n"
    rewrite = (
        "FILTER_BRANCH_SQUELCH_WARNING=1 git filter-branch --index-filter "
        "'git rm -q --cached --ignore-unmatch key.txt'"
    )
    log = "git log --reverse --all --topo-order --format='%h %p %s'"
    before, _, after = run([log, rewrite, log], setup)
    old = {line.split()[0] for line in before.split("\n")}
    names, parents = {}, {}
    for line in after.split("\n"):
        ids, letter = line.split(":")[0].rsplit(" ", 1)
        commit, *above = ids.split()
        names[commit] = letter if commit in old else letter + "'"
        parents[names[commit]] = [names[p] for p in above]
    old_head = before.split("\n")[-1].split()[0]
    graph = {
        "commits": parents,
        "refs": {"main": "E'", "refs/original/…/main": names[old_head]},
        "head": "main",
        "at": "E'",
    }
    lanes = {n: 0 if n in ("A", "B") or n.endswith("'") else 1 for n in parents}
    x = {n: "ABCDE".index(n[0]) for n in parents}
    colours = {n: C.red if lanes[n] else C.blue for n in parents}
    fig, ax = plt.subplots(figsize=(9.5, 3.4))
    draw(ax, graph, lanes, x=x, colours=colours, below=["main"])
    for commit, name in names.items():
        side = 1 if lanes[name] else -1
        if name in ("E", "E'"):
            side = -side
        ax.annotate(commit, (x[name], lanes[name]), (0, side * 21), textcoords="offset points", ha="center", va="bottom" if side > 0 else "top", family="monospace", fontsize=9.5, color=C.ink)  # fmt: skip
    ax.text(4.35, 1, "with the password", va="center", color=C.red)
    ax.text(4.35, 0, "without it", va="center", color=C.blue)
    ax.set(xlim=(-0.6, 5.6), ylim=(-0.7, 1.6))
    save(fig, __file__, "danger_filter_history.svg")


if __name__ == "__main__":
    use_style()
    what_survives()
    how_long()
    filter_history()
