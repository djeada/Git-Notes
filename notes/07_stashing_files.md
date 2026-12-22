## Stashing Files

You are writing the summer issue of a newsletter, and four files are in the middle of a change. Then somebody calls: the published spring issue says "Mai" instead of "May". The published text is on another branch, and Git will not let you go there.

```console
$ git status --short --ignored
 M events.txt
M  letter.txt
?? captions.txt
!! preview.html
$ git switch main
error: Your local changes to the following files would be overwritten by checkout:
	letter.txt
Please commit your changes or stash them before you switch branches.
Aborting
```

What you have is not worth a commit yet, and you do not want to lose it either. `git stash` puts it aside: it saves your changes, and brings the files back to the state of the last commit.

```console
$ git stash push -m "summer: greeting and dates"
Saved working directory and index state On summer: summer: greeting and dates
$ git status --short --ignored
?? captions.txt
!! preview.html
```

The changes to `letter.txt` and `events.txt` are out of the way. (The new file `captions.txt` is still there. We come to that.) Now the correction:

```console
$ git switch -q main
$ sed -i 's/Mai/May/' letter.txt
$ git commit -qam "Fix typo"
$ git switch -q summer
$ git stash pop
On branch summer
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   events.txt
	modified:   letter.txt

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	captions.txt

no changes added to commit (use "git add" and/or "git commit -a")
Dropped refs/stash@{0} (25399767d913f7e3498a31a1b822085ca08d7ef2)
```

`git stash pop` brought the changes back and removed the stash. Without a message, `git stash` alone does the same as `git stash push`. You will also find `git stash save "message"`, the old form, which still works but is deprecated.

### Staged and unstaged

Compare the status before and after. `letter.txt` was staged, and now it is not. By default the content comes back, but not the division between staged and unstaged. (Only files that are new to Git stay added.) If you had carefully staged one half of your work, that is annoying. `--index` restores it as well:

```console
$ git add letter.txt
$ git stash -q
$ git stash pop -q --index
$ git status --short
 M events.txt
M  letter.txt
?? captions.txt
```

### What is left behind

`git stash` takes the files that Git knows. `captions.txt` is untracked, so it stayed in the directory, and we carried it to `main` without noticing. There it could have got into the wrong commit. `-u` (`--include-untracked`) takes the untracked files too:

```console
$ git stash push -u -m "summer: all"
Saved working directory and index state On summer: summer: all
$ git status --short --ignored
!! preview.html
```

Now only the ignored `preview.html` is left, and it should be. `-a` (`--all`) would take the ignored files as well, which can mean gigabytes of build output and your local passwords file. You will rarely want it.

![Table of the options of git stash push: which of staged, unstaged, untracked and ignored files each one takes away](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/stash_what_is_taken.svg)

The table was made by running each command on these four files. The last three rows are for taking only a part. `git stash push -- events.txt` takes the named files. `--staged` (since Git 2.35) takes what is staged. `--keep-index` leaves in place what is staged, so that you can test exactly what you are about to commit. (With the first and the last of these, a copy of the staged changes goes into the stash as well, although they stay in place.) And `git stash push -p` shows you every change and asks. You answer `y` or `n`, `s` splits a change into smaller ones, and `q` ends the questions.

### A stash is a commit

Where are the changes now? In a commit, like everything else in Git. It only does not belong to any branch.

```console
$ git log --oneline --graph stash@{0}
*-.   5a61c74 On summer: summer: all
|\ \
| | * 652faef untracked files on summer: 9e1cb86 Start summer issue
| * c8dd097 index on summer: 9e1cb86 Start summer issue
|/
* 9e1cb86 Start summer issue
* fc5e367 Spring issue
```

![The stash commit W with its parents: the last commit, a commit of the index, and a commit of the untracked files](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/stash_is_a_commit.svg)

The stash is the commit at the top, and it holds your files as they were. Its first parent is the commit you were on. The second holds what was staged, which is how `--index` can restore it. With `-u` there is a third, which holds the untracked files.

