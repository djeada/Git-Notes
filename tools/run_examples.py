#!/usr/bin/env python3
"""Run the commands shown in the notes and compare their output with the text.

    python tools/run_examples.py             # check every note
    python tools/run_examples.py 05 stash    # only notes whose name contains these
    python tools/run_examples.py --write 05  # fill in the real output

A ```console block holds commands after "$ " (continued lines after "> ") and the
output below them. All blocks of a note run in order, in one shell, in an empty home
directory. examples/<note name>.sh, if it exists, runs first and is not shown.
Dates and names are fixed, so commit hashes are the same on every machine. A line
"..." in the output stands for any number of lines. ```bash blocks are not run.
"""

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLOCK = re.compile(r"^```console\n(.*?)^```$", re.DOTALL | re.MULTILINE)
HOME = "/home/ada"
PRELUDE = r"""
export LC_ALL=C TZ=UTC GIT_CONFIG_NOSYSTEM=1 GIT_PAGER=cat PAGER=cat GIT_TERMINAL_PROMPT=0
export GIT_EDITOR=true
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE XDG_CONFIG_HOME
CLOCK=$(date -d '2026-03-02 09:00' +%s)
git() {  # every command happens ten minutes after the last one
    CLOCK=$((CLOCK + 600))
    GIT_AUTHOR_DATE="@$CLOCK +0000" GIT_COMMITTER_DATE="@$CLOCK +0000" command git "$@"
}
command git config --global user.name "Ada"
command git config --global user.email "ada@example.com"
command git config --global init.defaultBranch main
command git config --global protocol.file.allow always
"""


def run(commands, setup="", home=None):
    """Return the output of each command, all run in one bash session."""
    with tempfile.TemporaryDirectory() as folder:
        home = Path(home or folder).resolve()
        mark = "@@output-ends-here@@"
        script = [PRELUDE, "{\n" + setup + "\n:\n} >/dev/null 2>&1", f"echo '{mark}'"]
        for command in commands:
            script += [command, f"printf '%s\\n' '{mark}'"]
        env = {"HOME": str(home), "PATH": os.environ["PATH"]}
        result = subprocess.run(
            ["bash", "--norc"],
            check=False,
            input="\n".join(script),
            cwd=home,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
            timeout=120,
        )
        parts = result.stdout.replace(str(home), HOME).split(mark + "\n")
        if len(parts) != len(commands) + 2:
            raise RuntimeError(f"the shell stopped early:\n{result.stdout[-2000:]}")
        return [clean(part) for part in parts[1:-1]]


def clean(text):
    """Drop trailing spaces and what a progress display overwrites."""
    lines = [line.split("\r")[-1].rstrip() for line in text.split("\n")]
    return "\n".join(lines).strip("\n")


def parse(block):
    """Split a console block into [command, expected output] pairs."""
    steps = []
    for line in block.rstrip("\n").split("\n"):
        if line.startswith("$ "):
            steps.append([line[2:], []])
        elif line.startswith("> ") and steps and not steps[-1][1]:
            steps[-1][0] += "\n" + line[2:]
        elif steps:
            steps[-1][1].append(line)
        else:
            raise ValueError(f"console block must start with '$ ': {line!r}")
    return [(command, clean("\n".join(output))) for command, output in steps]


def matches(expected, actual):
    pattern = (
        "\n".join(
            r"(?:.*(?:\n|\Z))*?" if line == "..." else re.escape(line) + r"(?:\n|\Z)"
            for line in expected.split("\n")
        )
        .replace("(?:\\n|\\Z)\n", "(?:\\n|\\Z)")
        .replace("*?\n", "*?")
    )
    return expected == actual or re.fullmatch(pattern, actual) is not None


def check(note, write=False):
    text = note.read_text(encoding="utf-8")
    blocks = [parse(b) for b in BLOCK.findall(text)]
    if not blocks:
        return 0, []
    setup = ROOT / "examples" / f"{note.stem}.sh"
    commands = [command for block in blocks for command, _ in block]
    outputs = iter(run(commands, setup.read_text() if setup.exists() else ""))
    problems, rendered = [], []
    for block in blocks:
        lines = []
        for command, expected in block:
            actual = next(outputs)
            good = matches(expected, actual)
            if not good:
                problems.append((command, expected, actual))
            lines.append("$ " + command.replace("\n", "\n> "))
            shown = expected if good else actual
            lines += [shown] if shown else []
        rendered.append("```console\n" + "\n".join(lines) + "\n```")
    if write:
        fresh = iter(rendered)
        note.write_text(BLOCK.sub(lambda _: next(fresh), text), encoding="utf-8")
    return len(commands), problems


def main(argv):
    write = "--write" in argv
    names = [a for a in argv if a != "--write"]
    total = failed = 0
    for note in sorted((ROOT / "notes").glob("*.md")):
        if names and not any(name in note.stem for name in names):
            continue
        count, problems = check(note, write)
        total += count
        failed += len(problems)
        for command, expected, actual in problems:
            print(f"--- {note.name}: $ {command}")
            print(f"in the note:\n{expected}\nreal output:\n{actual}\n")
    verb = "rewritten" if write else "different"
    print(f"{total} commands run, {failed} {verb}")
    return bool(failed) and not write


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
