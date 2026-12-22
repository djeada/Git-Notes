"""Figures for notes/12_git_server.md: python notes/resources/12_git_server.py"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from gitviz import C, save, use_style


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
        )
    )
    style = {"fontsize": 10.5, "color": "white" if filled else C.ink, **style}
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", **style)


def arrow(ax, start, end, colour="#8a8a8a", style="-|>"):
    ax.annotate("", end, start, arrowprops={"arrowstyle": style, "color": colour, "lw": 1.7, "shrinkA": 2, "shrinkB": 2})  # fmt: skip


def layout():
    fig, ax = plt.subplots(figsize=(12, 3.9))
    ax.add_patch(FancyBboxPatch((3.55, 0), 8.35, 3.5, boxstyle="round,pad=0,rounding_size=0.12", fc="#f5f6f8", ec=C.light, lw=1.2))  # fmt: skip
    ax.text(3.75, 3.2, "server", fontsize=11, fontweight="bold", color=C.gray, va="center")  # fmt: skip
    for y, name in ((2.05, "Ada"), (0.55, "Ben")):
        box(ax, 0, y, 1.9, 0.9, f"{name}'s laptop\ngit push", C.blue)
    box(ax, 3.9, 1.2, 1.75, 1.1, "sshd\nchecks the key", C.violet)
    box(ax, 6.05, 1.2, 1.75, 1.1, "git-shell\nas user git", C.violet)
    box(ax, 8.2, 1.2, 1.25, 1.1, "git-\nreceive-\npack", C.orange)
    box(ax, 9.9, 0.45, 1.75, 2.6, "", C.gray, filled=False)
    ax.text(10.77, 2.75, "site.git", ha="center", va="center", fontsize=10.5, fontweight="bold")  # fmt: skip
    for y, text in ((1.95, "hooks"), (1.3, "refs"), (0.65, "objects")):
        box(ax, 10.1, y, 1.35, 0.5, text, C.aqua)
    arrow(ax, (1.9, 2.5), (3.9, 1.95))
    arrow(ax, (1.9, 1.0), (3.9, 1.55))
    ax.text(2.75, 2.6, "SSH", ha="center", color=C.gray)
    arrow(ax, (5.65, 1.75), (6.05, 1.75))
    arrow(ax, (7.8, 1.75), (8.2, 1.75))
    arrow(ax, (9.45, 1.75), (9.9, 1.75))
    ax.text(4.77, 0.85, "authorized_keys", ha="center", va="center", family="monospace", fontsize=9, color=C.gray)  # fmt: skip
    ax.text(6.92, 0.85, "only Git commands", ha="center", va="center", fontsize=9.5, color=C.gray)  # fmt: skip
    ax.set(xlim=(-0.1, 12), ylim=(-0.1, 3.6))
    ax.axis("off")
    save(fig, __file__, "server_layout.svg")


def hooks():
    fig, ax = plt.subplots(figsize=(12, 3.3))
    steps = [
        ("objects\narrive", C.gray, "kept aside\nfor now"),
        ("pre-receive\nonce", C.orange, "can refuse\nthe whole push"),
        ("update\nonce per ref", C.orange, "can refuse\nthis one ref"),
        ("refs move", C.blue, "the push\nis done"),
        ("post-receive\nonce", C.aqua, "too late to refuse:\ndeploy, notify"),
    ]
    for i, (text, colour, below) in enumerate(steps):
        x = 2.4 * i
        box(ax, x, 1.2, 1.9, 1.0, text, colour)
        ax.text(x + 0.95, 0.65, below, ha="center", va="center", fontsize=10.5, color=C.red if "can refuse" in below else C.gray)  # fmt: skip
        if i:
            arrow(ax, (x - 0.5, 1.7), (x, 1.7))
    ax.plot([6.95, 6.95], [0.3, 2.75], color=C.red, ls="--", lw=1.5)
    ax.text(
        6.8, 2.55, "the ref has not changed yet", ha="right", va="center", color=C.gray
    )
    ax.text(7.1, 2.55, "visible to everybody", ha="left", va="center", color=C.gray)
    ax.set(xlim=(-0.1, 11.7), ylim=(0.2, 2.9))
    ax.axis("off")
    save(fig, __file__, "server_hooks.svg")


if __name__ == "__main__":
    use_style()
    layout()
    hooks()
