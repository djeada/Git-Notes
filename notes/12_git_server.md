## Git Server

What do you need to share a repository with three colleagues? Not GitHub, and not even a program called "Git server". You need a folder on a machine that all of you can reach over SSH, and Git installed there. When you push, your Git logs in over SSH, starts a second Git at the other end and talks to it. When the push is done, both programs end. Nothing keeps running in between except the SSH service.

So setting up a server means deciding four things: how the repository is created, who may log in, which pushes are accepted, and what is saved when the disk dies. Everything that concerns Git itself can be tried on one machine. In this note the server's repositories are in `/home/ada/srv`, and those commands were run. The parts about SSH, users and web servers are described but were not run here; they are marked by blocks without a `$`.

### Why the repository is bare

An ordinary repository has a checked-out branch and files that belong to it. Suppose we push into one.

```console
$ git clone -q ~/site ~/colleague
$ cd ~/colleague
$ git commit -q --allow-empty -m "Try a push"
$ git push
remote: error: refusing to update checked out branch: refs/heads/main
...
To /home/ada/site
 ! [remote rejected] main -> main (branch is currently checked out)
error: failed to push some refs to '/home/ada/site'
```

Git refuses. A push moves the branch and does not touch the files. Whoever works in that folder would suddenly see all of the pushed changes undone by his own old files, and might commit that.

A shared repository therefore has no working files at all. It is *bare*: only the content of what is otherwise `.git`. By custom its name ends in `.git`.

```console
$ cd ~/site
$ git init --bare --initial-branch=main ~/srv/site.git
Initialized empty Git repository in /home/ada/srv/site.git/
$ ls ~/srv/site.git
HEAD
...
hooks
...
objects
refs
$ git remote add origin ~/srv/site.git
$ git push -u origin main
To /home/ada/srv/site.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
```

