## Dangerous Commands

You pressed Enter, and a moment later you wished you had not. Is the work gone?

It depends on one thing: did Git ever get a copy of it? `git commit`, `git stash` and even `git add` write the content into the store under `.git`. Commands like `git reset` and `git branch -D` do not delete anything from this store. They only take away the name that led there, and for some weeks you can find the content without the name. But an edit that you only saved in your editor was never in the store. If a command overwrites the file, there is no second copy.

So the commands with the worst reputation are often harmless, and a quiet one like `git restore` is not. This note tries them out.

![For six commands: which of committed, staged, edited and new content stays, can be found again, or is gone](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/danger_what_survives.svg)

The table was made by running each command in a new repository with one change of every kind, and searching for the content afterwards.

### What Git never had

We have a plan for a trip, with one edit that is not staged and one new file.

```console
$ echo "bus 17:40" >> plan.txt
$ echo "Ben: 0123 456" > phone.txt
$ git status --short
 M plan.txt
?? phone.txt
$ git restore plan.txt
$ git status --short
?? phone.txt
```

There was no question and no output, and the bus is gone. No Git command brings it back. `git restore .` does it to all files at once. So do `git checkout -- <file>`, the older form, `git switch --discard-changes` and `git reset --hard`. If it happens, look into your editor. Many editors keep a history of their own, and an open window may still undo.

The new file is still there, since none of these commands touches files that Git does not track. For those there is `git clean`. It refuses to work without `-f`, and with `-n` it only tells you what it would do. Always do this first:

```console
$ mkdir photos && touch photos/hut.jpg
$ git clean -nd
Would remove phone.txt
Would remove photos/
$ git clean -fd
Removing phone.txt
Removing photos/
```

`-d` includes directories. Ignored files stay. `-x` deletes them too, and this is the most dangerous letter here, because ignored files are not only build output. The local configuration with your passwords is ignored as well, and exists nowhere else.

### What was staged once

`git add` already makes a copy. We stage a line and then throw everything away:

```console
$ echo "bus 17:40" >> plan.txt
$ git add plan.txt
$ git reset -q --hard
$ cat plan.txt
train 8:05
hut for 4
```

The content is still in the store as a *blob*, an object that holds one file. `git fsck` checks the store, and lists objects that nothing leads to:

```console
$ git fsck --no-progress
dangling blob 520681e345a377b0329dcfc3a625358f4a16fc26
$ git cat-file -p 520681e
train 8:05
hut for 4
bus 17:40
```

The bus is back. The blob does not know its file name, so with many of them you have to look into each. `git fsck --lost-found` writes them all into `.git/lost-found/other`, where you can search with `grep`. This works for every version you have ever staged, so it helps to run `git add` before you try something bold.

### Commits

`git reset --hard HEAD~2` moves the branch back by two commits. They disappear from `git log`:

```console
$ git reset --hard HEAD~2
HEAD is now at 3d6f77c Book train
$ git log --oneline
3d6f77c Book train
$ git reflog -3
3d6f77c HEAD@{0}: reset: moving to HEAD~2
b66325e HEAD@{1}: reset: moving to HEAD
b66325e HEAD@{2}: commit: Add packing list
```

