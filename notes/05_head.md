## Understanding HEAD

Git keeps every commit you have made. When you run `git commit`, how does it know which of them comes before the new one? When you run `git status`, how does it know which branch you are on? Both answers are in one small file.

```console
$ cat .git/HEAD
ref: refs/heads/main
```

That is all. `HEAD` says where you are. Normally it holds the name of a branch, and the branch holds the hash of a commit:

```console
$ cat .git/refs/heads/main
25b0a5b9496a4d8360340c9bcff42a00cdaa6155
$ git log --oneline --graph --all
* 25b0a5b Add baking time
| * c202b48 Add soup
|/
* 976c8ba Add yeast to bread
* 2bae5ab Add bread
```

So there are two steps from `HEAD` to a commit, and most of what follows comes from this. `HEAD` points to `main`, and `main` points to `25b0a5b`. The log shows the same as `HEAD -> main`.

(The examples use a repository with a few recipes. All output is real. The hashes in your own repositories will differ.)

### What a commit moves

A new commit takes the commit under `HEAD` as its parent. Then Git writes the new hash into the *branch* that `HEAD` names. `HEAD` itself does not change.

```console
$ echo "rest 10 min" >> bread.txt
$ git commit -am "Add resting time"
[main ecdad0b] Add resting time
 1 file changed, 1 insertion(+)
$ cat .git/HEAD
ref: refs/heads/main
$ git rev-parse --short HEAD
ecdad0b
```

`git switch` does the opposite. It leaves all branches alone and rewrites `HEAD`:

```console
$ git switch soup
Switched to branch 'soup'
$ cat .git/HEAD
ref: refs/heads/soup
$ ls
bread.txt
soup.txt
```

The files changed as well: `soup.txt` exists only on this branch. `HEAD` decides what Git puts into your working directory.

In the pictures of these notes a circle is a commit, and an arrow points from a commit to its parent.

![Three graphs: before, after a commit the branch has moved, after a switch only HEAD has moved](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/head_commit_and_switch.svg)

