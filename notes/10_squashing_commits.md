## Squashing Commits

You have added the VAT to a small bill calculator. It works now, but the way there was not straight:

```console
$ git log --oneline main..vat
3644003 fix, really
ea00b37 typo
93d4eae wip
24eac1f Add VAT
$ git switch -q vat
$ bash bill.sh
VAT 19
total 119
$ for c in $(git rev-list --reverse main..vat); do git show $c:bill.sh | bash | xargs; done
VAT 190
VAT 190 toatl 290
VAT 190 total 290
VAT 19 total 119
```

The last command runs the script as it was in each of the four commits. The first says that the tax on 100 is 190. Then there is a total with a spelling mistake, then one that is spelled correctly and wrong. Only the last is of use to anybody. A colleague who reviews the branch, or who searches the history next year, should not have to read the other three.

*Squashing* turns several commits into one. It sounds like a complicated operation on changes. In fact, there is almost nothing to do, because of how Git stores commits.

### Why it is easy

A commit is not a list of changes. It is a complete snapshot of the project (a *tree*), together with a message and the hash of its parent. What Git shows as "the changes" is the difference between the two snapshots.

So the squashed commit needs the snapshot of the *last* commit and the parent of the *first*. That is all. The snapshot exists already. We make a second branch to play with, and do it by hand:

```console
$ git switch -q -c by-hand
$ git merge-base main HEAD
3780bfce7252b193f8ccf3b40295147dbf1082dc
$ git reset --soft $(git merge-base main HEAD)
$ git status --short
M  bill.sh
$ git commit -m "Add VAT and total"
[by-hand 52b1ec3] Add VAT and total
 1 file changed, 3 insertions(+)
$ git log --oneline --graph --all
* 52b1ec3 Add VAT and total
| * 3644003 fix, really
| * ea00b37 typo
| * 93d4eae wip
| * 24eac1f Add VAT
|/
* 3780bfc Add README
* 11d2e88 Add net price
```

`git merge-base` finds the commit where the branch began. `git reset --soft` moves the branch back to it and touches nothing else, so your files and the staging area still have the final state. The next commit records it. Both branches end in the same snapshot, with the same hash:

```console
$ git rev-parse vat^{tree} by-hand^{tree}
21b6e619810b592ac0d3f44699a94eb2554943cf
21b6e619810b592ac0d3f44699a94eb2554943cf
```

![Four commits become one; the last commit of the old branch and the new commit have the same tree](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/squash_same_tree.svg)

This also tells you that a squash of a whole branch cannot break anything. If the tests passed before, they pass now, since not one byte is different.

There is one trap. Make a new commit after the reset, and do not use `git commit --amend`. After the reset you stand on the commit where the branch began, and that one belongs to `main`. `--amend` would replace it with a copy that contains your work too, and the copy would sit beside `main` instead of on top of it.

### Choosing with an interactive rebase

