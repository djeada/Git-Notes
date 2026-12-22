"""Figures for notes/01: python notes/resources/01_introduction_to_version_control.py"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from gitviz import C, save, use_style
from run_examples import run

SETUP = Path(__file__).resolve().parents[2] / "examples" / (Path(__file__).stem + ".sh")


def snapshots():
    """Which file contents each commit of the example adds, read from the repository."""
    commits = run(["git rev-list --reverse HEAD"], SETUP.read_text())[0].split()
    trees = run([f"git ls-tree --abbrev=7 {c}" for c in commits], SETUP.read_text())
    subjects = ["first commit", "yeast in bread", "more salt in soup", "buy yeast"]
    fig, ax = plt.subplots(figsize=(8.5, 3.1))
    files, last = ["bread.txt", "soup.txt", "shopping.txt"], {}
    for col, tree in enumerate(trees):
        blobs = {line.split("\t")[1]: line.split()[2] for line in tree.split("\n")}
        for row, name in enumerate(files):
            new = last.get(name) != blobs[name]
            box = {
                "boxstyle": "round,pad=0.45",
                "fc": C.blue if new else "white",
                "ec": C.blue if new else "#9a9a9a",
                "ls": "-" if new else "--",
            }
            colour = "white" if new else C.gray
            ax.text(col, -row, blobs[name], ha="center", va="center", family="monospace", fontsize=10.5, color=colour, bbox=box)  # fmt: skip
            if not new:
                ax.annotate("", (col - 0.62, -row), (col - 0.36, -row), arrowprops={"arrowstyle": "-|>", "color": "#9a9a9a"})  # fmt: skip
            last[name] = blobs[name]
        ax.text(col, 0.95, commits[col][:7], ha="center", fontweight="bold")
        ax.text(col, 0.62, subjects[col], ha="center", fontsize=9.5, color=C.gray)
    for row, name in enumerate(files):
        ax.text(-0.65, -row, name, ha="right", va="center")
    ax.set(xlim=(-1.6, 3.5), ylim=(-2.4, 1.2))
    ax.axis("off")
    ax.set_title("Blue: content stored with this commit. Dashed: already there")
    save(fig, __file__, "intro_snapshots.svg")


def three_areas():
    fig, ax = plt.subplots(figsize=(9, 3))
    places = [
        ("Working directory", "the files you edit", C.orange),
        ("Staging area", "the next commit", C.aqua),
        ("Repository", "all commits, in .git", C.blue),
    ]
    for i, (name, what, colour) in enumerate(places):
        ax.add_patch(plt.Rectangle((i * 3, 0), 1.9, 2, fc=colour, alpha=0.13, ec="none"))  # fmt: skip
        ax.add_patch(plt.Rectangle((i * 3, 1.93), 1.9, 0.07, fc=colour, ec="none"))
        ax.text(i * 3 + 0.95, 1.2, name, ha="center", fontweight="bold")
        ax.text(i * 3 + 0.95, 0.75, what, ha="center", fontsize=9, color=C.gray)
    arrows = [
        (1.9, 3, 1.45, "git add"),
        (4.9, 6, 1.45, "git commit"),
        (6, 4.9, 0.55, "git restore\n--staged"),
        (3, 1.9, 0.55, "git restore"),
    ]
    for start, end, y, text in arrows:
        ax.annotate("", (end, y), (start, y), arrowprops={"arrowstyle": "-|>", "color": C.ink, "lw": 1.5, "shrinkA": 4, "shrinkB": 4})  # fmt: skip
        up = y > 1
        ax.text((start + end) / 2, y + (0.1 if up else -0.12), text, ha="center", va="bottom" if up else "top", family="monospace", fontsize=9)  # fmt: skip
    ax.set(xlim=(-0.1, 8), ylim=(-0.1, 2.1))
    ax.axis("off")
    save(fig, __file__, "intro_three_areas.svg")


def sizes(commits=20):
    """Size of .git in MB after each commit of a text file and of a random file."""
    script = f"""
git init -q r; cd r; git config gc.auto 0
for i in $(seq {commits}); do
  if [ KIND = text ]; then
    seq -f 'line %06.0f of a long text file, unchanged' 21000 | sed "$((i * 900))s/.*/edit $i/" > f
  else head -c 1000000 /dev/urandom > f; fi
  git add f; git commit -qm $i; git gc -q --prune=now; du -sb .git/objects | cut -f1
done"""
    return {
        kind: [int(n) / 1e6 for n in run([script.replace("KIND", kind)])[0].split()]
        for kind in ("text", "binary")
    }


def repository_size():
    data = sizes()
    print({kind: round(values[-1], 2) for kind, values in data.items()}, "MB")
    fig, ax = plt.subplots(figsize=(7, 3.3))
    names = {"text": "1 MB of text, one line\nchanged per commit", "binary": "1 MB of random bytes,\nall changed"}  # fmt: skip
    for kind, colour in (("text", C.blue), ("binary", C.orange)):
        steps = range(1, len(data[kind]) + 1)
        ax.plot(steps, data[kind], "o-", color=colour, ms=4)
        ax.text(
            steps[-1] + 0.5,
            data[kind][-1] + 0.9 * (kind == "text"),
            names[kind],
            color=colour,
            va="center",
        )
    ax.set(xlabel="commits", xticks=[1, 5, 10, 15, 20], xlim=(0, 20.5), ylim=(-0.5, 21))
    ax.set_title("Stored data in MB, after packing with git gc")
    save(fig, __file__, "intro_repository_size.svg")


if __name__ == "__main__":
    use_style()
    snapshots()
    three_areas()
    repository_size()