`git reset` moves the branch, as a commit does, but to any commit you name. This is why `git reset` can lose work and `git switch` hardly can. [Dangerous Commands](https://github.com/djeada/Git-Notes/blob/main/notes/16_dangerous_commands.md) has the details.

### Naming commits relative to HEAD

You rarely have to type a hash. `HEAD~1` is the parent of the current commit, `HEAD~2` the parent of that one, and so on. We go back to `main` and look:

```console
$ git switch -q main
$ git log --oneline
ecdad0b Add resting time
25b0a5b Add baking time
976c8ba Add yeast to bread
2bae5ab Add bread
$ git log -1 --format=%s HEAD~2
Add yeast to bread
```

A merge commit has two parents, and the second notation chooses between them. `HEAD^1` is the branch you were on when you merged, and `HEAD^2` is the branch you merged in.

```console
$ git merge -q -m "Merge soup" soup
$ git log -1 --format=%s HEAD^1
Add resting time
$ git log -1 --format=%s HEAD^2
Add soup
$ git log -1 --format=%s HEAD~2
Add baking time
```

In short, `~` goes back along the first parent, and its number says how far. `^` stays one step back, and its number says to which parent. For an ordinary commit `HEAD~1`, `HEAD^` and `HEAD~` mean the same.

![The merge commit M with its two parents, and the names of all commits relative to HEAD](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/head_relative_names.svg)

| Name | Commit |
| --- | --- |
| `HEAD`, `@` | where you are |
| `HEAD~3` | three steps back along first parents |
| `HEAD^2` | second parent of a merge |
| `HEAD^2~1` | one step back from there |
| `HEAD@{1}` | where `HEAD` was before its last move |

The last one is different from the others. It follows your own movements and not the history of the project. We need it below.

These names work wherever Git expects a commit, for example `git diff HEAD~2` or `git show HEAD^2`. In some shells `^` has a special meaning. If Git complains, put the name in quotes.

### Detached HEAD

What if you want to see the project as it was two commits ago? There is no branch at that commit. Git can still go there, by writing the hash itself into `HEAD`:

```console
$ git switch --detach HEAD~2
HEAD is now at 25b0a5b Add baking time
$ cat .git/HEAD
25b0a5b9496a4d8360340c9bcff42a00cdaa6155
$ git status
HEAD detached at 25b0a5b
nothing to commit, working tree clean
```

This is a *detached HEAD*. It sounds like damage, but it is a normal state. Only one of the two steps is missing: `HEAD` points straight to a commit, with no branch in between. `git checkout <hash>` and `git checkout <tag>` lead to the same state, and so do `git bisect` and a stop during a rebase.

Looking around, building and testing are all harmless. When you are done, `git switch main` or `git switch -` takes you back.

Plain `git switch` refuses to detach by accident:

```console
$ git switch HEAD~1
fatal: a branch is expected, got commit 'HEAD~1'
hint: If you want to detach HEAD at the commit, try again with the --detach option.
```

### Committing without a branch

Now the interesting case. We commit while `HEAD` is detached.

```console
$ echo "use rye flour" >> bread.txt
$ git commit -am "Try rye"
[detached HEAD 3cf0c8c] Try rye
 1 file changed, 1 insertion(+)
$ cat .git/HEAD
3cf0c8c5104df26a908831dfd10c1534366d4aed
```

The commit is made as usual. But there is no branch that Git could move forward, so it moves `HEAD` instead. Now `HEAD` is the only name that leads to this commit. Let us walk away from it.

```console
$ git switch main
Warning: you are leaving 1 commit behind, not connected to
any of your branches:

  3cf0c8c Try rye

If you want to keep it by creating a new branch, this may be a good time
to do so with:

 git branch <new-branch-name> 3cf0c8c

Switched to branch 'main'
```

Git warns, and even gives the command for the rescue. If you overlook the warning, the commit is not in `git log` any more, not even with `--all`:

```console
$ git log --oneline --graph --all
*   5727721 Merge soup
|\
| * c202b48 Add soup
* | ecdad0b Add resting time
* | 25b0a5b Add baking time
|/
* 976c8ba Add yeast to bread
* 2bae5ab Add bread
```

![The commit made on a detached HEAD, first held by HEAD, then by nothing, then by a new branch](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/head_detached_commit.svg)

### Getting the commit back

The commit still exists. It only has no name. Git keeps a diary of the positions of `HEAD`, the *reflog*:

```console
$ git reflog -5
5727721 HEAD@{0}: checkout: moving from 3cf0c8c5104df26a908831dfd10c1534366d4aed to main
3cf0c8c HEAD@{1}: commit: Try rye
25b0a5b HEAD@{2}: checkout: moving from main to HEAD~2
5727721 HEAD@{3}: merge soup: Merge made by the 'ort' strategy.
ecdad0b HEAD@{4}: checkout: moving from soup to main
```

Line `HEAD@{1}` is what we need: the position before the last move. A branch gives the commit a name again.

```console
$ git branch rye HEAD@{1}
$ git log --oneline -2 rye
3cf0c8c Try rye
25b0a5b Add baking time
```

This also works days later, with the hash from the reflog. But not forever. `git gc`, which Git runs from time to time, deletes commits that nothing leads to. Reflog entries protect them for 30 days if the commit is no longer part of the branch, or of `HEAD`'s present history, and for 90 days otherwise. The reflog is also private. It is not pushed, and a fresh clone starts with an empty one.

If you know beforehand that you want to keep your experiment, create the branch first:

```console
$ git switch -c wholegrain HEAD~2
Switched to a new branch 'wholegrain'
```

If you are already detached, `git switch -c <name>` works as well. It creates the branch where you stand and attaches `HEAD` to it. No commit is lost.

### Taking over a commit without its branch

Sometimes only one commit of an experiment is worth having. `git merge <hash>` brings the commit and everything before it that is missing. `git cherry-pick <hash>` copies the changes of this one commit.

```console
$ git switch -q main
$ git cherry-pick rye
Auto-merging bread.txt
CONFLICT (content): Merge conflict in bread.txt
error: could not apply 3cf0c8c... Try rye
hint: After resolving the conflicts, mark them with
hint: "git add/rm <pathspec>", then run
hint: "git cherry-pick --continue".
hint: You can instead skip this commit with "git cherry-pick --skip".
hint: To abort and get back to the state before "git cherry-pick",
hint: run "git cherry-pick --abort".
```

A conflict, since both sides changed the end of the same file. This has nothing to do with the detached `HEAD`; the same would happen between two branches. We take both lines and go on:

```console
$ sed -i '/^[<=>]\{7\}/d' bread.txt
$ git add bread.txt
$ git cherry-pick --continue
[main 98472c1] Try rye
 Date: Mon Mar 2 13:00:00 2026 +0000
 1 file changed, 1 insertion(+)
$ git log --oneline -3
98472c1 Try rye
5727721 Merge soup
ecdad0b Add resting time
```

The copy has a new hash, because it has a different parent.

### HEAD's relatives

After some commands you will find more files of this kind in `.git`:

- `ORIG_HEAD` is where `HEAD` was before a merge, a rebase or a reset. `git reset --hard ORIG_HEAD` undoes the last of them, together with all uncommitted changes.
- `FETCH_HEAD` is what the last `git fetch` brought.
- `MERGE_HEAD` and `CHERRY_PICK_HEAD` exist while a merge or a cherry-pick waits for you to resolve a conflict.

A remote has a `HEAD` too. It names the default branch, and `git clone` checks out that branch.

### Questions

**1.** `HEAD` contains `ref: refs/heads/main`. You run `git commit`. Which files under `.git/refs` and does `.git/HEAD` change?

<details>
<summary>Answer</summary>

Only `.git/refs/heads/main`, which gets the hash of the new commit. `.git/HEAD` still names `main`.

</details>

**2.** In the graph with the merge, which commits are `HEAD^2~1` and `HEAD~3`?

<details>
<summary>Answer</summary>

`HEAD^2` is "Add soup". Its parent is "Add yeast to bread", so that is `HEAD^2~1`. `HEAD~3` goes back along first parents: "Add resting time", "Add baking time", "Add yeast to bread". It is the same commit.

</details>

**3.** You checked out the tag `v1.0`, fixed a bug and committed. How do you keep the fix, and what happens if you simply switch to `main`?

<details>
<summary>Answer</summary>

`git switch -c fix-1.0` creates a branch at the new commit. If you switch to `main` first, no branch leads to the fix. Git prints its hash, and `git branch fix-1.0 <hash>` or `git branch fix-1.0 HEAD@{1}` saves it. If you do nothing, it is deleted after some weeks.

</details>
