## Working with Branches

You are halfway through a change when somebody finds a mistake in the version that everybody uses. The half-finished change must not go out, and the mistake cannot wait. You need two states of the project side by side, and later you need to put them together again.

Branches do both. Making one costs almost nothing, because a branch is only a name for a commit. The interesting part is putting things together, and most of this note is about that.

Our example is the price script of a mountain hut. In place of an editor we use `sed` to change a line, so that you can paste the commands.

```console
$ cat price.sh
adult=40
child=20

# a family: two adults and one child
total=$((2 * adult + child))

echo "family: $total EUR"
$ bash price.sh
family: 100 EUR
$ git log --oneline
18fbd36 Add season
56c328a Add price script
```

### A name for a commit

We want to try a lower price for children. First we make a branch for it.

```console
$ git branch child-price
$ cat .git/refs/heads/child-price
18fbd36df2cee03e8e692b90171b0c50167ee56c
$ cat .git/refs/heads/main
18fbd36df2cee03e8e692b90171b0c50167ee56c
```

That is the whole branch: one small file with the hash of a commit. No project files were copied, so this is just as fast in a repository of ten gigabytes. Both branches name the same commit now, and Git does not record that one "came from" the other.

`git branch <name>` only makes the name. You are still where you were, as the star shows:

```console
$ git branch
  child-price
* main
$ git switch child-price
Switched to branch 'child-price'
```

Usually you want both steps at once, and `git switch -c child-price` does that. In older instructions you will find `git checkout child-price` and `git checkout -b child-price`. They do the same. `git checkout` also restores files, though, and if you mistype a branch name and a file has that name, it overwrites the file without asking. `git switch` (since Git 2.23) only handles branches.

