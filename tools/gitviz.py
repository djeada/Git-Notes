"""Draw commit graphs, read from real repositories, in one style.

    from gitviz import build, draw, save, use_style
    use_style()
    repo = build('git init -q demo; cd demo; git commit -q --allow-empty -m A')
    fig, ax = plt.subplots(figsize=(7, 2))
    draw(ax, repo, lanes={"A": 0})
    save(fig, __file__, "head_first_commit.svg")   # -> <script dir>/plots/

Commits are named by their subject line, so give each a short unique one ("A", "B", "F1").
Colours mean the same everywhere: blue = commits of the main line, orange = the branch
being discussed, aqua = a second branch, violet = HEAD, red = lost or dangerous,
gray = commits that no name reaches any more. Arrows point from a commit to its parent.
"""

import sys
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_examples import run


class C:
    blue = "#257de0"
    orange = "#f47230"
    aqua = "#00b894"
    violet = "#6a4ce2"
    red = "#ec4647"
    ink = "#191919"
    gray = "#666666"
    light = "#d9d9d9"


LANE_COLOURS = {0: C.blue, 1: C.orange, 2: C.aqua, -1: C.aqua, -2: C.orange}


def use_style():
    mpl.rcParams.update(
        {
            "figure.facecolor": "white",
            "savefig.facecolor": "white",
            "font.size": 11,
            "axes.titlesize": 12.5,
            "axes.titleweight": "bold",
            "axes.titlelocation": "left",
            "axes.titlepad": 10,
            "axes.labelcolor": C.gray,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "svg.fonttype": "path",
            "svg.hashsalt": "git-notes",
        }
    )


def build(script, keep=()):
    """Run a shell script in a fresh home and read the graph of the last directory.

    Returns {"commits": {subject: [parent subjects]}, "refs": {name: subject},
    "head": branch name or None when detached, "at": subject HEAD resolves to}.
    ``keep`` lists revisions (reflog entries, hashes) that no ref reaches any more.
    """
    lines = [
        script + "\n:",
        f"git log --reverse --topo-order --format='%H%x09%P%x09%s' --all HEAD {' '.join(keep)}",
        "git for-each-ref --format='%(refname:short)%09%(objectname)%09%(*objectname)'",
        "git symbolic-ref -q --short HEAD",
        "git rev-parse HEAD",
    ]
    _, log, refs, head, at = run(lines)
    rows = [line.split("\t") for line in log.split("\n")]
    subject = {row[0]: row[2] for row in rows}
    if len(set(subject.values())) != len(subject):
        raise ValueError("commit subjects must be unique")
    named = {}
    for line in filter(None, refs.split("\n")):
        name, target, peeled = (line.split("\t") + [""])[:3]
        if (peeled or target) in subject:
            named[name] = subject[peeled or target]
    return {
        "commits": {row[2]: [subject[p] for p in row[1].split()] for row in rows},
        "refs": named,
        "head": head or None,
        "at": subject[at],
    }


def reachable(graph):
    """Subjects that a branch, a tag or HEAD leads to."""
    seen, todo = set(), [*graph["refs"].values(), graph["at"]]
    while todo:
        name = todo.pop()
        if name not in seen:
            seen.add(name)
            todo += graph["commits"].get(name, [])
    return seen


def draw(ax, graph, lanes, x=None, refs=None, colours=None, title=None, below=()):
    """Draw the graph. ``lanes`` gives each commit's row (0 = main line, 1 above it).

    ``x`` overrides columns, ``refs`` limits the labels, ``colours`` maps subjects to
    colours, and labels of the names in ``below`` hang under their commit.
    """
    order = {name: i for i, name in enumerate(graph["commits"])}
    order.update(x or {})
    alive = reachable(graph)
    colours = colours or {}
    for name, parents in graph["commits"].items():
        for parent in parents:
            ax.annotate(
                "",
                (order[parent], lanes[parent]),
                (order[name], lanes[name]),
                arrowprops={
                    "arrowstyle": "-|>",
                    "color": "#9a9a9a" if name in alive else C.light,
                    "lw": 1.6,
                    "ls": "-" if name in alive else "--",
                    "shrinkA": 14,
                    "shrinkB": 14,
                },
                zorder=1,
            )
    for name in graph["commits"]:
        live = name in alive
        colour = colours.get(name, LANE_COLOURS.get(lanes[name], C.blue))
        ax.scatter(
            order[name],
            lanes[name],
            s=620,
            facecolor=colour if live else "white",
            edgecolor=colour if live else C.gray,
            linestyle="-" if live else "--",
            linewidth=1.6,
            zorder=2,
        )
        ax.text(
            order[name],
            lanes[name],
            name,
            ha="center",
            va="center",
            color="white" if live else C.gray,
            fontsize=10,
            fontweight="bold",
            zorder=3,
        )
    stacks = {}
    labels = [
        (("HEAD → " if name == graph["head"] else "") + name, at, name)
        for name, at in graph["refs"].items()
        if refs is None or name in refs
    ]
    if graph["head"] is None:
        labels.append(("HEAD", graph["at"], "HEAD"))
    labels.sort(key=lambda label: label[0].startswith("HEAD"))
    for text, at, name in labels:
        side = -1 if name in below else 1
        level = stacks.get((at, side), 0)
        stacks[at, side] = level + 1
        ax.annotate(
            text,
            (order[at], lanes[at]),
            (0, side * (22 + 19 * level)),
            textcoords="offset points",
            ha="center",
            va="bottom" if side > 0 else "top",
            fontsize=9.5,
            color="white" if text.startswith("HEAD") else C.ink,
            bbox={
                "boxstyle": "round,pad=0.25",
                "fc": C.violet if text.startswith("HEAD") else "#eef1f5",
                "ec": "none",
            },
            zorder=4,
        )
    columns, rows = list(order.values()), list(lanes.values())
    top = max((n for (_, side), n in stacks.items() if side > 0), default=0)
    bottom = max((n for (_, side), n in stacks.items() if side < 0), default=0)
    ax.set_xlim(min(columns) - 0.7, max(columns) + 0.7)
    ax.set_ylim(min(rows) - 0.45 - 0.3 * bottom, max(rows) + 0.45 + 0.3 * top)
    ax.axis("off")
    if title:
        ax.set_title(title)


def save(fig, script, name):
    """Save ``fig`` into the ``plots`` folder beside ``script`` and close it."""
    out = Path(script).resolve().parent / "plots" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, bbox_inches="tight", metadata={"Date": None})
    plt.close(fig)
    return out