`objects` holds the data, `refs` the branches and tags, `HEAD` the default branch, and `hooks` the scripts we come to below. What the first two look like inside is told in [Git Internals](https://github.com/djeada/Git-Notes/blob/main/notes/17_git_internals.md).

The option `--initial-branch` avoids a common puzzle. Without it the server's `HEAD` follows the configuration of the user who creates the repository, and that may be `master`. Then people push `main`, `HEAD` names a branch that does not exist, and a clone comes out with no files:

```console
$ git init -q --bare --initial-branch=master ~/srv/wrong.git
$ git push -q ~/srv/wrong.git main
$ git clone ~/srv/wrong.git ~/no-files
Cloning into '/home/ada/no-files'...
done.
warning: remote HEAD refers to nonexistent ref, unable to checkout
$ git -C ~/srv/wrong.git symbolic-ref HEAD refs/heads/main
$ git clone -q ~/srv/wrong.git ~/with-files
$ ls ~/with-files
index.html
```

The fourth command is the repair, and it works for a repository in use too.

### Who may log in

The usual arrangement has one system user called `git`, who owns all repositories. Every developer logs in as this user, each with his own SSH key. On Debian or Ubuntu:

```bash
sudo apt install git openssh-server
sudo adduser --disabled-password --gecos "" git
sudo install -d -o git -g git -m 750 /srv/git
sudo -u git git init --bare --initial-branch=main /srv/git/site.git

sudo install -d -o git -g git -m 700 /home/git/.ssh
# one line for each developer, copied from the .pub file of the key
echo "restrict ssh-ed25519 AAAA...REPLACE-ME ben@laptop" | sudo tee -a /home/git/.ssh/authorized_keys
sudo chown git:git /home/git/.ssh/authorized_keys
sudo chmod 600 /home/git/.ssh/authorized_keys

command -v git-shell | sudo tee -a /etc/shells
sudo chsh -s "$(command -v git-shell)" git
```

Because the `git` user creates the repositories himself, all files belong to him from the start. Most "permission denied" and "dubious ownership" errors come from repositories that root has created. The word `restrict` switches off port forwarding and terminals for this key, which a push does not need.

The developers use one of these addresses. Both mean the same:

```bash
git clone git@yourserver:/srv/git/site.git
git clone ssh://git@yourserver/srv/git/site.git
```

Mind the slash after the colon. `git@yourserver:site.git` is a path relative to the home directory of `git`.

What does Git do with such an address? We can see it without a server, by giving Git a stand-in for `ssh` that prints its arguments:

```console
$ printf '#!/bin/sh\necho "ssh $@" >&2\n' > ~/show-ssh && chmod +x ~/show-ssh
$ export GIT_SSH=~/show-ssh GIT_SSH_VARIANT=simple
$ git ls-remote git@yourserver:/srv/git/site.git 2>&1 | head -1
ssh git@yourserver git-upload-pack '/srv/git/site.git'
$ git push git@yourserver:/srv/git/site.git main 2>&1 | head -1
ssh git@yourserver git-receive-pack '/srv/git/site.git'
$ unset GIT_SSH GIT_SSH_VARIANT
```

So reading starts `git-upload-pack` on the server, and pushing starts `git-receive-pack`, named from the server's point of view. The login shell `git-shell` permits these commands (and `git-upload-archive`), and nothing else. This can be tried without a login:

```console
$ git shell -c "ls -la"
fatal: unrecognized command 'ls -la'
```

![Laptop, SSH, git-shell, receive-pack and the bare repository with its hooks](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/server_layout.svg)

If a connection fails, find out at which station. `Permission denied (publickey)` comes from SSH: the key is not in `authorized_keys`, or that file is writable by others. `ssh -v git@yourserver` shows which keys are offered. `does not appear to be a git repository` means that the login worked and the path is wrong. With `git-shell` in place, `ssh git@yourserver` answers that interactive shell is not enabled, and this is a sign of success.

This arrangement has a limit. All keys lead to the same user, so everyone can read and write every repository, and in the server's eyes everyone is `git`. The author's name in a commit proves nothing, since anyone can set `user.name` to anything. If you need rights per person or per repository, use a layer above plain Git; more on this at the end.

### Which pushes are accepted

By default a bare repository takes any push, also a forced one, and it deletes any branch but its default branch when asked to. Two settings end that:

```console
$ git -C ~/srv/site.git config receive.denyNonFastForwards true
$ git -C ~/srv/site.git config receive.denyDeletes true
$ git commit -q --amend -m "Add start page"
$ git push --force
remote: error: denying non-fast-forward refs/heads/main (you should pull first)
To /home/ada/srv/site.git
 ! [remote rejected] main -> main (non-fast-forward)
error: failed to push some refs to '/home/ada/srv/site.git'
$ git reset -q --hard origin/main
```

The server says no even to `--force`. This holds for all branches, though, and people may well want to [rewrite their own](https://github.com/djeada/Git-Notes/blob/main/notes/09_synchronization.md). Finer rules are the work of *hooks*: programs in the folder `hooks` which Git starts at fixed moments of a push.

![The order of the server's hooks during a push, and what each of them can refuse](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/server_hooks.svg)

`pre-receive` runs once and gets one line for each pushed branch or tag on its standard input: old hash, new hash, name. If it fails, nothing of the push is accepted. `update` runs once for each ref, with name, old and new hash as arguments, and can refuse a single one. `post-receive` gets the same input as `pre-receive`, but when all is done. It cannot refuse any more, and serves for deployment and messages.

We undo the settings and write a hook that protects only `main`:

```console
$ git -C ~/srv/site.git config --unset receive.denyNonFastForwards
$ git -C ~/srv/site.git config --unset receive.denyDeletes
$ cat > ~/srv/site.git/hooks/update <<'HOOK'
> #!/bin/sh
> # arguments: name of the ref, old hash, new hash
> [ "$1" = refs/heads/main ] || exit 0
> case "$2" in *[!0]*) ;; *) exit 0 ;; esac    # main is being created
> if ! git merge-base --is-ancestor "$2" "$3"; then
>     echo "main must not be rewritten or deleted"
>     exit 1
> fi
> HOOK
$ chmod +x ~/srv/site.git/hooks/update
```

Git passes a hash of zeros for a ref that does not exist yet, or that is to be deleted. Deleting `main` is no concern of this hook if `main` is the server's default branch: Git refuses that by itself. (The hook would refuse it too, as zeros are not a commit.) Now one push with two refs, a rewritten `main` and a new branch:

```console
$ git switch -qc news
$ git commit -q --allow-empty -m "Add news"
$ git switch -q main
$ git commit -q --amend -m "Add start page"
$ git push --force origin main news
remote: main must not be rewritten or deleted
remote: error: hook declined to update refs/heads/main
To /home/ada/srv/site.git
 * [new branch]      news -> news
 ! [remote rejected] main -> main (hook declined)
error: failed to push some refs to '/home/ada/srv/site.git'
$ git reset -q --hard origin/main
```

`news` has been created and `main` was refused. The line with `remote:` is what the hook printed. With `git push --atomic` the refusal of one ref would stop the others too.

A hook runs only if it is executable. If the bit is missing, for instance after a well-meant `chmod 644` over all files, the push succeeds and the rule is silently gone. That is worth a test after every change of permissions.

### Deploying on a push

For a small website the server can put the new version in place itself. This is the job of `post-receive`:

```console
$ mkdir ~/www
$ cat > ~/srv/site.git/hooks/post-receive <<'HOOK'
> #!/bin/sh
> while read old new ref; do
>     if [ "$ref" = refs/heads/main ]; then
>         git --work-tree="$HOME/www" checkout -q -f main &&
>             echo "deployed $(git rev-parse --short "$new")"
>     fi
> done
> HOOK
$ chmod +x ~/srv/site.git/hooks/post-receive
$ echo "<p>Open from 7 to 13</p>" >> index.html
$ git commit -qam "Add opening hours"
$ git push origin news main
remote: deployed c193587
To /home/ada/srv/site.git
   404afb9..c193587  main -> main
$ cat ~/www/index.html
<h1>Bakery</h1>
<p>Open from 7 to 13</p>
```

The loop matters. A push can bring several refs, one line each. A hook that reads only the first line works in every test with a single branch, and misses `main` on the day somebody pushes two.

Files that Git has written and that are no longer in the commit are removed on the next checkout. Files that something else put there remain. If the deployment fails, the push has succeeded all the same, so the message is the only sign. For anything with a build, tests or more than one machine, let the hook only start the job, or use a CI service.

### Backup

A second repository is easily kept up to date:

```console
$ git clone -q --mirror ~/srv/site.git ~/backup.git
$ git push -q origin --delete news
$ git -C ~/backup.git remote update --prune
From /home/ada/srv/site
 - [deleted]         (none)     -> news
$ git -C ~/backup.git branch
* main
```

The mirror has all branches and tags, and this shows its weakness as well: it follows. A branch deleted or overwritten by mistake is deleted or overwritten in the mirror at the next update. `git push --mirror` from the server to another host has the same effect in the other direction, for it deletes whatever the server does not have. A mirror helps against a broken disk, not against a mistake.

Against mistakes you need older states. A dated [bundle](https://github.com/djeada/Git-Notes/blob/main/notes/11_archive.md) for each night does that, or snapshots by your backup program. A plain `rsync` or `tar` of a repository that is in use can catch it in the middle of a push, with a branch whose objects were not copied yet. So make a snapshot of the file system, or let Git make the copy. Neither mirrors nor bundles contain the hooks and the `config` of the server; save them separately.

It also helps to switch on the reflog, which bare repositories do not have by default. Then an overwritten branch can be found on the server itself.

```console
$ git -C ~/srv/site.git config core.logAllRefUpdates true
$ git commit -q --allow-empty -m "Test the reflog"
$ git push -q
remote: deployed 1097a0b
$ git -C ~/srv/site.git reflog show main
1097a0b main@{0}: push
```

Last, restore a backup now and then: clone from it and run `git fsck` in the clone.

### Reading without an account

Git can serve repositories in two more ways. `git daemon` offers them under `git://` addresses. It has no login and no encryption, so it is only for reading public code in a network you trust, and it exports only repositories which contain a file `git-daemon-export-ok`. Pushing is off unless you enable it, which you should not.

`git http-backend` is a CGI program that a web server such as nginx or Apache calls. With HTTPS in front it is the normal way for anonymous reading and for logins with a password. By default it accepts a push only when the web server has identified the user, and answers 403 otherwise. `GIT_HTTP_EXPORT_ALL` permits reading all repositories; it does not permit writing.

If you want to look at the history in a browser, `cgit` and `gitweb` show repositories read-only and need no database. Their setup depends on the web server and the distribution, so follow the package's own documentation. The web server's user must be able to read the repositories and should not be able to write them. A common mistake is to publish `/srv/git` as a whole and with it a repository that was meant to be private.

### When this is enough

For one person, or a few who trust each other, a bare repository over SSH is a very good server. It needs hardly any memory, it is updated by the package manager, and there is little in it to attack or to break.

It has no pull requests, no issues, no rights per person and no CI. You notice the need for these when reviews happen by e-mail, or when somebody joins who should see only one repository. For rights alone there is Gitolite, which also works over one SSH user. For the rest there are self-hosted platforms such as Forgejo, Gitea or GitLab. They store bare repositories underneath too, so moving there later is one `git push --mirror`. In exchange you maintain a web application with a database, and its security updates cannot wait. If nobody in the team wants that duty, a hosted service is the more honest choice.

### Questions

**1.** Somebody ran `git init` instead of `git init --bare` on the server. Cloning works. When does the mistake appear, and what is the cleanest repair?

<details>
<summary>Answer</summary>

At the first push to the branch that is checked out there: `branch is currently checked out`. Pushes to other branches work. The cleanest repair is `git clone --mirror old new.git` on the server and using the new repository, after copying hooks and settings that you need.

</details>

**2.** You want to reject commits that contain files over 50 MB, and to send a chat message for every accepted push. Which hooks?

<details>
<summary>Answer</summary>

`pre-receive` (or `update`, if one bad branch should not stop the others) for the size, because the decision must come before the refs move. `post-receive` for the message, because only then is it certain that the push was accepted.

</details>

**3.** A colleague leaves. What do you do on a server with one `git` user, and what would you have to do if everybody used the same password?

<details>
<summary>Answer</summary>

Delete the line with his key from `authorized_keys`; nobody else notices anything. With a shared password you would have to change it and tell everyone. This is why each person, and each machine, gets a key of its own.

</details>

**4.** The backup is a mirror that is updated every ten minutes. On Friday evening someone force-pushes an empty `main`. On Monday you notice. Where can the old commits still be?

<details>
<summary>Answer</summary>

Not on `main` in the mirror, which followed within ten minutes. The commit objects are probably still in both repositories, since Git deletes unreachable objects only after a grace period of two weeks by default; `git fsck --lost-found` finds them. The easier places are any developer's clone, the server's reflog if it was switched on, and dated bundles.

</details>
