"""Figures for notes/02: python notes/resources/02_create_repository.py"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from gitviz import C, build, draw, save, use_style
from run_examples import run

SERVER = """
c() { git commit -q --allow-empty -m "$1"; }
git init -q work; cd work
for n in A B C D; do c $n; done
git switch -qc dev; c E; git switch -q main
cd ..; git clone -q --bare work server.git; rm -rf work; cd server.git
"""
KEYS = ["user.name", "user.email", "core.editor", "color.ui"]
SCOPES = {
    "system": {"core.editor": "vi", "color.ui": "auto"},
    "global": {"user.name": "Ada", "user.email": "ada@example.com", "core.editor": "nano"},
    "local": {"user.email": "ada@cookbook.example"},
}  # fmt: skip


def config_scopes():
    """Which value wins is asked from Git, with three real files."""
    lines = ["cd ~; git init -q r; cd r", "export GIT_CONFIG_SYSTEM=$HOME/system", "unset GIT_CONFIG_NOSYSTEM"]  # fmt: skip
    for scope, values in SCOPES.items():
        lines += [f"command git config --{scope} {k} {v}" for k, v in values.items()]
    result = run([f"git config --show-scope {k}" for k in KEYS], "\n".join(lines))
    winner = dict(zip(KEYS, (line.split("\t") for line in result)))
    fig, ax = plt.subplots(figsize=(9.5, 3))
    rows = [("--system", "system"), ("--global", "global"), ("--local", "local")]
    for col, key in enumerate(KEYS):
        ax.text(col, 0.75, key, ha="center", family="monospace", fontweight="bold")
        for row, (_, scope) in enumerate(rows):
            value = SCOPES[scope].get(key)
            wins = winner[key][0] == scope
            if value:
                box = {"boxstyle": "round,pad=0.4", "fc": C.blue if wins else "white", "ec": C.blue if wins else "#9a9a9a", "ls": "-" if wins else "--"}  # fmt: skip
                ax.text(col, -row, value, ha="center", va="center", fontsize=9.5, color="white" if wins else C.gray, bbox=box)  # fmt: skip
    for row, (name, _) in enumerate(rows):
        ax.axhspan(-row - 0.42, -row + 0.42, color="#f3f5f8", zorder=0)
        ax.text(-0.62, -row, name, ha="right", va="center", family="monospace")
    ax.set(xlim=(-1.25, 3.6), ylim=(-2.5, 1))
    ax.axis("off")
    ax.set_title("Git reads from top to bottom. Blue: the value it uses")
    save(fig, __file__, "create_config_scopes.svg")


def clone():
    lanes = {"A": 0, "B": 0, "C": 0, "D": 0, "E": 1}
    fig, axes = plt.subplots(1, 2, figsize=(11, 2.9))
    server = build(SERVER)
    copy = build(SERVER + "cd ..; git clone -q server.git r; cd r")
    draw(axes[0], server, lanes, x={"E": 4.9}, title="On the server", below=["main"])
    names = ["main", "origin/main", "origin/dev"]
    draw(
        axes[1],
        copy,
        lanes,
        x={"E": 4.9},
        title="In your clone",
        refs=names,
        below=["main"],
    )
    for ax in axes:
        ax.set(xlim=(-0.6, 5.6), ylim=(-0.8, 1.7))
    save(fig, __file__, "create_clone.svg")


if __name__ == "__main__":
    use_style()
    config_scopes()
    clone()
