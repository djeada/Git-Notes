"""Figures for notes/09_synchronization.md: python notes/resources/09_synchronization.py"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from gitviz import C, build, draw, save, use_style

BASE = """
c() { git -C "$1" commit -q --allow-empty -m "$2"; }
git init -q --bare server.git
git clone -q server.git ada; git clone -q server.git ben
c ada A; c ada B; git -C ada push -q origin main; git -C ben pull -q
git -C ada config pull.rebase true
"""
LANES = {"A": 0, "B": 0, "S": 0}
GREY = "#777777"


def side(ax, text):
    ax.text(-0.16, 0.42, text, transform=ax.transAxes, ha="center", va="center", fontsize=11.5, color=GREY, fontweight="bold")  # fmt: skip


def fetch_then_merge():
    fig, axes = plt.subplots(2, 3, figsize=(12, 4.6))
    ben = BASE + "c ben S; git -C ben push -q; "
    steps = [
        ("Ben has pushed S", ""),
        ("git fetch: the note moves", "git -C ada fetch -q; "),
        ("git merge: the branch moves", "git -C ada pull -q; "),
    ]
    for column, (title, step) in enumerate(steps):
        server = build(ben + step + "cd server.git")
        clone = build(ben + step + "cd ada")
        draw(axes[0, column], server, LANES, refs=["main"], title=title)
        draw(axes[1, column], clone, {k: 0 for k in clone["commits"]}, refs=["main", "origin/main"], below=["origin/main"])  # fmt: skip
    for ax in axes.flat:
        ax.set(xlim=(-0.6, 2.6), ylim=(-0.95, 0.95))
    side(axes[0, 0], "server")
    side(axes[1, 0], "Ada's\nclone")
    save(fig, __file__, "sync_fetch_then_merge.svg")


def merge_or_rebase():
    fig, axes = plt.subplots(1, 3, figsize=(12, 2.9))
    start = BASE + "c ben S; git -C ben push -q; c ada T; git -C ada fetch -q; cd ada; "
    lanes = {"A": 0, "B": 0, "S": 1, "T": 0, "M": 0}
    diverged = build(start)
    merged = build(start + "git merge -q -m M origin/main")
    rebased = build(start + "git rebase -q origin/main; git commit -q --amend --allow-empty -m \"T'\"")  # fmt: skip
    colours = {"S": C.orange, "T'": C.blue}
    common = {"refs": ["main", "origin/main"], "colours": colours}
    x = {"A": 0, "B": 1, "S": 2, "T": 2, "M": 3, "T'": 3}
    draw(axes[0], diverged, {k: lanes[k] for k in diverged["commits"]}, x={k: x[k] for k in diverged["commits"]}, title="Diverged", below=["main"], **common)  # fmt: skip
    draw(axes[1], merged, {k: lanes[k] for k in merged["commits"]}, x={k: x[k] for k in merged["commits"]}, title="pull --no-rebase: merged", below=["main"], **common)  # fmt: skip
    draw(axes[2], rebased, {k: 0 for k in rebased["commits"]}, x={k: x[k] for k in rebased["commits"]}, title="pull --rebase: T is copied", below=["main"], **common)  # fmt: skip
    for ax in axes:
        ax.set(xlim=(-0.6, 3.6), ylim=(-0.9, 1.8))
    save(fig, __file__, "sync_merge_or_rebase.svg")


def force_with_lease():
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.1))
    start = (
        BASE + "c ben K; git -C ben push -q; git -C ada pull -q; "
        'c ben R; git -C ben push -q; git -C ada commit -q --amend --allow-empty -m "K\'"; '
    )
    lanes = {"A": 0, "B": 0, "K": 0, "R": 0, "K'": 1}
    x = {"A": 0, "B": 1, "K": 2, "R": 3, "K'": 2}
    after = {
        "The server before Ada's push": "",
        "--force: R is lost": "git -C ada push -q --force; ",
        "--force-with-lease: rejected": "git -C ada push -q --force-with-lease; ",
    }
    for ax, (title, push) in zip(axes, after.items()):
        lost = ["$(git -C ../ben rev-parse main)"] if push.endswith("--force; ") else []
        graph = build(start + push + "cd server.git", keep=lost)
        known = graph["commits"]
        draw(ax, graph, {k: lanes[k] for k in known}, x={k: x[k] for k in known}, refs=["main"], colours={"R": C.red if lost else C.aqua, "K'": C.orange}, title=title)  # fmt: skip
        ax.set(xlim=(-0.6, 3.6), ylim=(-0.6, 1.8))
        if lost:
            for name in ("K", "R"):
                ax.scatter(x[name], 0, s=620, facecolor="white", edgecolor=C.red if name == "R" else GREY, linestyle="--", linewidth=1.8, zorder=2.5)  # fmt: skip
    save(fig, __file__, "sync_force_with_lease.svg")


if __name__ == "__main__":
    use_style()
    fetch_then_merge()
    merge_or_rebase()
    force_with_lease()
