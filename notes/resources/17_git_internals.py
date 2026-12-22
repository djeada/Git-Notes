"""Figures for notes/17_git_internals.md: python notes/resources/17_git_internals.py"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from gitviz import C, save, use_style
from run_examples import run

VERSIONS = 60


def box(ax, x, y, w, h, text, colour, filled=True, **style):
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0,rounding_size=0.09",
            fc=colour if filled else "white",
            ec=colour,
            lw=1.5,
            zorder=2,
        )
    )
    style = {"fontsize": 10.5, "color": "white" if filled else C.ink, **style}
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", zorder=3, **style)


def arrow(ax, start, end, colour="#8a8a8a", **style):
    ax.annotate("", end, start, arrowprops={"arrowstyle": "-|>", "color": colour, "lw": 1.6, "shrinkA": 1, "shrinkB": 2, **style}, zorder=1)  # fmt: skip


def name_from_content():
    (name,) = run([r"printf 'hello world\n' | git hash-object --stdin"])
    fig, ax = plt.subplots(figsize=(11.5, 2.9))
    mono = {"family": "monospace"}
    box(ax, 0, 1.5, 1.8, 0.75, r"blob 12\0", C.orange, **mono)
    box(ax, 1.8, 1.5, 2.3, 0.75, r"hello world\n", C.blue, **mono)
    ax.text(0.9, 2.45, "header", ha="center", color=C.orange)
    ax.text(2.95, 2.45, "content", ha="center", color=C.blue)
    box(ax, 5.3, 1.95, 1.3, 0.65, "SHA-1", C.violet)
    box(ax, 5.3, 0.85, 1.3, 0.65, "zlib", C.violet)
    arrow(ax, (4.1, 1.95), (5.3, 2.27))
    arrow(ax, (4.1, 1.8), (5.3, 1.17))
    arrow(ax, (6.6, 2.27), (7.4, 2.27))
    arrow(ax, (6.6, 1.17), (7.4, 1.17))
    ax.text(7.5, 2.27, f"{name[:2]} {name[2:12]}...{name[-6:]}", va="center", fontsize=11, **mono)  # fmt: skip
    ax.text(7.5, 1.17, f".git/objects/{name[:2]}/{name[2:12]}...", va="center", fontsize=11, **mono)  # fmt: skip
    ax.text(7.5, 2.62, "the name", va="center", color=C.gray)
    ax.text(7.5, 0.78, "the file", va="center", color=C.gray)
    arrow(ax, (8.9, 2.05), (8.9, 1.4), C.violet, ls="--")
    ax.set(xlim=(-0.1, 11.8), ylim=(0.6, 2.85))
    ax.axis("off")
    save(fig, __file__, "internals_name_from_content.svg")


def two_commits():
    names = [f"HEAD~{i}{path}" for i in (1, 0) for path in ("", "^{tree}", ":src", ":src/run.sh")]  # fmt: skip
    lines = [
        (
            "git init -q r; cd r; mkdir src; echo 'hello world' > hello.txt; "
            "echo 'echo hi' > src/run.sh; chmod +x src/run.sh; git add .; "
            "tree=$(git write-tree); "
            'commit=$(git commit-tree -m "First, by hand" $tree); '
            "git update-ref refs/heads/main $commit; echo 'echo bye' >> src/run.sh; "
            "git commit -qam 'Say bye'"
        ),
        "for name in HEAD:hello.txt "
        + " ".join(f"'{n}'" for n in names)
        + "; do git rev-parse --short=7 $name; done",
    ]
    hello, *ids = run(lines)[1].split()
    fig, ax = plt.subplots(figsize=(11.5, 4.6))
    w, h = 1.75, 0.72
    kinds = [("commit", C.blue), ("tree /", C.aqua), ("tree src", C.aqua), ("blob run.sh", C.orange)]  # fmt: skip
    for row, (y, group) in enumerate(((3.1, ids[:4]), (0, ids[4:]))):
        for column, ((kind, colour), name) in enumerate(zip(kinds, group)):
            # The hashes of the commits depend on the clock, so only the others are shown.
            label = f"{kind}\n{name}" if column else ("First, by hand", "Say bye")[row]
            box(ax, 2.7 * column, y, w, h, label, colour, fontsize=10)
            if column:
                arrow(ax, (2.7 * (column - 1) + w, y + h / 2), (2.7 * column, y + h / 2))  # fmt: skip
    box(ax, 5.4, 1.55, w, h, f"blob hello.txt\n{hello}", C.orange, fontsize=10)
    arrow(ax, (2.7 + w, 3.2), (5.4, 2.1))
    arrow(ax, (2.7 + w, 0.62), (5.4, 1.72))
    arrow(ax, (w / 2, h), (w / 2, 3.1))
    ax.text(w / 2 + 0.12, 1.9, "parent", color=C.gray, va="center")
    ax.text(7.4, 1.91, "unchanged, used by both", color=C.gray, va="center")
    box(ax, -1.9, 0.1, 1.1, 0.52, "main", "#c9ced6", color=C.ink)
    arrow(ax, (-0.8, 0.36), (0, 0.36))
    ax.set(xlim=(-2, 10.1), ylim=(-0.15, 4))
    ax.axis("off")
    save(fig, __file__, "internals_two_commits.svg")


def packing():
    script = [
        "git init -q r; cd r; git config gc.auto 0; seq 20000 > numbers.txt; git add .",
        (
            f'for i in $(seq {VERSIONS}); do sed -i "$((i * 300))s/$/ changed/" numbers.txt; '
            "git commit -qam v$i; "
            "loose=$(find .git/objects -type f -printf '%s\\n' | awk '{s += $1} END {print s}'); "
            "packed=$(git rev-list --objects HEAD | git pack-objects -q --threads=1 --stdout | wc -c); "
            'echo "$i $loose $packed"; done'
        ),
    ]
    rows = [[int(v) for v in line.split()] for line in run(script)[1].split("\n")]
    n, loose, packed = zip(*rows)
    print(f"{VERSIONS} versions: loose {loose[-1]} bytes, packed {packed[-1]}, one version {packed[0]}")  # fmt: skip
    fig, ax = plt.subplots(figsize=(8, 3.7))
    ax.plot(n, [b / 1000 for b in loose], color=C.orange, lw=2.4)
    ax.plot(n, [b / 1000 for b in packed], color=C.blue, lw=2.4)
    ax.text(n[-1], loose[-1] / 1000 * 0.62, "loose objects", color=C.orange, ha="right")
    ax.text(n[-1], packed[-1] / 1000 + loose[-1] / 1000 * 0.03, "packfile", color=C.blue, ha="right", va="bottom")  # fmt: skip
    ax.set(xlabel="versions of a 109 kB file, one line changed each time", xlim=(0, VERSIONS + 1), ylim=(0, None))  # fmt: skip
    ax.set_title("Size of the object store in kB")
    ax.grid(axis="y", color="#ececec")
    ax.set_axisbelow(True)
    save(fig, __file__, "internals_packing.svg")


if __name__ == "__main__":
    use_style()
    name_from_content()
    two_commits()
    packing()
