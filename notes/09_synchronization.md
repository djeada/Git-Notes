## Syncing with a Remote Repository

Ada and Ben keep their recipes in one Git repository. Ben has just pushed a new recipe. Ada, at her own desk, runs `git status`, and Git tells her that she is up to date. Why does Git say something that is not true?

Because it did not ask the server. Your clone is a complete repository of its own, and it has no standing connection to any other. What it has is a note of where the server's branches were when the two last spoke. `git fetch` renews this note. `git merge` or `git rebase` connects it with your own work, and `git push` asks the server to accept that work. Most trouble with remotes comes from taking the note for the server itself.

(The server in this text is a bare repository in a folder, `/home/ada/server.git`, so that all commands really run. With a URL such as `git@github.com:team/recipes.git` they are the same. Ben is a second clone in the folder `ben`, with his own name in its configuration.)

### What a clone knows about its origin

```console
$ git clone ~/server.git recipes
Cloning into 'recipes'...
done.
$ cd recipes
$ git remote -v
origin	/home/ada/server.git (fetch)
origin	/home/ada/server.git (push)
$ git branch -a -vv
* main                e428102 [origin/main] Add yeast
  remotes/origin/HEAD -> origin/main
  remotes/origin/main e428102 Add yeast
```

A *remote* is a short name for the address of another repository, and `git clone` calls the first one `origin`. Nothing else is special about that name.

The branch list shows two kinds of branches. `main` is Ada's own. `remotes/origin/main`, usually written `origin/main`, is a *remote-tracking branch*: the note of where `main` was on the server. You do not commit on it. If you check it out, you get a [detached HEAD](https://github.com/djeada/Git-Notes/blob/main/notes/05_head.md), and only fetching and pushing move it.

The `[origin/main]` behind `main` says that the two belong together: `origin/main` is the *upstream* of `main`. This is why a bare `git pull` or `git push` knows what to do. Git keeps the connection in a plain file:

```console
$ cat .git/config
[core]
	repositoryformatversion = 0
	filemode = true
	bare = false
	logallrefupdates = true
[remote "origin"]
	url = /home/ada/server.git
	fetch = +refs/heads/*:refs/remotes/origin/*
[branch "main"]
	remote = origin
	merge = refs/heads/main
```

The line that begins with `fetch` is the rule for the copies. Every branch under `refs/heads/` on the server is written to `refs/remotes/origin/` here.

### Fetch: look before you merge

Now Ben adds a recipe and pushes it. Then we go back to Ada.

```console
$ cd ~/ben
$ echo "leeks, potatoes" > soup.txt
$ git add soup.txt
$ git commit -qm "Add soup"
$ git push -q
$ cd ~/recipes
$ git status
On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean
```

This is the false answer from the beginning. It is a correct comparison of `main` with an old note. We renew the note:

```console
$ git fetch
From /home/ada/server
   e428102..c0a69be  main       -> origin/main
$ git status -sb
## main...origin/main [behind 1]
$ ls
bread.txt
```

The fetch brought Ben's commit and moved `origin/main`. Ada's branch, her index and her files are as before, and there is no `soup.txt` yet. So a fetch is safe at any moment, even in the middle of work. `behind 1` counts the commits that `origin/main` has and `main` does not. We can read them before we accept them:

```console
$ git log --oneline main..origin/main
c0a69be Add soup
$ git diff --stat main...origin/main
 soup.txt | 1 +
 1 file changed, 1 insertion(+)
$ git merge --ff-only origin/main
Updating e428102..c0a69be
Fast-forward
 soup.txt | 1 +
 1 file changed, 1 insertion(+)
 create mode 100644 soup.txt
```

Ada had made no commit of her own, so Git only had to move `main` forward to the same commit. This is a *fast-forward*.

