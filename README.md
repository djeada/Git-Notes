# Git Notes

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Seventeen notes that explain what Git does, and not only which command to type. Each starts from a situation you know, tries the commands out in a small repository and looks at what changed. The output you see is real: a script runs more than 900 commands from the notes and compares every line.

![For six commands: which of committed, staged, edited and new content stays, can be found again, or is gone](notes/resources/plots/danger_what_survives.svg)

*What do the feared commands really destroy? Each was run in a new repository, and the content was searched for afterwards. From [Dangerous Commands](notes/16_dangerous_commands.md).*

## I Need Help Now

| What happened | Where to look |
| --- | --- |
| I committed the wrong thing | [Making Changes](notes/03_making_changes.md) |
| My commits have disappeared | [Dangerous Commands](notes/16_dangerous_commands.md) |
| Git says "detached HEAD" | [Understanding HEAD](notes/05_head.md) |
| I have a merge conflict | [Working with Branches](notes/04_working_with_branches.md) |
| My push was rejected | [Synchronization](notes/09_synchronization.md) |
| I must switch branches, but I am not finished | [Stashing Files](notes/07_stashing_files.md) |
| There is a password in the history | [Dangerous Commands](notes/16_dangerous_commands.md) |
| Something broke, and I do not know when | [Observing a Repository](notes/08_observing_repository.md) |

## The Notes

They can be read in order, like a course. Notes 1 to 5 are the foundation. After them you can pick what you need.

**Foundations**

1. [Introduction to Version Control](notes/01_introduction_to_version_control.md): why a folder is not enough, and what a commit is
2. [Creating a Repository](notes/02_create_repository.md): init, clone, settings and ignored files
3. [Making Changes](notes/03_making_changes.md): the three versions of every file, and how to take things back
4. [Working with Branches](notes/04_working_with_branches.md): merging, conflicts and rebasing
5. [Understanding HEAD](notes/05_head.md): how Git knows where you are

**Everyday work**

6. [Tags](notes/06_tags.md): names for versions
7. [Stashing Files](notes/07_stashing_files.md): putting unfinished work aside
8. [Observing a Repository](notes/08_observing_repository.md): log, diff, blame, and finding a bug by bisection
9. [Synchronization](notes/09_synchronization.md): fetch, pull and push, and what your clone knows about the server
10. [Squashing Commits](notes/10_squashing_commits.md): tidying a branch before others read it

**Teams and servers**

11. [Archiving a Repository](notes/11_archive.md): one version, or everything, in one file
12. [Hosting a Git Server](notes/12_git_server.md): a folder, SSH and a few hooks
14. [Branching Strategies](notes/14_branching_strategies.md): GitHub flow, trunk-based development, release branches and Git flow
15. [Monorepo or Many Repositories](notes/15_mono_and_multi_repo.md): what has to change together, and who may see it

**Looking deeper**

13. [Points of Confusion](notes/13_points_of_confusion.md): seven common beliefs, each tested by a small experiment
16. [Dangerous Commands](notes/16_dangerous_commands.md): what can be recovered, and for how long
17. [Git Internals](notes/17_git_internals.md): making a commit by hand, without `git commit`

## Quizzes

Every note ends with a few questions. There are also four longer multiple-choice quizzes with explanations. You can take them [on the website](https://adamdjellouli.com/tools/quiz_app/?category=git) or read them here.

| Quiz | Notes |
| --- | --- |
| [Git Basics](quizzes/git_basics.md) | 1, 2, 3, 8, 13 |
| [Branches, HEAD, Tags and Stash](quizzes/git_branches_head_tags_and_stash.md) | 4 to 7 |
| [History, Remotes and Recovery](quizzes/git_history_remotes_and_recovery.md) | 8 to 11, 16 |
| [Workflows, Servers and Internals](quizzes/git_workflows_and_internals.md) | 12, 14, 15, 17 |

## Running the Examples

```bash
python tools/run_examples.py          # run every command in the notes, about ten seconds
python tools/run_examples.py 05       # only note 5
python tools/check_notes.py           # follow the links between the notes
```

You need Git, Bash and Python 3, and nothing else. The commands run in a temporary folder and do not touch your repositories or settings. Names and dates are fixed, so you get the same commit hashes as in the notes. They were written with Git 2.43; other versions word some messages differently.

The figures are drawn by the scripts in [`notes/resources/`](notes/resources/), which need Matplotlib. Commands that cannot run in a test, such as those that need a server on the internet, are shown without output.

## Further Reading

- [Pro Git](https://git-scm.com/book/en/v2), the free book by Scott Chacon and Ben Straub
- [Learn Git Branching](https://learngitbranching.js.org), interactive exercises with commit graphs
- [Git for Computer Scientists](https://eagain.net/articles/git-for-computer-scientists/), the data model in a few pages
- [Git Magic](http://www-cs-students.stanford.edu/~blynn/gitmagic/ch01.html), by Ben Lynn
- [The Anatomy of a Git Commit](https://blog.thoughtram.io/git/2014/11/18/the-anatomy-of-a-git-commit.html), how a hash is computed
- [Oh Shit, Git!?!](https://ohshitgit.com/), first aid
- [Explain Git in Simple Words](https://xosh.org/explain-git-in-simple-words/)

## Contributing

Corrections are welcome, as an [issue](https://github.com/djeada/Git-Notes/issues) or a pull request. If you change a command in a note, `python tools/run_examples.py --write <note>` fills in its new output.

## License

[MIT](LICENSE)
