## Making Changes

You correct the salt in a recipe, and while you are there you also reword the last line. Two changes, one file, and they have nothing to do with each other. Can they become two commits? And if you commit the wrong thing, how do you take it back?

Both questions have the same key. Git compares three versions of every file: the one in your working directory, the one in the staging area (or *index*), and the one in the last commit. `git add` copies from the first to the second, and `git commit` makes a snapshot of the second. Nearly every command in this note copies one of these versions over another. Once you know which, you know what the command does.

### A commit takes the staged version

Here is an experiment that shows it. We edit a file, stage it, and edit it again before we commit:

```console
$ cat bread.txt
flour, water, salt
$ echo "flour, water, salt, yeast" > bread.txt
$ git add bread.txt
$ echo "flour, water, salt, yeast, seeds" > bread.txt
$ git status --short
MM bread.txt
```

`MM` is not a typing error. The first column compares the staging area with the last commit, the second compares the working directory with the staging area. The file was changed twice, and both comparisons find a difference. What will be committed?

```console
$ git commit -qm "Add yeast to bread"
$ git show HEAD:bread.txt
flour, water, salt, yeast
$ git status --short
 M bread.txt
```

The version without seeds. `git commit` did not look at the file on the disk at all. The seeds are still there as a change that is not staged, ` M`.

![The three versions of bread.txt after each step: edit, git add, edit again, git commit](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/making_three_versions.svg)

So `git add` does not mean "track this file from now on". It means "take the content as it is at this moment". After every further edit you have to add again.

The letters you will meet in `git status --short`:

| Code | Meaning |
| --- | --- |
| `M ` | changed, and staged |
| ` M` | changed, not staged |
| `A ` | new file, staged |
| `D ` / ` D` | deleted, staged / not staged |
| `R ` | renamed, staged |
| `??` | not tracked |
| `UU` | conflict, both sides changed it |

### Choosing what to stage

`git add bread.txt` stages one file. With a directory, everything below it is staged, and `.` is the directory you are in. That is the point to watch: `git add .` inside `src/` leaves changes in `docs/` out. Two options work on the whole repository, wherever you are. `git add -A` takes everything, and `git add -u` only what Git already tracks, so changes and deletions but no new files.

Often you want less than a file. Back to the soup, with its two unrelated edits:

```console
$ git commit -qam "Add seeds to bread"
$ sed -i 's/5 g salt/8 g salt/; s/Serve with bread/Serve hot, with bread/' soup.txt
$ git diff
diff --git a/soup.txt b/soup.txt
index b656b36..bc476e5 100644
--- a/soup.txt
+++ b/soup.txt
@@ -2,7 +2,7 @@ Leek soup

 3 leeks
 4 potatoes
-5 g salt
+8 g salt

 Cut the leeks.
 Peel the potatoes.
@@ -10,4 +10,4 @@ Cover with water.
 Boil for 20 min.
 Blend it.

-Serve with bread.
+Serve hot, with bread.
```

(`-a` in the first line stages all changes to tracked files before the commit. It is convenient when the changes belong together. New files are not included.)

Git sees two separate places, called *hunks*, each beginning with `@@`. `git add -p` shows them one by one and asks. `y` stages a hunk, `n` leaves it, `s` tries to split it, `e` lets you edit it, `q` stops. Normally you type the answers. Here `printf` types them, yes to the first and no to the second:

```console
$ printf 'y\nn\n' | git add -p soup.txt > /dev/null
$ git status --short
MM soup.txt
$ git commit -m "Use more salt in soup"
[main fcaeac3] Use more salt in soup
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git commit -am "Say that soup is served hot"
[main 81eaacd] Say that soup is served hot
 1 file changed, 1 insertion(+), 1 deletion(-)
```