![Server and clone in three moments: after Ben's push, after git fetch, after git merge](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/sync_fetch_then_merge.svg)

`git pull` does both steps at once: it fetches and then integrates the upstream into the current branch. That is comfortable when you know what is coming. When you do not, fetch and look first.

### When both sides have moved

A day later both commit, and Ben pushes first.

```console
$ cd ~/ben
$ echo "simmer 20 min" >> soup.txt
$ git commit -qam "Add soup time"
$ git push -q
$ cd ~/recipes
$ echo "bake 40 min" >> bread.txt
$ git commit -qam "Add baking time"
$ git push
To /home/ada/server.git
 ! [rejected]        main -> main (fetch first)
error: failed to push some refs to '/home/ada/server.git'
hint: Updates were rejected because the remote contains work that you do not
hint: have locally. This is usually caused by another repository pushing to
...
```

Without force, a push is accepted only if the server's branch can be fast-forwarded, that is, if the new commit has the old one among its ancestors. Ada's commit does not contain Ben's. If the server took it, his work would drop out of `main`. The message *fetch first* names the cure.

```console
$ git pull
From /home/ada/server
   c0a69be..8b760b8  main       -> origin/main
hint: You have divergent branches and need to specify how to reconcile them.
...
fatal: Need to specify how to reconcile divergent branches.
```

The fetch has worked, but the second step was refused. The branches have *diverged*: each has a commit that the other lacks. There are two ways to bring them together, and since version 2.33 Git will not choose for you.

A merge (`git pull --no-rebase`) keeps both lines and joins them with a merge commit. A rebase (`git pull --rebase`) takes your unpushed commits off, moves your branch to `origin/main` and applies them again on top. The files at the end are the same. The history is not. In the picture, S is Ben's commit and T is Ada's.

![Diverged branches, and the graph after a merge and after a rebase](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/sync_merge_or_rebase.svg)

```console
$ git pull --rebase
...
Successfully rebased and updated refs/heads/main.
$ git status -sb
## main...origin/main [ahead 1]
$ git log --oneline --graph
* 2989e66 Add baking time
* 8b760b8 Add soup time
* c0a69be Add soup
* e428102 Add yeast
* a4c0da3 Add bread
$ git push
To /home/ada/server.git
   8b760b8..2989e66  main -> main
```

Ada's commit has a new hash, because it has a new parent. That is harmless here, as nobody else had seen the old one. She is no longer behind, only ahead by one, and the push is a fast-forward.

For a commit or two on a shared branch the rebase is the better habit. A merge commit that says only "Ada pulled on Tuesday" helps no later reader. A merge is right when the commits have already been pushed somewhere, or when the joining itself deserves a place in the history, as at the end of a feature branch. You can settle the question once:

```console
$ git config --global pull.rebase true
```

The careful alternative is `pull.ff only`. Then `git pull` works when a fast-forward is possible and stops otherwise, and you decide each time.

### A conflict while pulling

Git can combine changes in different places. When both sides changed the same lines, it stops and asks. Ada and Ben both correct the baking time:

```console
$ cd ~/ben
$ git pull -q
$ sed -i 's/40 min/35 min/' bread.txt
$ git commit -qam "Bake shorter"
$ git push -q
$ cd ~/recipes
$ sed -i 's/40 min/50 min/' bread.txt
$ git commit -qam "Bake longer"
$ git pull
From /home/ada/server
   2989e66..4e11dc3  main       -> origin/main
Rebasing (1/1)
Auto-merging bread.txt
CONFLICT (content): Merge conflict in bread.txt
error: could not apply c469328... Bake longer
...
$ cat bread.txt
flour, water, salt
yeast
<<<<<<< HEAD
bake 35 min
=======
bake 50 min
>>>>>>> c469328 (Bake longer)
```

The part above `=======` is one version, the part below it the other. Look at the names on the markers. This is a rebase, so Git stands on Ben's commit and applies Ada's to it. `HEAD` is therefore *Ben's* version, and Ada's own is the lower one. After a merge it would be the other way round. The words "ours" and "theirs" are exchanged in the same way, so during a rebase `git checkout --ours` takes the other person's file.

Edit the file until it says what you mean, stage it and go on. Ada asks Ben, and they agree on 45 minutes.

```console
$ sed -i -e '/^[<=>]\{7\}/d' -e '/35 min/d' -e 's/50 min/45 min/' bread.txt
$ cat bread.txt
flour, water, salt
yeast
bake 45 min
$ git add bread.txt
$ git rebase --continue
[detached HEAD 7b55645] Bake longer
...
Successfully rebased and updated refs/heads/main.
$ git push -q
```

After a merge the last step would be `git commit` instead. `git rebase --abort` or `git merge --abort` takes you back to the state before the pull. If you prefer to see the versions side by side, `git mergetool` opens each conflicted file in a program of your choice (`git mergetool --tool-help` lists them, `git config --global merge.tool meld` selects one). It leaves backup files ending in `.orig`, unless `mergetool.keepBackup` is `false`.

Git compares lines and not meanings. If Ben renames a file and Ada mentions its old name in another file, there is no conflict, and the result is still wrong. A pull that goes through without a message is no reason to skip the tests.

### Publishing a branch

A new branch exists only in your repository, and it has no upstream.

```console
$ git switch -c cake
Switched to a new branch 'cake'
$ echo "eggs, sugar, flour" > cake.txt
$ git add cake.txt
$ git commit -qm "Add cake"
$ git push
fatal: The current branch cake has no upstream branch.
To push the current branch and set the remote as upstream, use

    git push --set-upstream origin cake

To have this happen automatically for branches without a tracking
upstream, see 'push.autoSetupRemote' in 'git help config'.
$ git push -u origin cake
To /home/ada/server.git
 * [new branch]      cake -> cake
branch 'cake' set up to track 'origin/cake'.
$ git branch -vv
* cake a8f4524 [origin/cake] Add cake
  main 7b55645 [origin/main] Bake longer
```

`-u` creates the branch on the server and also records it as the upstream. From now on `git push` is enough. If you want this always, set `push.autoSetupRemote` to `true` (Git 2.37 or newer).

When the work is merged, the branch is deleted on the server, by a button on GitHub or with `git push origin --delete cake`. Suppose that Ben does it. Your note about the branch does not go away by itself; `--prune` removes notes about branches that no longer exist.

```console
$ git -C ~/ben push -q origin --delete cake
$ git fetch --prune
From /home/ada/server
 - [deleted]         (none)     -> origin/cake
$ git branch -vv
* cake a8f4524 [origin/cake: gone] Add cake
  main 7b55645 [origin/main] Bake longer
```

Ada's local `cake` is still there, marked `gone`. Git does not delete your own branches for you. When you are sure that you do not need it, use `git branch -d`, or `-D` if it was never merged. `git config --global fetch.prune true` makes every fetch prune.

### Replacing what you have pushed

Ada wants another title for the commit on `cake`, which she pushes again first. `git commit --amend` does not change a commit but makes a new one [in its place](https://github.com/djeada/Git-Notes/blob/main/notes/10_squashing_commits.md).

```console
$ git push -q -u origin cake
$ git commit -q --amend -m "Add sponge cake"
$ git push
To /home/ada/server.git
 ! [rejected]        cake -> cake (non-fast-forward)
error: failed to push some refs to '/home/ada/server.git'
hint: Updates were rejected because the tip of your current branch is behind
hint: its remote counterpart. If you want to integrate the remote changes,
hint: use 'git pull' before pushing again.
...
```

Again the server's commit is not an ancestor of ours. But pulling, as the hint proposes, would be wrong here, because it would bring back the commit we have just replaced. We want the server to give up its version, and this needs force.

`git push --force` says: set the branch to my commit, whatever is there now. If Ben has pushed in the meantime, his commit is gone from the branch. `--force-with-lease` adds a condition: only if the server's branch is still where my `origin/cake` says. Let Ben be quicker:

```console
$ cd ~/ben
$ git fetch -q
$ git switch -q cake
$ echo "bake 30 min" >> cake.txt
$ git commit -qam "Add cake time"
$ git push -q
$ cd ~/recipes
$ git push --force-with-lease
To /home/ada/server.git
 ! [rejected]        cake -> cake (stale info)
error: failed to push some refs to '/home/ada/server.git'
```

*Stale info* means that the note was out of date, so the push was refused and Ben's commit is safe.

In the picture, K is "Add cake", K' is Ada's replacement for it, and R is Ben's commit.

![The same push with --force, which loses Ben's commit, and with --force-with-lease, which is rejected](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/sync_force_with_lease.svg)

The protection is only as good as the note. After a `git fetch` the note is fresh, and the same command would go through and discard Ben's commit, even if you never looked at it. Many editors fetch in the background. So look before you force:

```console
$ git fetch -q
$ git log --oneline HEAD..origin/cake
a30697c Add cake time
a8f4524 Add cake
```

Two commits are on the server and not in Ada's branch. "Add cake" is the one she replaced on purpose. "Add cake time" she must keep, so she takes it over:

```console
$ git cherry-pick origin/cake
[cake 12aecc4] Add cake time
 Author: Ben <ben@example.com>
 Date: Mon Mar 2 18:10:00 2026 +0000
 1 file changed, 1 insertion(+)
$ git push --force-with-lease
To /home/ada/server.git
 + a30697c...12aecc4 cake -> cake (forced update)
```

You can also name the commit you expect, `--force-with-lease=cake:<hash>`, and then no background fetch can spoil the check. `--force-if-includes` (Git 2.30 or newer), given together with the lease, refuses if you fetched commits but never integrated them.

What does Ben see now? He still has the old commits, so his branch and `origin/cake` have diverged:

```console
$ cd ~/ben
$ git fetch
From /home/ada/server
 + a30697c...12aecc4 cake       -> origin/cake  (forced update)
$ git status -sb
## cake...origin/cake [ahead 2, behind 2]
```

If he merges, both versions of the same work end up in the history. If he has nothing of his own, `git reset --hard origin/cake` puts his branch where the server's is, and throws away any uncommitted changes in tracked files. This is the price of rewriting a branch that others use, and the reason to do it only on branches that are yours, or after telling them.

If a forced push did destroy something, the lost commit is usually still in someone's clone. `git reflog show origin/cake` lists where the note pointed before. The server itself is little help, because a bare repository keeps no reflog unless it is told to. [Dangerous Commands](https://github.com/djeada/Git-Notes/blob/main/notes/16_dangerous_commands.md) goes on from there.

### Two remotes: working with a fork

If you may not push to a project, you push to your own copy of it, a *fork*, and ask the project to take your changes from there. A fork is an ordinary repository, and nothing keeps it up to date by itself. Your clone then talks to two servers: `origin`, your fork, and by custom `upstream`, the original project. (This is a name for a remote and has little to do with the upstream of a branch above.)

```console
$ cd ~
$ git clone -q --bare server.git fork.git
$ git -C ben switch -q main
$ git -C ben pull -q
$ echo "apples, cinnamon" > ben/pie.txt
$ git -C ben add pie.txt
$ git -C ben commit -qm "Add pie"
$ git -C ben push -q
$ git clone -q fork.git my-fork
$ cd my-fork
$ git remote add upstream ~/server.git
$ git fetch upstream
From /home/ada/server
 * [new branch]      cake       -> upstream/cake
 * [new branch]      main       -> upstream/main
$ git merge --ff-only upstream/main
Updating 7b55645..068bda1
Fast-forward
 pie.txt | 1 +
 1 file changed, 1 insertion(+)
 create mode 100644 pie.txt
$ git push
To /home/ada/fork.git
   7b55645..068bda1  main -> main
```

The new commit came from the project, went through the clone and ended in the fork. While your `main` contains nothing but the project's commits, this is always a fast-forward, which is a good reason to do your own work on other branches. Those you move to the new state with `git rebase upstream/main`. On GitHub the button "Sync fork" does the same for one branch on the server, and your clone then gets it by a normal pull.

### Questions

**1.** `git status` says "Your branch is up to date with 'origin/main'". What do you know about the server?

<details>
<summary>Answer</summary>

Only that your branch equals the server's branch as it was at your last fetch, pull or push. `git status` does not use the network. Run `git fetch` first if you want to know the present state.

</details>

**2.** You run `git fetch origin main` in the middle of an uncommitted change. Which of these can change: your files, your `main`, `origin/main`?

<details>
<summary>Answer</summary>

Only `origin/main` (and `FETCH_HEAD`, where every fetch writes down what it got). Files, index and local branches are never touched by this command.

</details>

**3.** `git push` is rejected twice this week. On Monday a colleague had pushed before you. On Friday you had amended a commit that was already pushed. The reason is the same rule. Why is the cure different?

<details>
<summary>Answer</summary>

Both times the server's commit is not an ancestor of yours, so the push is not a fast-forward. On Monday the server has work you want to keep, so you pull and push again. On Friday it has the old version of your own commit, which you want to be rid of. Pulling would bring it back; `git push --force-with-lease` replaces it.

</details>

**4.** You want to give up your local commits on `main` and have exactly what the server has. Why is `git pull` not enough, and what is?

<details>
<summary>Answer</summary>

A pull combines your commits with the server's; it never drops them. `git fetch` and then `git reset --hard origin/main` moves your branch. It also discards uncommitted changes in tracked files, so commit or stash what you still need. Your old commits remain in the reflog for a while.

</details>