Now a commit. It moves the branch we are on, and no other. [Understanding HEAD](https://github.com/djeada/Git-Notes/blob/main/notes/05_head.md) shows how Git keeps track of this.

```console
$ sed -i 's/child=20/child=15/' price.sh
$ git commit -am "Lower price for children"
[child-price 3a50e55] Lower price for children
 1 file changed, 1 insertion(+), 1 deletion(-)
$ bash price.sh
family: 95 EUR
$ git switch main
Switched to branch 'main'
$ bash price.sh
family: 100 EUR
```

A family pays 2 × 40 + 15 = 95 EUR on the branch and still 100 EUR on `main`. The file on disk changed when we switched.

What happens to edits that you have not committed when you switch? If the edited file is the same on both branches, Git leaves your edit in place and it comes along. If the file differs, Git refuses:

```console
$ sed -i 's/family:/a family pays/' price.sh
$ git switch child-price
error: Your local changes to the following files would be overwritten by checkout:
	price.sh
Please commit your changes or stash them before you switch branches.
Aborting
$ git restore price.sh
```

Here we threw the edit away. If you want to keep it, commit it or [stash it](https://github.com/djeada/Git-Notes/blob/main/notes/07_stashing_files.md).

### Merging when only one side moved

The lower price is accepted. To merge, go to the branch that shall *receive* the change, and name the other one.

```console
$ git merge child-price
Updating 18fbd36..3a50e55
Fast-forward
 price.sh | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
$ bash price.sh
family: 95 EUR
$ git log --oneline
3a50e55 Lower price for children
18fbd36 Add season
56c328a Add price script
```

Nothing had happened on `main` since the branch began, so there was nothing to combine. Git moved the name `main` forward to the commit of `child-price`. This is a *fast-forward*. There is no new commit, and afterwards you cannot see that a branch ever existed.

Some teams want to see it. `git merge --no-ff` makes a merge commit even if a fast-forward is possible. The commit has two parents, it can carry a message about the whole change, and `git revert -m 1` can undo the change in one step. The price is one more commit for each branch, which is hardly worth it for a branch with a single small commit. The opposite wish is `git merge --ff-only`. It moves the name forward or fails, and it never makes a commit.

![The same branch merged by a fast-forward, with --no-ff, and after main had moved on](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/branches_three_merges.svg)

### Merging when both sides moved

A second branch adds breakfast. Meanwhile the price for adults goes up on `main`.

```console
$ git switch -q -c breakfast
$ echo 'echo "with breakfast: $((total + 3 * 8)) EUR"' >> price.sh
$ git commit -qam "Add breakfast"
$ git switch -q main
$ sed -i 's/adult=40/adult=45/' price.sh
$ git commit -qam "Raise price for adults"
$ git log --oneline --graph --all -4
* 0dd496b Raise price for adults
| * 7505a5f Add breakfast
|/
* 3a50e55 Lower price for children
* 18fbd36 Add season
```

The branches have *diverged*: each has a commit that the other lacks. No name can simply move forward, and `--ff-only` says so:

```console
$ git merge --ff-only breakfast
...
fatal: Not possible to fast-forward, aborting.
```

A normal merge has to build a new version of `price.sh`. Comparing the two versions is not enough. One says `adult=45` and the other `adult=40`, and nothing in the two files tells which is the newer wish. So Git looks at a third version, the last commit that both branches share. It is called the *merge base*.

```console
$ git merge-base main breakfast
3a50e555fafc7756cb2ee3b4b66cc4e5e81df3de
$ git show child-price:price.sh | head -1
adult=40
```

This is the commit where `child-price` still points, and there the line says `adult=40`. So `breakfast` never touched this line, `main` did, and the 45 is right. The rule for every part of a file is: if only one side changed it, take the changed one. This is called a *three-way merge*, after the three versions.

![The price script in the merge base, on main, on breakfast and in the result, with the changed lines marked](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/branches_three_way.svg)

```console
$ git merge -m "Merge breakfast" breakfast
Auto-merging price.sh
Merge made by the 'ort' strategy.
 price.sh | 1 +
 1 file changed, 1 insertion(+)
$ bash price.sh
family: 105 EUR
with breakfast: 129 EUR
$ git log --oneline --graph -4
*   009a08b Merge breakfast
|\
| * 7505a5f Add breakfast
* | 0dd496b Raise price for adults
|/
* 3a50e55 Lower price for children
```

The result has both changes: 2 × 45 + 15 = 105, and 24 more for three breakfasts.

Before you merge, you may want to see what a branch would bring. `git log main..breakfast` lists the commits that `breakfast` has and `main` lacks. With three dots, `git log main...breakfast` lists the commits that are on one side only, whichever side that is. For `git diff` the dots mean something else. `git diff main...breakfast` compares the merge base with `breakfast`, so it shows just the work of the branch. `git diff main..breakfast` compares the two tips, and the new commits of `main` appear in it as if the branch had undone them.

### Conflicts

If both sides changed the same part, the rule has no answer. We let that happen.

```console
$ git switch -q -c summer
$ sed -i 's/adult=45/adult=48/' price.sh
$ git commit -qam "Summer price"
$ git switch -q main
$ sed -i 's/adult=45/adult=50/' price.sh
$ git commit -qam "New price for adults"
$ git merge summer
Auto-merging price.sh
CONFLICT (content): Merge conflict in price.sh
Automatic merge failed; fix conflicts and then commit the result.
$ git status --short
UU price.sh
$ head -7 price.sh
<<<<<<< HEAD
adult=50
=======
adult=48
>>>>>>> summer
child=15
```

`UU` means that both sides modified the file and nobody has decided yet. (`AA` would mean that both sides added a new file of this name.) Everything Git could merge is merged already. For the rest it wrote both versions into the file. Above the `=======` is the version of the branch you are on, below it the one that is coming in.

The markers do not show what was there before, and often that is exactly what you need to know. You can ask for the base too:

```console
$ git checkout --conflict=diff3 price.sh
Recreated 1 merge conflict
$ head -7 price.sh
<<<<<<< ours
adult=50
||||||| base
adult=45
=======
adult=48
>>>>>>> theirs
```

So the price was 45. One side wanted 3 EUR more, the other 5. `git config --global merge.conflictStyle diff3` makes this the default. I recommend it.

Which price is right? Git cannot know, and you may not know either. Look at `git log --merge -p`, which shows the commits behind the conflict, or ask the person who made the other change. The answer can be one side, the other, or something new. Then edit the file until it is what you want, without markers, and stage it. Git does not let you commit before that:

```console
$ git commit -m "Merge summer"
error: Committing is not possible because you have unmerged files.
hint: Fix them up in the work tree, and then use 'git add/rm <file>'
hint: as appropriate to mark resolution and make a commit.
fatal: Exiting because of an unresolved conflict.
U	price.sh
$ sed -i -e '/^[<|=>]\{7\}/d' -e '/adult=4[58]/d' price.sh
$ head -3 price.sh
adult=50
child=15
$ git diff --check
$ git add price.sh
$ git commit -m "Merge summer, keep 50 EUR"
[main d8a505e] Merge summer, keep 50 EUR
```

`git add` means "this file is resolved", and Git believes you. If the markers are still in the file, they are committed. `git diff --check` finds them, but only before you run `git add` (afterwards it needs `--staged`).

If you do not want to resolve a conflict now, `git merge --abort` restores the state before the merge. Start a merge with a clean working directory. Then this always works.

### A merge without conflicts can still be wrong

Git compares lines. It does not know what they mean. In autumn, adults shall get 10 % off. Two people hear about it. One changes the price, the other changes the formula.

```console
$ git switch -q -c autumn
$ sed -i 's/adult=50/adult=45/' price.sh
$ git commit -qam "10% off for adults"
$ bash price.sh | head -1
family: 105 EUR
$ git switch -q main
$ sed -i 's/2 \* adult/2 * adult * 90 \/ 100/' price.sh
$ git commit -qam "Autumn: adults pay 90%"
$ bash price.sh | head -1
family: 105 EUR
$ git merge -m "Merge autumn" autumn
Auto-merging price.sh
Merge made by the 'ort' strategy.
 price.sh | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
$ bash price.sh | head -1
family: 96 EUR
```

Each branch alone gives the right answer, 105 EUR. Merged, the discount counts twice: 2 × 45 × 0.9 + 15 = 96. The lines are far enough apart, so there is no conflict and no warning. The opposite happens as well: two harmless changes in neighbouring lines do conflict.

So test the result of a merge, and not only the two branches. This is why many teams let their build server test the merged state before it reaches `main`. We undo this merge:

```console
$ git reset -q --hard ORIG_HEAD
$ git branch -D autumn
Deleted branch autumn (was d1c26e7).
```

### Rebase: moving a branch to a new base

There is another way to bring diverged branches together. We prepare a branch with two commits, and `main` moves on by one.

```console
$ git switch -q -c groups
$ echo "groups of 10 or more: call us" > groups.txt
$ git add groups.txt && git commit -qm "Add groups"
$ echo "one guide sleeps free" >> groups.txt
$ git commit -qam "Free place for guides"
$ git switch -q main
$ echo "closed on Mondays" >> season.txt
$ git commit -qam "Closed on Mondays"
$ git log --oneline --graph main groups -4
* d883889 Closed on Mondays
| * fcc00c4 Free place for guides
| * e4d2fae Add groups
|/
* f1511ee Autumn: adults pay 90%
```

We could merge now and get a merge commit. Or we could pretend that the work on `groups` started only after the last commit of `main`:

```console
$ git switch -q groups
$ git rebase main
...
Successfully rebased and updated refs/heads/groups.
$ git log --oneline --graph main groups -4
* e6a0907 Free place for guides
* d18ff10 Add groups
* d883889 Closed on Mondays
* f1511ee Autumn: adults pay 90%
```

Git took the changes of each commit and applied them again, one after the other, on top of `main`. Look at the hashes. These are new commits. A commit's hash covers its parent, so a commit cannot be moved, only copied. The old two still exist, but the branch does not lead to them any more. `ORIG_HEAD` and the reflog do.

`main` has not changed. Now it can fast-forward, and the history is a straight line:

```console
$ git switch -q main
$ git merge groups
Updating d883889..e6a0907
Fast-forward
 groups.txt | 2 ++
 1 file changed, 2 insertions(+)
 create mode 100644 groups.txt
```

![A branch with two commits before the rebase, after it, and after main has moved forward](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/branches_rebase.svg)

A straight history is easier to read and to search. But it tells a story that did not happen. The copies were never tested where they now stand: if the first of them no longer compiles on the new `main`, nobody notices as long as the last one does. And anybody who has the old commits, because you had pushed the branch, now has a history that differs from yours. The usual agreement follows from this. Rebase your own branch as often as you like before others work with it. Do not rebase a branch that others have built on. If you must publish a rebased branch, read about the forced push in [Dangerous Commands](https://github.com/djeada/Git-Notes/blob/main/notes/16_dangerous_commands.md) first.

A rebase can stop at a conflict, and it can do so once for each commit. Then "ours" and "theirs" are the other way round from what you expect:

```console
$ git switch -q -c winter HEAD~3
$ sed -i 's/adult=50/adult=60/' price.sh
$ git commit -qam "Winter price"
$ git switch -q main
$ sed -i 's/adult=50/adult=52/' price.sh
$ git commit -qam "Two EUR for the new roof"
$ git switch -q winter
$ git rebase main 2>&1 | grep CONFLICT
CONFLICT (content): Merge conflict in price.sh
$ git checkout --ours price.sh
Updated 1 path from the index
$ grep adult= price.sh
adult=52
```

We are working on `winter`, but `--ours` gave us the line of `main`. During a rebase Git stands on `main` and brings in your commits one by one, so "ours" is the new base and "theirs" is your own commit. Resolve the file as in a merge, run `git add`, and then `git rebase --continue`. `git rebase --skip` leaves out the commit that does not fit. `git rebase --abort` puts the branch back as it was:

```console
$ git rebase --abort
$ git log --oneline -1
f2efcbc Winter price
```

[Squashing Commits](https://github.com/djeada/Git-Notes/blob/main/notes/10_squashing_commits.md) uses the interactive form of the same command to combine and reorder commits.

### Branches on a server

A clone gets all commits of the server, but only one local branch. The others are there as *remote-tracking branches*, which remember where the branches of the server were when you last asked.

```console
$ git clone -q ~/server.git ~/ben
$ cd ~/ben
$ git branch
* main
$ git branch -a
* main
  remotes/origin/HEAD -> origin/main
  remotes/origin/main
  remotes/origin/menu
$ git switch menu
Switched to a new branch 'menu'
branch 'menu' set up to track 'origin/menu'.
```

There was no local branch `menu`, but exactly one remote had one. So Git created a local branch and linked the two. This link, the *upstream*, is what `git pull` and `git push` use when you give them no names. For an existing branch you can set it with `git branch -u origin/menu`. The rest is in [Synchronization](https://github.com/djeada/Git-Notes/blob/main/notes/09_synchronization.md).

### Cleaning up

A merged branch has done its work. Deleting it removes the name and no commits.

```console
$ cd ~/hut
$ git switch -q main
$ git branch --merged
  breakfast
  child-price
  groups
* main
  summer
$ git branch -d child-price breakfast summer groups
Deleted branch child-price (was 3a50e55).
Deleted branch breakfast (was 7505a5f).
Deleted branch summer (was 402b7f0).
Deleted branch groups (was e6a0907).
$ git branch -d winter 2>&1 | grep -o "error.*merged"
error: the branch 'winter' is not fully merged
```

`-d` refuses if commits would be left without a name. It checks against the upstream of the branch or, if there is none, against the branch you are on. So a branch that is merged into `dev` can be deleted from there, even though `main` knows nothing about it. `-D` deletes in any case. Git will not delete the branch you are on, with either letter.

```console
$ git branch -D winter
Deleted branch winter (was f2efcbc).
```

The hash at the end is your way back. `git branch winter <hash>` restores the branch.

To rename the current branch, use `git branch -m <new-name>`. A copy on the server keeps its old name.

### How long should a branch live?

The more both sides change, the more often they touch the same lines, and the longer ago the people involved thought about them. A branch that lives for a day rarely conflicts. One that lives for two months conflicts often, and it also hides its double discounts for two months. So make a branch for one fix or one feature, and merge it as soon as it is useful. If a feature takes long, merge `main` into it regularly, or bring it to `main` in small parts that are not switched on yet.

Some projects need branches that stay, for example one for each version that still gets fixes. [Branching Strategies](https://github.com/djeada/Git-Notes/blob/main/notes/14_branching_strategies.md) compares the usual arrangements.

### Questions

**1.** In the base a line says `timeout=30`. On `main` it still says 30, on your branch 60. Far away in the same file, both branches changed `retries=3` to `retries=5`. Does the merge conflict, and what is the result?

<details>
<summary>Answer</summary>

No conflict. Only your branch changed the timeout, so it becomes 60. Both sides changed `retries`, but to the same value, so there is nothing to decide: 5.

</details>

**2.** You change `timeout` to 60 on a branch, then find that it was a bad idea and change it back to 30 on the same branch. Meanwhile `main` set it to 45. What does the merge give?

<details>
<summary>Answer</summary>

45, without a conflict. A merge compares only the two tips and the base. Your tip is the same as the base in this line, so only `main` counts as changed. The commits in between do not matter. A rebase, on the other hand, applies them one by one and stops at the first.

</details>

**3.** `feature` has 5 commits, and `main` has gained 3 since the branch began. How many new commits does `git merge feature` make on `main`? How many does `git rebase main` make on `feature`?

<details>
<summary>Answer</summary>

The merge makes one, with two parents. The rebase makes five, copies of the commits on `feature`. (Fewer, if `main` already contains the same change as one of them. Git leaves such a commit out.)

</details>

**4.** After a merge all tests of both branches pass on their own, and Git reported no conflict. Why run them again on the merged state?

<details>
<summary>Answer</summary>

Because the merged state is a version that nobody has ever run. Git combined the lines. Whether they work together, as with the discount that counted twice, only a test can tell.

</details>
