"""Figures for notes/11_archive.md: python notes/resources/11_archive.py"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from gitviz import C, build, draw, save, use_style


def box(ax, x, y, w, h, text, on, colour):
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle="round,pad=0,rounding_size=0.08",
            fc=colour if on else "white",
            ec=colour if on else C.light,
            lw=1.4,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=10, color="white" if on else "#9a9a9a")  # fmt: skip


def what_is_inside():
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.9))
    panels = [
        ("git archive v1.0", C.orange, {"v1"}),
        ("git bundle --all", C.blue, {"v0", "v1", "v2", "refs"}),
        ("copy of the folder", C.gray, {"v0", "v1", "v2", "refs", "local", "work"}),
    ]
    for ax, (title, colour, inside) in zip(axes, panels):
        box(ax, 0, 3.1, 4, 0.7, "working files, edits, untracked", "work" in inside, colour)  # fmt: skip
        box(ax, 0, 2.1, 4, 0.7, "config, hooks, reflog, index", "local" in inside, colour)  # fmt: skip
        box(ax, 0, 1.1, 4, 0.7, "branches and tags", "refs" in inside, colour)
        for i, text in enumerate(
            ["older\ncommits", "snapshot\nv1.0", "newer\ncommits"]
        ):
            box(ax, 1.4 * i, 0, 1.2, 0.8, text, f"v{i}" in inside, colour)
        ax.set(xlim=(-0.1, 4.1), ylim=(-0.1, 3.9))
        ax.axis("off")
        ax.set_title(title)
    save(fig, __file__, "archive_what_is_inside.svg")


def bundles():
    fig, axes = plt.subplots(1, 2, figsize=(12, 3))
    start = """
    c() { git commit -q --allow-empty -m "$1"; }
    git init -q r; cd r; c A; c B; git tag v1.0; c C; git switch -qc euro; c E
    git switch -q main; c D; git tag sent; """
    lanes = {"A": 0, "B": 0, "C": 0, "D": 0, "E": 1, "N": 0}
    x = {"A": 0, "B": 1, "C": 2, "D": 3, "E": 3, "N": 4}
    panels = [
        ("git bundle create till.bundle --all", "", (-0.45, 3.9), 1.95),
        ("git bundle create update.bundle sent..main", "c N", (3.55, 0.9), 0.95),
    ]
    for ax, (title, step, (left, width), height) in zip(axes, panels):
        graph = build(start + step)
        known = graph["commits"]
        ax.add_patch(FancyBboxPatch((left, -0.34), width, height, boxstyle="round,pad=0,rounding_size=0.15", fc="#e3effc", ec=C.blue, ls="--", lw=1.3, zorder=0))  # fmt: skip
        draw(ax, graph, {k: lanes[k] for k in known}, x={k: x[k] for k in known}, below=["main", "v1.0", "sent"], title=title)  # fmt: skip
        ax.set(xlim=(-0.7, 4.7), ylim=(-1.35, 1.75))
    save(fig, __file__, "archive_bundles.svg")


if __name__ == "__main__":
    use_style()
    what_is_inside()
    bundles()