Often you do not want to press everything into one commit. You want to keep two good ones and get rid of the three repairs in between. For this there is the interactive rebase. A [rebase](https://github.com/djeada/Git-Notes/blob/main/notes/04_working_with_branches.md) applies the commits of a branch again, one by one. With `-i` you decide what happens to each.

`git rebase -i main` opens your editor with a list. (`git rebase -i HEAD~4` gives the same here. `HEAD~4` is the commit *before* the first one you want to change.)

```text
pick 24eac1f Add VAT
pick 93d4eae wip
pick ea00b37 typo
pick 3644003 fix, really
```

(Newer versions of Git put a `#` before the message.) The oldest commit is at the top, the other way round than in `git log`, because Git works through the list from top to bottom. You edit the words in front:

- `pick` takes the commit as it is.
- `fixup` (or `f`) adds the changes to the commit in the line above and throws the message away.
- `squash` (or `s`) does the same, but afterwards opens the editor with all the messages, so that you can write a new one from them.
- `reword` takes the commit and lets you change its message.
- `drop`, or deleting the line, leaves the commit out. Its changes are gone from the branch.

You can also move lines, and the commits change their order. The first line cannot be `fixup` or `squash`, since there is nothing above it. Git stops with "cannot 'fixup' without a previous commit". Go back one commit further in that case.

We want `pick` once and `fixup` three times. In place of the editor we let `sed` change the list. Git takes the editor for it from the variable `GIT_SEQUENCE_EDITOR`:

```console
$ git switch -q vat
$ GIT_SEQUENCE_EDITOR="sed -i 2,4s/pick/fixup/" git rebase -i main
...
Successfully rebased and updated refs/heads/vat.
$ git log --oneline --graph --all
* 28f8c3d Add VAT
| * 52b1ec3 Add VAT and total
|/
* 3780bfc Add README
* 11d2e88 Add net price
```

Again one commit and the same snapshot. Only the message differs, because `fixup` kept "Add VAT".

If you moved lines, or left some out, the calculation above does not hold any more. The commits in the middle are states that never existed before, and there can be conflicts. Then run the tests again. `git rebase -i --exec "make test" main` runs a command after every commit and stops at the first that fails. `git rebase --abort` brings you back to the start at any time.

### Marking repairs while you work

If you notice a mistake in an older commit of your branch, you can write down at once where the repair belongs. We begin a second branch with two proper commits:

```console
$ git switch -q -c discount
$ sed -i 's/net=100/net=$((100 - 100 * 5 \/ 10))/' bill.sh
$ git commit -qam "Add 5% discount"
$ echo "5% discount until May" >> README
$ git commit -qam "Describe the discount"
$ bash bill.sh
VAT 9
total 59
```

The net price should be 95 and the VAT 18, but the script divides by 10 where it should divide by 100, and takes half off. The repair belongs to the first commit. `--fixup` makes a commit whose message says so:

```console
$ sed -i 's/5 \/ 10))/5 \/ 100))/' bill.sh
$ git commit -qa --fixup HEAD~1
$ git log --oneline vat..
9da8da6 fixup! Add 5% discount
747125b Describe the discount
bea5ad1 Add 5% discount
$ GIT_SEQUENCE_EDITOR=true git rebase -i --autosquash vat
...
Successfully rebased and updated refs/heads/discount.
$ git log --oneline vat..
18da940 Describe the discount
39ad17f Add 5% discount
$ git show HEAD~1:bill.sh | head -1
net=$((100 - 100 * 5 / 100))
```

With `--autosquash` Git moved the `fixup!` line under its target and marked it. We only had to accept the list. (`GIT_SEQUENCE_EDITOR=true` does that. Git 2.44 and newer also accept `--autosquash` without `-i`.) `git config --global rebase.autoSquash true` makes it the default for interactive rebases. Reviewers like this way of working: they see each repair as a commit of its own, and the cleaning up comes at the end.

### Squashing while merging

You can also leave the branch untidy and squash at the moment of the merge:

```console
$ git switch -q main
$ git merge --squash discount
Updating 3780bfc..18da940
Fast-forward
Squash commit -- not updating HEAD
 README  | 1 +
 bill.sh | 5 ++++-
 2 files changed, 5 insertions(+), 1 deletion(-)
$ git status --short
M  README
M  bill.sh
$ git commit -qm "Add VAT and discount"
$ git log --oneline --graph main discount
* f42d5ef Add VAT and discount
| * 18da940 Describe the discount
| * 39ad17f Add 5% discount
| * 28f8c3d Add VAT
|/
* 3780bfc Add README
* 11d2e88 Add net price
```

`git merge --squash` puts the combined changes of the branch into your files and stages them. Then it stops, and you make an ordinary commit. The button "Squash and merge" of GitHub and similar sites does this on the server. It is convenient, because nobody has to rewrite a branch or force a push.

The name is misleading, though, since this is not a merge. The new commit has *one* parent. Nothing in the history says that `discount` is contained in `main`, and Git does not know it either:

```console
$ git branch -d discount 2>&1 | grep -o "error.*merged"
error: the branch 'discount' is not fully merged
```

You have to use `-D`, and you have to know yourself that the work is safe.

### After a squash merge, the branch is finished

The missing link does more harm if somebody goes on working on the branch. The VAT changes from 19 % to 7 %, we do it on the old branch, and nobody has touched `main`:

```console
$ git switch -q discount
$ sed -i 's/net \* 19/net * 7/' bill.sh
$ git commit -qam "Lower VAT"
$ git switch -q main
$ git merge discount
Auto-merging bill.sh
CONFLICT (content): Merge conflict in bill.sh
Automatic merge failed; fix conflicts and then commit the result.
$ git diff | head -13
diff --cc bill.sh
index 1fbe5d0,0d05e5e..0000000
--- a/bill.sh
+++ b/bill.sh
@@@ -1,4 -1,4 +1,8 @@@
  net=$((100 - 100 * 5 / 100))
++<<<<<<< HEAD
 +vat=$((net * 19 / 100))
++=======
+ vat=$((net * 7 / 100))
++>>>>>>> discount
  echo "VAT $vat"
  echo "total $((net + vat))"
```

A conflict with ourselves. A merge compares both sides with their last common commit. After a real merge that would have been the old tip of `discount`, and only the 7 would have been new. But after the squash the last common commit is still "Add README". From there, both sides seem to have added the VAT independently, once with 19 and once with 7.

![After a real merge the merge base is the tip of the branch, after a squash merge it is still the old fork point](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/squash_merge_base.svg)

So delete a branch after a squash merge, and start the next one from `main`. If you have already gone on, as here, carry over only the new commits. `git rebase --onto main <old tip> <branch>` does this: it takes the commits after the old tip and applies them to `main`.

```console
$ git merge --abort
$ git rebase --onto main discount~1 discount
...
Successfully rebased and updated refs/heads/discount.
$ git log --oneline --graph main discount
* 01de8e3 Lower VAT
* f42d5ef Add VAT and discount
* 3780bfc Add README
* 11d2e88 Add net price
```

For the same reason, do not squash between two branches that both live on, such as `develop` and `main`. Every later merge would meet all the old changes again.

### If the commits were already pushed

A squashed commit is a new commit. The server still has the old ones, and it rejects your push, because your branch does not contain them. For your own branch, `git push --force-with-lease` replaces them. [Synchronization](https://github.com/djeada/Git-Notes/blob/main/notes/09_synchronization.md) explains what this option checks and when it fails to protect you.

If others have based work on the old commits, do not squash. They would have to repeat what we just did with `--onto`. If you still want a clean version, make a new branch from the squashed commit and leave the old one alone.

### What to squash

Squashing throws information away. Whether that is good depends on the information.

"typo", "wip" and "fix, really" tell the next reader nothing, and the broken states in between do harm. If you look for a bug with `git bisect`, a commit that never worked can lead the search astray. Such commits should go.

A branch in which you first rename a function in 40 files and then change three lines in it is another matter. As two commits, each can be checked in a minute. As one, the three lines drown. And if `git bisect` finds a commit with 900 changed lines, you still have to search the 900 lines, while 30 commits of 30 lines each would have led you to one of them in five more steps. The reasons for each step, written in the messages, are lost too, and so are the authors if several people worked on the branch. A commit has only one author field. The others can be named in the message, in lines that begin with `Co-authored-by:`.

A good rule is that each commit left on `main` should be one step that works and can be explained in one sentence. For a small feature that is often one commit, and then a squash merge is the simplest way to get there. A large branch deserves the interactive rebase.

### Questions

**1.** After `git reset --soft HEAD~3` and `git commit`, how does the difference between the new commit and its parent relate to the three old commits?

<details>
<summary>Answer</summary>

It is their sum. If one of them added a line and a later one removed it, the line does not appear at all. This is worth knowing if you once committed a password: a squash takes it out of the branch, but the old commits still exist, in your reflog and wherever you have pushed them.

</details>

**2.** The list of an interactive rebase says `pick A`, `fixup B`, `pick C`, `fixup D`. How many commits come out, and which messages do they have?

<details>
<summary>Answer</summary>

Two. The first has the changes of A and B and the message of A, the second the changes of C and D and the message of C.

</details>

**3.** You squashed too much. The branch is not pushed yet. How do you get the single commits back?

<details>
<summary>Answer</summary>

They have not been changed or deleted. Right after a rebase or a reset, `git reset --hard ORIG_HEAD` goes back. Later, look for the old tip in `git reflog show <branch>` and reset to that.

</details>

**4.** Somebody merged `topic` with a squash. How can you check that nothing of `topic` is missing on `main`, without reading the commits?

<details>
<summary>Answer</summary>

If `main` had not moved otherwise, `git diff main topic` is empty, since both have the same snapshot. If `main` has other commits too, compare the two sets of changes: `git show <squash commit>` should show the same lines as `git diff main...topic`, which compares `topic` with the commit where it began.

</details>