This explains most of what a stash can do. You can look at it with the usual commands, for example `git show stash@{0}:events.txt` or `git diff main stash@{0}`. It does not depend on the branch where you made it. And because it remembers its first parent, Git can apply it elsewhere by a three-way merge, as described in [Working with Branches](https://github.com/djeada/Git-Notes/blob/main/notes/04_working_with_branches.md).

### Several stashes

There is one list for the whole repository, and the newest entry is always number 0.

```console
$ echo "15 August: closed" >> events.txt
$ git stash
Saved working directory and index state WIP on summer: 9e1cb86 Start summer issue
$ git stash list
stash@{0}: WIP on summer: 9e1cb86 Start summer issue
stash@{1}: On summer: summer: all
```

The first has the text we gave it. The second only says on which commit it was made, and in three weeks that will tell you nothing. So give a message. The numbers are no names either: with every new stash, the others move down by one.

`git stash show` prints what a stash changes. With `-p` it prints the full diff.

```console
$ git stash show stash@{1}
 events.txt | 1 +
 letter.txt | 2 +-
 2 files changed, 2 insertions(+), 1 deletion(-)
$ git stash show -p stash@{0}
diff --git a/events.txt b/events.txt
index 011dc6d..84707c6 100644
--- a/events.txt
+++ b/events.txt
@@ -1 +1,2 @@
 1 June: boat trip
+15 August: closed
```

The new file is missing from the first answer. `git stash show -u` includes it (since Git 2.32).

`git stash drop stash@{0}` removes one entry, and `git stash clear` all of them. `git stash apply` is like `pop`, but it keeps the entry, so you can apply the same changes in several places.

```console
$ git stash drop stash@{0}
Dropped stash@{0} (bd2511af1a878c330f840bbc14c8f7ff591f6523)
$ git stash apply
On branch summer
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   events.txt
	modified:   letter.txt

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	captions.txt

no changes added to commit (use "git add" and/or "git commit -a")
$ git stash list
stash@{0}: On summer: summer: all
```

### When it does not fit

If you have uncommitted changes in a file that the stash wants to change too, Git does not even begin. Our changes from the last step are still in the directory, so we can try:

```console
$ git stash apply
error: Your local changes to the following files would be overwritten by merge:
	events.txt
	letter.txt
Please commit your changes or stash them before you merge.
Aborting
...
```

Nothing is overwritten, and the stash is safe. Commit your changes or stash them, then try again.

It is different if the *committed* files have moved on since. Then there is a real merge, and it can conflict:

```console
$ git restore letter.txt events.txt
$ rm captions.txt
$ echo "4 July: concert" >> events.txt
$ git commit -qam "Add concert"
$ git stash pop
Auto-merging events.txt
CONFLICT (content): Merge conflict in events.txt
On branch summer
Changes to be committed:
  (use "git restore --staged <file>..." to unstage)
	modified:   letter.txt

Unmerged paths:
  (use "git restore --staged <file>..." to unstage)
  (use "git add <file>..." to mark resolution)
	both modified:   events.txt

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	captions.txt

The stash entry is kept in case you need it again.
$ cat events.txt
1 June: boat trip
<<<<<<< Updated upstream
4 July: concert
=======
9 July: night walk
>>>>>>> Stashed changes
```

"Updated upstream" is the branch as it is now. "Stashed changes" is yours. After a conflict `pop` does *not* remove the stash, and says so in the last line. You resolve the conflict, and then you have to drop the entry yourself.

If the two have moved far apart, there is a way without conflicts. `git stash branch` goes back to the commit where you made the stash, begins a new branch there, applies the stash and drops it. It always fits, because nothing has changed at that place, and even the staged part is staged again. The conflict is only postponed until you merge the branch, but there you can solve it in peace and with a history.

```console
$ git reset -q --hard
$ rm -f captions.txt
$ git stash branch night-walk
Switched to a new branch 'night-walk'
On branch night-walk
Changes to be committed:
  (use "git restore --staged <file>..." to unstage)
	modified:   letter.txt

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   events.txt

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	captions.txt

Dropped refs/stash@{0} (5a61c74323a43807b293879dd6e623a4c64e7c31)
```

### Lost stashes

You dropped the wrong one. When Git drops a stash, it prints a hash, and that is enough:

```console
$ git stash -q -u
$ git stash drop
Dropped refs/stash@{0} (fe5332106444325453bacf295614ac031587043d)
$ git stash apply -q fe53321
$ git status --short
 M events.txt
 M letter.txt
?? captions.txt
```

A dropped stash is a commit without a name. It stays in the repository until Git cleans up, by default not before two weeks have passed. If the hash has scrolled away, or after `git stash clear`, search for commits that nothing leads to:

```console
$ git fsck --unreachable --no-progress | awk '$2 == "commit" {print $3}' |
> xargs git log --no-walk --merges --oneline
fe53321 WIP on night-walk: 9e1cb86 Start summer issue
bd2511a WIP on summer: 9e1cb86 Start summer issue
5a61c74 On summer: summer: all
28c79a7 WIP on summer: 9e1cb86 Start summer issue
2539976 On summer: summer: greeting and dates
```

A stash has two or three parents, so `--merges` keeps the stashes themselves and hides their parts. We have dropped or popped five in this note, and all five are still there. [Dangerous Commands](https://github.com/djeada/Git-Notes/blob/main/notes/16_dangerous_commands.md) has more on such rescues.

### When not to stash

A stash is good for minutes or hours. For longer it is a bad place. It has no branch that reminds you of it, `git push` does not send it, and so it exists only on this one disk. Lists of twenty stashes from last year are common, and nobody dares to delete them.

If the work will rest until tomorrow, make a commit on its own branch. It may be called "WIP", and the tests may fail, since nobody but you uses the branch. You can push it as a backup. When you go on, `git commit --amend` or `git reset --soft HEAD~1` turns it back into work in progress.

If you want to see both states at once, or a long test is still running in your directory, use a second working directory for the same repository:

```console
$ git worktree add ../news-main main
Preparing worktree (checking out 'main')
HEAD is now at 5b5764f Fix typo
$ cat ../news-main/letter.txt
Dear members,

the hut opens in May.
$ git worktree list
/home/ada/news       9e1cb86 [night-walk]
/home/ada/news-main  5b5764f [main]
$ git worktree remove ../news-main
```

Your unfinished files stay untouched where they are, and there is nothing to put aside. All working directories share one store of commits, so this is much cheaper than a second clone, and a commit made in one is at once visible in the other. A branch can be checked out in only one of them at a time.

And often you need none of this. If the files you changed are the same on both branches, `git switch` just takes your changes along.

### Questions

**1.** You start editing on `main` and notice that you should have been on a new branch. Do you need a stash?

<details>
<summary>Answer</summary>

No. `git switch -c my-feature` makes a branch at the same commit, so no file differs and all your changes stay in place. You need a stash (`git stash`, `git switch my-feature`, `git stash pop`) if the branch exists already and has other versions of the files.

</details>

**2.** You run `git stash`, and your program still does not start in its clean state, because it finds a new configuration file. What happened?

<details>
<summary>Answer</summary>

The file is untracked, so `git stash` left it there. `git stash -u` takes it too. If it is in `.gitignore`, even that leaves it, and you have to move it yourself or use `-a`.

</details>

**3.** `git stash pop` ended with a conflict. You resolved it and committed. A week later you run `git stash pop` for another stash and get the old changes again. Why?

<details>
<summary>Answer</summary>

After a conflict `pop` keeps the entry. You had to run `git stash drop` after resolving. `git stash list` before a `pop` shows what you are going to get.

</details>

**4.** Why can `git stash branch` never conflict, although `git stash pop` on the same stash does?

<details>
<summary>Answer</summary>

A stash is applied as a merge whose base is the commit it was made on. `git stash branch` checks out exactly this commit. One side of the merge has then changed nothing, and there is nothing to disagree about.

</details>