Two commits from one file. It has a side effect that many people value more: with `-p` you read every change once more before it is recorded, and forgotten test lines do not get through. One caution is due. The first of these commits is a state that never existed on your disk, so you have not tested it. With code, `git stash --keep-index` puts the rest aside for a moment ([Stashing Files](https://github.com/djeada/Git-Notes/blob/main/notes/07_stashing_files.md)).

Deleting and renaming are changes too. `git rm old.txt` deletes the file and stages the deletion. If the file has changes that are not committed, it refuses. `git mv` does the same for a rename. If you rename with the shell, Git first sees a missing file and a new one, and recognizes the rename when both are staged:

```console
$ mv bread.txt loaf.txt
$ git status --short
 D bread.txt
?? loaf.txt
$ git add -A
$ git status --short
R  bread.txt -> loaf.txt
$ git commit -qm "Rename bread to loaf"
```

### A message for the reader

The diff shows what changed. It cannot show why. So a good message gives the reason to somebody who does not know it, and very often that is you in a year.

```console
$ echo "Rest for 12 h in the fridge." >> loaf.txt
$ git commit -qa -m "Rest the dough overnight" -m "With 2 h at room temperature the loaf stayed flat.
> The cold rest makes the timing less critical."
$ git log -1
commit 365698d5b54a8aeaf8eee1378f8ead8b6ca83d6d
Author: Ada <ada@example.com>
Date:   Mon Mar 2 12:20:00 2026 +0000

    Rest the dough overnight

    With 2 h at room temperature the loaf stayed flat.
    The cold rest makes the timing less critical.
```

The first line is a title. `git log --oneline` shows only this line, and long ones get cut off in many tools, so a common rule is to stay near 50 characters. Then comes an empty line, then the explanation. Without `-m`, Git opens your editor, which is the better way for anything longer than a title.

The usual form is a command: "Add yeast", not "Added yeast". Git writes its own messages like this ("Merge branch ...", "Revert ..."). It is a convention, nothing more, but a history in one style reads easily. Some projects also want a fixed prefix, as in `feat(auth): add login with GitHub` or `fix: ...`. The best known of these is [Conventional Commits](https://www.conventionalcommits.org/). It pays off when a program builds the release notes from the titles, and otherwise adds little.

How large should a commit be? Large enough to be complete, small enough that its title needs no "and".

### Undoing: first ask how far it went

The way back depends on how far the mistake has travelled.

| The mistake is | Way back | Is anything lost? |
| --- | --- | --- |
| only in the working directory | `git restore <file>` | yes, the edits |
| staged | `git restore --staged <file>` | no |
| in the last commit, not pushed | `git commit --amend` or `git reset` | only with `--hard` |
| in an older commit, not pushed | `git rebase -i` | no, old commits stay in the reflog |
| in a commit that others have | `git revert <commit>` | no |

The rest of this note goes through the table from top to bottom.

### Changes that are not committed

```console
$ echo "add nuts?" >> loaf.txt
$ git add loaf.txt
$ echo "add raisins?" >> loaf.txt
$ git status --short
MM loaf.txt
```

We have nuts staged and raisins not. `git restore` copies the staged version over the file:

```console
$ git restore loaf.txt
$ tail -n 2 loaf.txt
Rest for 12 h in the fridge.
add nuts?
```

The raisins are gone, the nuts are still there. Many expect the last commit back, but `git restore` takes the *staged* version unless you name another source. And gone means gone. The raisins were never staged, so Git never had them and cannot bring them back. `git restore` does not ask first, so look at `git diff` before you use it.

With `--staged` the last commit is copied over the staged version. The file on the disk stays as it is:

```console
$ git restore --staged loaf.txt
$ git status --short
 M loaf.txt
$ git restore loaf.txt
$ git status --short
```

With `--source` you can take a file from any commit, for example the soup before we changed the salt. Only the working directory changes, so you can look at the result before you stage it.

```console
$ git restore --source=HEAD~4 soup.txt
$ git diff
diff --git a/soup.txt b/soup.txt
index bc476e5..b656b36 100644
--- a/soup.txt
+++ b/soup.txt
@@ -2,7 +2,7 @@ Leek soup

 3 leeks
 4 potatoes
-8 g salt
+5 g salt

 Cut the leeks.
 Peel the potatoes.
@@ -10,4 +10,4 @@ Cover with water.
 Boil for 20 min.
 Blend it.

-Serve hot, with bread.
+Serve with bread.
$ git restore soup.txt
```

New files that were never added are not touched by any of this. `git clean -n` lists what `git clean -f` would delete.

`git restore` exists since Git 2.23. Older texts, and many people's fingers, use `git checkout -- <file>` for the working directory and `git reset <file>` for the staging area. They do the same as `git restore <file>` and `git restore --staged <file>`.

### Repairing the last commit

A file was forgotten, or the message has an error:

```console
$ echo "4 apples, 200 g flour" > cake.txt
$ echo "loaf, soup, cake" > index.txt
$ git add cake.txt
$ git commit -m "Add caek"
[main f7d0cd7] Add caek
 1 file changed, 1 insertion(+)
 create mode 100644 cake.txt
$ git add index.txt
$ git commit --amend -m "Add cake"
[main d49bd50] Add cake
 Date: Mon Mar 2 14:30:00 2026 +0000
 2 files changed, 2 insertions(+)
 create mode 100644 cake.txt
 create mode 100644 index.txt
$ git log --oneline -2
d49bd50 Add cake
365698d Rest the dough overnight
```

There is one commit with both files. The hash is a different one, because Git cannot change a commit. It made a new one with the same parent and moved the branch to it. The old one still exists, without a name. As long as nobody else has it, that makes no difference. `--amend --no-edit` keeps the message.

### Taking commits back with reset

Sometimes the commit as a whole was too early. `git reset` moves the branch to another commit. The three modes differ in how many of the other two places follow it. We take back the cake with each of them, and return after each experiment. (`ORIG_HEAD` is where the branch was before the last reset.)

```console
$ git reset --soft HEAD~1
$ git status --short
A  cake.txt
A  index.txt
$ git reset -q --hard ORIG_HEAD
$ git reset HEAD~1
$ git status --short
?? cake.txt
?? index.txt
$ git reset -q --hard ORIG_HEAD
$ git reset --hard HEAD~1
HEAD is now at 365698d Rest the dough overnight
$ git status --short
$ ls
loaf.txt
soup.txt
$ git reset -q --hard ORIG_HEAD
```

With `--soft` only the branch moves, and the content of the commit is staged, ready for a better commit. Without an option, which is `--mixed`, the staging area follows too. The new files are untracked again, as before you added them. With `--hard` the files follow as well, and the cake has disappeared from the disk.

![Which of branch, staging area and working directory go back to the parent commit with --soft, --mixed and --hard](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/making_reset_modes.svg)

`HEAD~3` instead of `HEAD~1` takes back three commits at once. This is a handy way to combine them: `git reset --soft HEAD~3`, then one `git commit`. [Squashing Commits](https://github.com/djeada/Git-Notes/blob/main/notes/10_squashing_commits.md) has more on it.

`--hard` is less terrible than it is said to be, but in one respect it is worse. The *commits* you leave behind can be found in the [reflog](https://github.com/djeada/Git-Notes/blob/main/notes/05_head.md#getting-the-commit-back), as we just did with `ORIG_HEAD`. Edits that were not committed are deleted without a question, in all tracked files at once. Untracked files stay, unless the target commit has a file of the same name. Run `git status` first, and if you are unsure, commit or stash.

### An older commit

To change a commit further back, all commits after it have to be made anew. `git rebase -i HEAD~3` opens a list of the last three commits, the oldest on top:

```text
pick cf232f0 Rename bread to loaf
pick 365698d Rest the dough overnight
pick d49bd50 Add cake
```

Write `reword` instead of `pick` in front of a commit, save and close, and Git asks for a new message. `edit` stops there so that you can change files, `drop` leaves the commit out. If the result is not what you wanted, `git reset --hard ORIG_HEAD` right afterwards undoes it. In the following lines `sed` and `echo` play the part of the editor:

```console
$ GIT_SEQUENCE_EDITOR="sed -i '1s/pick/reword/'" GIT_EDITOR="echo 'Rename bread.txt to loaf.txt' >" git rebase -q -i HEAD~3
[detached HEAD a3f8dd3] Rename bread.txt to loaf.txt
 Date: Mon Mar 2 12:10:00 2026 +0000
 1 file changed, 0 insertions(+), 0 deletions(-)
 rename bread.txt => loaf.txt (100%)
$ git log --oneline -4
e1bafbb Add cake
950efa3 Rest the dough overnight
a3f8dd3 Rename bread.txt to loaf.txt
81eaacd Say that soup is served hot
```

We changed one message, and three commits have new hashes. This is why the next section matters.

### When others already have the commit

Everything so far replaced commits by others. If a colleague has the old ones, your two histories contradict each other. `git push` refuses, because the server's branch is not part of yours any more. You can force it, but then your colleague has the problem.

For a shared branch there is `git revert`. It leaves the old commit in place and adds a new one that does the opposite:

```console
$ git revert --no-edit HEAD~1
[main 29748d6] Revert "Rest the dough overnight"
 Date: Mon Mar 2 17:00:00 2026 +0000
 1 file changed, 1 deletion(-)
$ cat loaf.txt
flour, water, salt, yeast, seeds
$ git log --oneline -4
29748d6 Revert "Rest the dough overnight"
e1bafbb Add cake
950efa3 Rest the dough overnight
a3f8dd3 Rename bread.txt to loaf.txt
```

The line about resting is gone, and the history says that it was there and was taken back. Note that `HEAD~1` was not the newest commit. `git revert` removes the effect of exactly one commit and keeps the cake that came after it. If later commits changed the same lines, you get a conflict to resolve.

![After git reset the branch points to an older commit and C has no name. After git revert the commit stays and a new one undoes it](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/making_reset_revert.svg)

The rule "never rewrite what was pushed" is a little too strict. On a branch that only you use, amending and rebasing after a push is normal. You then publish with `git push --force-with-lease`. It stops with `stale info` if the server's branch has moved since you last heard of it, while `--force` overwrites whatever is there. [Dangerous Commands](https://github.com/djeada/Git-Notes/blob/main/notes/16_dangerous_commands.md) explains the limits of this protection.

### A file that should never have been committed

A password was committed, and you delete the file in the next commit. Is it safe now?

```console
$ echo "password=leek" > secret.txt
$ git add secret.txt && git commit -qm "Add settings"
$ git rm -q secret.txt && git commit -qm "Remove password"
$ ls
cake.txt
index.txt
loaf.txt
soup.txt
$ git show HEAD~1:secret.txt
password=leek
```

No. Deleting a file changes the new snapshot only, and everybody with a clone can read the old one. To find out whether any commit on any branch ever had a file of this name:

```console
$ git log --all --oneline -- secret.txt
ce8d8df Remove password
a395f3e Add settings
```

If the commits were not pushed, `git reset` or `git rebase -i` is enough. If they were, first *change the password*. You do not know who has already read it, and no Git command can find out. After that, whether you still clean the history is a question of effort. It means that every commit from that point on is written again, in all branches, and that everybody has to clone anew.

The tool for it is `git filter-repo`, which is installed separately. `git filter-repo --invert-paths --path secret.txt` removes the file from all commits. The older `git filter-branch` comes with Git, but its own manual advises against it. It is slow, and it keeps the old history under `refs/original/`. So the command above still lists the commits after the "cleaning", until you delete that reference. Even then the content stays on the disk until the reflog entries have expired and `git gc` has run. [Dangerous Commands](https://github.com/djeada/Git-Notes/blob/main/notes/16_dangerous_commands.md) goes through the whole procedure.

### Questions

**1.** `soup.txt` is committed. You change it, stage it, change it again, and then run `git restore --staged soup.txt`. What does `git status --short` show, and is any text lost?

<details>
<summary>Answer</summary>

` M soup.txt`. The staged version is replaced by the committed one, and the file on the disk keeps both edits. The intermediate version, with only the first edit, no longer has a name. That matters only if your second edit removed something from the first.

</details>

**2.** After `git add .` you notice that a file of 200 MB is staged. Which command takes it out, and which similar one would you regret?

<details>
<summary>Answer</summary>

`git restore --staged big.bin` (or `git rm --cached big.bin`) if there is already a commit. The file stays on the disk. `git rm -f big.bin` would delete it, and so would `git reset --hard`, because a staged new file counts as tracked.

</details>

**3.** You run `git reset --hard HEAD~1` and see at once that you needed that commit, and also an edit that you had not committed. What can you get back?

<details>
<summary>Answer</summary>

The commit, with `git reset --hard ORIG_HEAD` or `HEAD@{1}`. The edit is lost, unless you had staged it. In that case its content is still in the object store without a name, and `git fsck --lost-found` may find it.

</details>

**4.** A commit from last week broke something. It is on `main`, and ten commits by others follow it. Why not `git reset`?

<details>
<summary>Answer</summary>

`git reset` would take the ten later commits off the branch as well, and the push would need force. `git revert <commit>` undoes only the one and is an ordinary push.

</details>
