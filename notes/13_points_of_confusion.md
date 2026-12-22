## Points of Confusion

Some ideas about Git are wrong and still work most of the time. That makes them stubborn. You find out on the day when they fail, usually with work at stake. The remedy is a small experiment: a repository with two or three commits, made in a minute, in which the idea and the truth predict different results. This note does it for seven such ideas. Try them yourself, and use the same method when the next doubt comes up.

A few common ones are settled where their topic is explained. A commit [is not a diff](https://github.com/djeada/Git-Notes/blob/main/notes/01_introduction_to_version_control.md#a-commit-is-a-snapshot). `git commit` [does not look at your files](https://github.com/djeada/Git-Notes/blob/main/notes/03_making_changes.md#a-commit-takes-the-staged-version) but at the staging area. `.gitignore` [does nothing for files already tracked](https://github.com/djeada/Git-Notes/blob/main/notes/02_create_repository.md#the-first-commit). Deleting a password [does not remove it from the history](https://github.com/djeada/Git-Notes/blob/main/notes/03_making_changes.md#a-file-that-should-never-have-been-committed). And a [detached HEAD](https://github.com/djeada/Git-Notes/blob/main/notes/05_head.md#detached-head) is not an error.

### "A branch is a copy of the project"

A branch is often described as a parallel universe, or as a separate line of work. If that were a copy, a hundred branches would need a hundred times the space. We create them and count the bytes:

```console
$ for i in $(seq 100); do git branch try-$i; done
$ cat .git/refs/heads/main
7b2ead357f6b40fb648a95284334dfd23888c482
$ cat .git/refs/heads/* | wc -c
4141
```

That is 101 branches at 41 bytes, a hash and a line break. A branch is a name for one commit, and the history behind it follows from the parents. So creating one costs nothing, and there is no reason to hesitate.

The same picture explains deletion. `git branch -d` removes a name and no commits. If the branch you are on (or the upstream branch) also leads to them, nothing is lost. If not, Git refuses and asks for `-D`. [Working with Branches](https://github.com/djeada/Git-Notes/blob/main/notes/04_working_with_branches.md) continues here.

### "My changes belong to the branch I made them on"

We edit a file on `main` and switch to another branch. Where is the edit?

```console
$ echo "yeast" >> bread.txt
$ git switch try-1
Switched to branch 'try-1'
M	bread.txt
$ git status --short
 M bread.txt
```

It came along. An edit that is not committed belongs to no branch. It is in the working directory, and there is only one. `M bread.txt` in the output of `git switch` says exactly this, but it is easy to overlook. This is useful if you started on the wrong branch, since you can switch and commit in the right place. It is a trap if you expected to find `try-1` clean.

If the target branch has another version of the edited file, Git would have to overwrite your edit, and then it refuses to switch. You can commit first, [stash](https://github.com/djeada/Git-Notes/blob/main/notes/07_stashing_files.md) the change, or use a second working directory with `git worktree`.

### "`git revert <commit>` takes me back to that commit"

The name suggests it, and in some other systems it does something like that. Here are three commits, each of which adds one file. We revert the middle one:

```console
$ cd ~/undo
$ git log --oneline
1f68d68 Add cake
dc444e8 Add soup
bc3b4c5 Add bread
$ git revert --no-edit HEAD~1
[main 8863722] Revert "Add soup"
 Date: Tue Mar 3 07:40:00 2026 +0000
 1 file changed, 1 deletion(-)
 delete mode 100644 soup.txt
$ ls
bread.txt
cake.txt
```

If `revert` went back to "Add soup", there would be bread and soup and no cake. Instead only the soup is missing. `git revert` undoes the changes *of* one commit and leaves alone what came later.

What if you do want the whole project as it was at an earlier commit, without rewriting history? Take all files from there and commit the result. `HEAD~3` is now the very first commit, with the bread only:

```console
$ git restore --source=HEAD~3 --staged --worktree .
$ git commit -qm "Go back to bread only"
$ ls
bread.txt
$ git log --oneline
13c7956 Go back to bread only
8863722 Revert "Add soup"
1f68d68 Add cake
dc444e8 Add soup
bc3b4c5 Add bread
```

The history has become longer, not shorter. If it should become shorter, because nobody else has these commits yet, the command is `git reset`. [Making Changes](https://github.com/djeada/Git-Notes/blob/main/notes/03_making_changes.md#undoing-first-ask-how-far-it-went) has a table with the choice.

### "`origin/main` is what is on the server"

Bob and we both have a clone. Bob pushes a commit, and then we ask Git about the state of things:

```console
$ cd ~/bob
$ echo "salad" > salad.txt
$ git add . && git commit -qm "Add salad"
$ git push -q
$ cd ~/mine
$ git status
On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean
```

"Up to date", although the server has a commit that we do not have. Git did not lie. It compared with `origin/main`, and that is a note in our own repository about where the server's branch was when we last looked. `git status` never uses the network. `git fetch` does, and it updates the note:

```console
$ git fetch -q
$ git status
On branch main
Your branch is behind 'origin/main' by 1 commit, and can be fast-forwarded.
  (use "git pull" to update your local branch)

nothing to commit, working tree clean
$ ls
bread.txt
cake.txt
soup.txt
```

Now Git knows about the salad. Our files are still the same, since `git fetch` changes neither our branch nor the working directory. `git merge origin/main` would, and `git pull` is both in one step.

![Three stages with server and clone: after Bob's push the clone still shows the old position, after the fetch origin/main has moved, after the merge main too](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/confusion_origin_main.svg)

[Synchronization](https://github.com/djeada/Git-Notes/blob/main/notes/09_synchronization.md) is about this exchange.

### "No conflict means the merge is right"

A shop stores its VAT rate in `rate.txt`, as `19`, in percent. On the branch `receipt`, someone writes a script that prints the tax for a sale of 10 euros. At the same time someone on `main` decides to store the rate as `0.19` and adapts `total.sh`. Both are correct:

```console
$ cd ~/shop
$ sh total.sh
total 11.90
$ git switch -q receipt
$ sh total.sh && sh receipt.sh
total 11.90
VAT 1.90
$ git switch -q main
```

Now the merge:

```console
$ git merge -q -m "Merge receipt" receipt
$ sh total.sh && sh receipt.sh
total 11.90
VAT 0.02
$ git status
On branch main
nothing to commit, working tree clean
```

No conflict, a clean state, and a tax of 2 cents instead of 1.90. The new script divides by 100, and that is no longer right. Git reports a conflict when both sides changed the same or adjacent lines. Here they changed different files. That the files depend on each other is knowledge about their meaning, and Git does not have it.

So the tests have to run on the *result* of the merge, even if they passed on both branches. The reverse also holds. A conflict does not mean that something is wrong, only that two changes are too close together for Git to decide.

### "In a conflict, `ours` is my version"

On `topic` we reduced the salt from 5 g to 3 g. On `main` somebody raised it to 8 g. We merge `main` into our branch:

```console
$ cd ~/salt
$ git merge main
Auto-merging soup.txt
CONFLICT (content): Merge conflict in soup.txt
Automatic merge failed; fix conflicts and then commit the result.
$ git status --short
UU soup.txt
$ cat soup.txt
<<<<<<< HEAD
salt: 3 g
=======
salt: 8 g
>>>>>>> main
```

`UU` says that both sides modified the file. Between `<<<<<<< HEAD` and `=======` is the version of the branch we are on, our 3 g. Below, up to `>>>>>>> main`, is what comes in. To resolve it you edit the file until it says what it should, remove the three marker lines, run `git add` and commit. If you want one side as it is, `git checkout --ours soup.txt` takes the upper version and `--theirs` the lower.

We stop here and do the same with a rebase, as `git pull --rebase` would:

```console
$ git merge --abort
$ git rebase main 2>&1 | grep CONFLICT
CONFLICT (content): Merge conflict in soup.txt
$ cat soup.txt
<<<<<<< HEAD
salt: 8 g
=======
salt: 3 g
>>>>>>> cf04be4 (Less salt)
```

The sides are exchanged. Our 3 g are now below, and `--ours` would give us the 8 g of `main`. The reason is the way a rebase works. It first goes to `main` and then applies your commits there one after the other. `HEAD` is at `main`, and your own commit is the one that comes in.

![In a merge HEAD is on topic, so ours is your commit. In a rebase HEAD is on main, so ours is the commit of the others](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/confusion_ours_theirs.svg)

You need not memorize it. `ours` is always the side of `HEAD`, and the line `>>>>>>>` names the commit that comes in. Read that line before you throw one version away.

```console
$ git rebase --abort
```

### "The author of a commit wrote it"

The name in a commit is whatever was in the settings, and nobody checks it. The date is not checked either:

```console
$ cd ~/recipes
$ git restore bread.txt
$ git commit -q --allow-empty --author="Grace <grace@example.com>" --date="2001-01-01 12:00 +0000" -m "Add yeast"
$ git log -1 --format="author:    %an, %as%ncommitter: %cn, %cs"
author:    Grace, 2001-01-01
committer: Ada, 2026-03-03
```

Git keeps two pairs. The *author* wrote the change, and the *committer* put it into this repository. They differ legitimately after a rebase, a cherry-pick, or when a maintainer applies a patch from a mail. But both are only claims. This also means that the dates in a history need not be in order. After a rebase, old dates sit on new commits.

On a server, access rights decide who may push, and a signature proves who made a commit. `git commit -S` creates one with a GPG key, or since Git 2.34 with an SSH key, and `git verify-commit` checks it. The "Verified" label on GitHub is the result of such a check.

### Git and GitHub

The last confusion needs no experiment, only a list of names. Git is the program on your machine. GitHub, GitLab and Bitbucket are websites that host repositories, and they added ideas of their own, which Git does not know:

- A *pull request* (GitLab says *merge request*) asks the owners of a project to merge your branch, with a page for the discussion. The merge at the end is an ordinary `git merge`, or a squash or rebase. It has little to do with `git pull`. The name is seen from the other side: "please pull this from me".
- A *fork* is a clone on the server, under your account. You need one if you may not push to the original. [Branching Strategies](https://github.com/djeada/Git-Notes/blob/main/notes/14_branching_strategies.md) describes working with forks.
- *Issues*, reviews and protected branches belong to the website too. None of them comes along with `git clone`.

Graphical programs such as GitHub Desktop, GitKraken, Sourcetree, lazygit or the Git view in VS Code work on the same `.git` directory as the command line, and you can mix them freely. They are very good at showing the commit graph and at staging single lines. Their buttons often run several commands under one name, though. "Sync", for example, is a pull followed by a push. When a button did something unexpected, `git status` and `git reflog` tell you what it was.

### Questions

**1.** You edited three files on `main` before you noticed that you should be on `feature`, which does not exist yet. What do you do?

<details>
<summary>Answer</summary>

`git switch -c feature` and commit there. The edits belong to no branch and come along. `main` stays as it was.

</details>

**2.** `git status` says "Your branch is ahead of 'origin/main' by 1 commit", which should be a simple push. Yet `git push` is rejected. How can that be?

<details>
<summary>Answer</summary>

Somebody else pushed since your last fetch. `git status` compares with the old position of `origin/main`, the server with the real one. After `git fetch`, the status says that the two have diverged.

</details>

**3.** During `git pull --rebase` there is a conflict, and you know that your own version is right. `--ours` or `--theirs`?

<details>
<summary>Answer</summary>

`git checkout --theirs <file>`. In a rebase `HEAD` is on the server's commits, and yours are the ones that come in. Then `git add <file>` and `git rebase --continue`.

</details>

**4.** Both branches passed all tests, and the merge had no conflicts. A colleague wants to skip the tests on `main` to save time. What do you answer?

<details>
<summary>Answer</summary>

The merged state is new. Nobody has ever run it. One branch may have changed something that the other relies on, as with the VAT rate. Only if `main` did not move since the branch started is the merged state the same as the tested one.

</details>