The [reflog](https://github.com/djeada/Git-Notes/blob/main/notes/05_head.md) wrote down where `HEAD` was before. We can go back there:

```console
$ git reset --hard HEAD@{1}
HEAD is now at b66325e Add packing list
$ git log --oneline
b66325e Add packing list
9de7535 Book hut
3d6f77c Book train
```

Take care with this second reset. Like every `reset --hard` it destroys uncommitted changes, and a rescue in a hurry has often done more damage than the accident. `git branch rescue HEAD@{1}` moves nothing and overwrites nothing. It gives the lost commits a name, and then you can think.

The same works after all other commands that replace or drop commits. `git commit --amend` makes a new commit and leaves the old one without a name. A rebase does this with every commit it copies, and to those you deleted from the list. When a branch is deleted, its own reflog goes too, but the reflog of `HEAD` still has every commit you made on it:

```console
$ git switch -q -c boat
$ echo "boat 10:00" >> plan.txt
$ git commit -qam "Rent a boat"
$ git switch -q main
$ git branch -D boat
Deleted branch boat (was 3a955fd).
$ git reflog -3
b66325e HEAD@{0}: checkout: moving from boat to main
3a955fd HEAD@{1}: commit: Rent a boat
b66325e HEAD@{2}: checkout: moving from main to boat
$ git branch boat HEAD@{1}
$ git log --oneline -1 boat
3a955fd Rent a boat
```

`HEAD@{n}` counts movements of `HEAD`. After a rebase this is awkward, because `HEAD` moved once for each commit. The reflog of the branch has only one entry for the whole rebase, so `git reset --hard main@{1}` goes back to the state before it. `ORIG_HEAD` does as well, until the next command that sets it.

| What happened | How to get it back |
| --- | --- |
| `reset --hard` to the wrong commit | `git branch rescue HEAD@{1}` |
| a rebase or an amend went wrong | `git branch rescue <branch>@{1}` |
| a merge you do not want, not pushed | `git reset --hard ORIG_HEAD` |
| deleted a branch | `git branch <name> <hash>`, with the hash from the message or from `git reflog` |
| commits made on a detached `HEAD` | the same |
| dropped a stash | `git stash apply <hash>` ([Stashing Files](https://github.com/djeada/Git-Notes/blob/main/notes/07_stashing_files.md)) |
| staged, never committed | `git fsck --lost-found` |
| never staged, or deleted by `git clean` | not with Git |

### How long you have

Git does clean up. `git gc` runs by itself from time to time, when many loose objects have piled up, and it deletes what nothing leads to any more. Reflog entries count as leading somewhere, and they are kept for 30 days if the commit is no longer part of the branch, and for 90 days otherwise. Objects without even a reflog entry, like our blob or a dropped stash, are deleted when they are older than two weeks.

![The shortest time that Git keeps each kind of lost content](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/danger_how_long.svg)

These are lower limits with the default settings. The commands that skip the wait are therefore the ones that really destroy commits:

```console
$ git branch -D boat
Deleted branch boat (was 3a955fd).
$ git reflog expire --expire=now --all
$ git gc -q --prune=now
$ git log -1 3a955fd
fatal: ambiguous argument '3a955fd': unknown revision or path not in the working tree.
Use '--' to separate paths from revisions, like this:
'git <command> [<revision>...] -- [<file>...]'
```

Old instructions for making a repository smaller contain exactly these lines. Do not copy them until you are sure that you miss nothing. They make every earlier mistake final.

And everything in this note is on your disk only. The reflog is never pushed, and a new clone does not have it. Against a broken disk or an `rm -rf` in the wrong directory, only a push helps.

### Force push: other people's work

Until now you could only harm yourself. `git push --force` changes the repository that others use. The server's branch is set to your commit, and whatever was there and is not in your history drops out of the branch.

`--force-with-lease` is the better form, since it refuses if the server has something your `origin/main` does not know yet. [Synchronization](https://github.com/djeada/Git-Notes/blob/main/notes/09_synchronization.md) shows it at work. But look at what it compares. Ben pushes a commit. We amend our last one, and an editor in the background runs `git fetch`:

```console
$ cd ~/ben
$ echo "tent" >> pack.txt
$ git commit -qam "Pack the tent"
$ git push -q
$ cd ~/trip
$ git commit -q --amend -m "Add list of things to pack"
$ git fetch -q
$ git push --force-with-lease
To /home/ada/server.git
 + c5dd6c3...5ce58f5 main -> main (forced update)
$ git log --oneline origin/main
5ce58f5 Add list of things to pack
9de7535 Book hut
3d6f77c Book train
```

The push went through, and Ben's tent is gone from the server. After the fetch, `origin/main` was up to date, so for Git we had "seen" his commit. We had not. `git log HEAD..origin/main` before the push would have shown it. `--force-if-includes` (since Git 2.30), given in addition, checks whether you ever had the fetched commit in your branch, and would have refused.

Can we repair it? The server is no help. A bare repository keeps no reflog by default, and you usually cannot log in there anyway. But the commit is in every clone that had it. Ben still has it on his branch. We have it too, because the reflog of `origin/main` remembers what the fetch brought:

```console
$ git reflog show origin/main
5ce58f5 refs/remotes/origin/main@{0}: update by push
c5dd6c3 refs/remotes/origin/main@{1}: fetch -q: fast-forward
$ git cherry-pick origin/main@{1}
[main dc4f49c] Pack the tent
 Author: Ben <ben@example.com>
 Date: Mon Mar 2 16:40:00 2026 +0000
 1 file changed, 1 insertion(+)
$ git push -q
$ git log --oneline origin/main
dc4f49c Pack the tent
5ce58f5 Add list of things to pack
9de7535 Book hut
3d6f77c Book train
```

So the damage of a forced push can be undone if somebody notices in time. That is the problem: the person who loses the work is not the one who ran the command. Hence the common rule. Rewrite a branch that only you use as you like, and never one that others use. Even if nothing is lost, everybody who had the old commits now sees that their branch and the server's have diverged, and a plain `git pull` merges the old commits back in beside their copies. In a review, comments may lose the lines they belong to. Most servers can enforce this for `main`, and it is worth switching on. To take back something that is already published, use `git revert`, which adds a new commit and rewrites nothing ([Making Changes](https://github.com/djeada/Git-Notes/blob/main/notes/03_making_changes.md)).

### A password in the history

Sometimes the old commits themselves have to go. In the repository `tool` somebody committed a password in C and noticed it two commits later:

```console
$ cd ~/tool
$ git log --oneline
f9a5bd5 E: remove password
c8f4fdf D: fourth version
f88ee2b C: connect to database
c04906d B: second version
7405bcf A: first version
$ git show HEAD~1:key.txt
password=swordfish
```

Commit E removed the file from the newest snapshot and from nowhere else. Anybody with a clone can read it.

The first step is not a Git command. Change the password. From the moment of the push you have to assume that somebody has it, and nothing you do to the repository changes that. After this the leak is harmless, and often you can stop here.

If the content must still disappear, or if the problem is a huge file and not a password, every commit from C on has to be built again without it. The tool for this is [git filter-repo](https://github.com/newren/git-filter-repo). It is not part of Git (`pip install git-filter-repo`). For simple cases there is also the [BFG Repo-Cleaner](https://rtyley.github.io/bfg-repo-cleaner/). `filter-repo` insists on a fresh clone, so that the original stays as a backup, and it removes the remote, so that you do not push by accident:

```bash
git clone https://example.com/tool.git tool-clean
cd tool-clean
git filter-repo --invert-paths --path key.txt
git remote add origin https://example.com/tool.git
git push --force --all
git push --force --tags
```

To see the effect here we use `git filter-branch`, which comes with Git. Its own manual tells you not to use it, because it is slow and full of traps. For five commits it will do.

```console
$ export FILTER_BRANCH_SQUELCH_WARNING=1
$ git filter-branch --index-filter "git rm -q --cached --ignore-unmatch key.txt" > /dev/null 2>&1
$ git log --oneline
a338c1f E: remove password
c814178 D: fourth version
297d661 C: connect to database
c04906d B: second version
7405bcf A: first version
```

![Five commits, of which the last three are replaced by copies, while A and B stay the same](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/danger_filter_history.svg)

A and B are the same commits as before. C has a new hash because its content changed. D and E have new hashes because their parents changed. (E is empty now. `filter-repo` leaves out commits that become empty.) So the later a file came in, the less has to be rewritten.

And the old commits are not gone yet:

```console
$ git log --oneline --all --graph
* a338c1f E: remove password
* c814178 D: fourth version
* 297d661 C: connect to database
| * f9a5bd5 E: remove password
| * c8f4fdf D: fourth version
| * f88ee2b C: connect to database
|/
* c04906d B: second version
* 7405bcf A: first version
$ git show refs/original/refs/heads/main~1:key.txt
password=swordfish
```

`filter-branch` keeps them under `refs/original`. (`filter-repo` cleans up by itself.) Here the commands from above are finally the right ones:

```console
$ git update-ref -d refs/original/refs/heads/main
$ git reflog expire --expire=now --all
$ git gc -q --prune=now
$ git log --oneline --all -- key.txt
```

That was the easy part, because it was one repository. On a hosting site, old commits often stay reachable by their hash and through pull requests, and you have to ask the operator to remove them. Every fork and every clone still has the old history. If only one person goes on in an old clone and merges, everything comes back. So all of them have to clone again, on the same day. This is why changing the password is the real solution and rewriting the history the exception.

### Habits that help

Commit often. A bad commit on your own branch costs nothing, and it is the difference between the first and the last two columns of the table at the top.

Before you rewrite something, set a name: `git branch backup`. It is one small file, and it saves you from searching the reflog. Delete it when all is well.

Before you delete something, look first, with `git status`, `git clean -n`, or `git log HEAD..origin/<branch>` before a forced push.

And if something has gone wrong, stop. As long as you do not run `gc` or another `reset --hard`, time is on your side.

### Questions

**1.** You edited a file, ran `git add`, edited it again, and then ran `git reset --hard`. What can you get back?

<details>
<summary>Answer</summary>

The version you staged, as a blob that `git fsck` finds. The edits after `git add` are lost.

</details>

**2.** A colleague ran `git reset --hard HEAD~1` by mistake, and then, to undo it, `git reset --hard HEAD~1` again. How does he get back to the start?

<details>
<summary>Answer</summary>

`HEAD` has moved twice, so the start is `HEAD@{2}`. `ORIG_HEAD` would be wrong here, since the second reset has overwritten it. It is best to look at `git reflog` first, and to go back with `git reset --hard HEAD@{2}`.

</details>

**3.** Somebody force-pushed to `main` and Ben's commit is gone from the server. Ben is on holiday with his laptop. Where else can you look?

<details>
<summary>Answer</summary>

In every clone that fetched after Ben's push and before the forced one: `git reflog show origin/main` lists the old position. The build server is a good candidate, and on some hosting sites the list of events or a pull request shows the hash.

</details>

**4.** Why does removing a file that was added in the very first commit change every hash of the repository?

<details>
<summary>Answer</summary>

The first commit gets new content and with it a new hash. The second commit contains the hash of its parent, so it changes too, and so on up to the newest. All branches and tags have to be pointed to the copies.

</details>
