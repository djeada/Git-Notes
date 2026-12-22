## Creating a Repository

You have a folder with some files and want Git to remember its history. What has to happen? One command, and it creates one directory. There is no server to set up and no account to open.

```console
$ ls -A
.soup.txt.swp
bread.txt
print
soup.txt
$ git status
fatal: not a git repository (or any of the parent directories): .git
$ git init
Initialized empty Git repository in /home/ada/recipes/.git/
$ ls -A
.git
.soup.txt.swp
bread.txt
print
soup.txt
$ git status
On branch main

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	.soup.txt.swp
	bread.txt
	print/
	soup.txt

nothing added to commit but untracked files present (use "git add" to track)
```

(`git init recipes` would create the folder too.) Everything Git knows about this project is in `.git`: the commits, the branches, the settings, the staging area. Your files stay where they were, and none of them is recorded yet. "Untracked" means that Git has seen the file and will leave it alone until you say otherwise.

It also means that you can lose the history by deleting one directory. After `rm -rf .git` the present files are still there, but every commit is gone, and if you never pushed them there is no way back.

What is inside?

```console
$ ls .git
HEAD
...
config
...
objects
...
refs
...
$ cat .git/HEAD
ref: refs/heads/main
$ ls .git/refs/heads
```

`objects` will hold the commits and file contents, `refs` the branches, and `config` the settings of this repository. `HEAD` already names a branch `main`, but the list of branches is empty. A branch is the name of a commit, and there is no commit yet. [Git Internals](https://github.com/djeada/Git-Notes/blob/main/notes/17_git_internals.md) goes through this directory file by file.

### Tell Git who you are

Every commit carries a name and an e-mail address. Set them once for your account, before the first commit, because a commit cannot be changed afterwards, only replaced.

```console
$ git config --global user.name "Ada"
$ git config --global user.email "ada@example.com"
$ git config --global init.defaultBranch main
```

The third line decides how the first branch of new repositories is called. Without it, Git 2.43 says `master`, while GitHub and most teams now use `main`.

The address is not checked, and everybody who can read the repository can read it. GitHub uses it to connect a commit with your account.

Suppose this project needs another address than your private ones. Leave out `--global`, and the setting is written to `.git/config`, for this repository only:

```console
$ git config user.email "ada@cookbook.example"
$ git config user.email
ada@cookbook.example
$ git config --show-scope --show-origin --get-all user.email
global	file:/home/ada/.gitconfig	ada@example.com
local	file:.git/config	ada@cookbook.example
```

Both values exist, and Git read them in this order. The one read last wins. There are three files of this kind:

| Scope | File | Applies to |
| --- | --- | --- |
| `--system` | usually `/etc/gitconfig` | all users of the machine |
| `--global` | `~/.gitconfig` | your account |
| `--local` | `.git/config` | one repository |

![Three layers of settings. For each key the value from the lowest layer that has one is used](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/create_config_scopes.svg)

If a commit ever carries a name you did not expect, `--show-origin` tells you which file it came from. `git config --list` prints everything at once. An option on the command line, as in `git -c user.name=Test commit`, beats all three files.

Two more settings are worth making early. `core.editor` chooses the program that opens for commit messages, for example `nano` or `code --wait`. The `--wait` matters: without it the editor returns at once, and Git finds an empty message. `credential.helper cache` keeps an HTTPS password in memory for 15 minutes, so that you do not type it at every push.

### Decide what stays out

It is tempting to go on with `git add .` now. But look at what would go in:

```console
$ git status --short --untracked-files=all
?? .soup.txt.swp
?? bread.txt
?? print/book.pdf
?? print/logo.svg
?? soup.txt
```

(Without the long option Git would sum up the whole directory as `print/`.) The `.swp` file belongs to the editor, and `print/book.pdf` is generated from the recipes. Such files change constantly, tell the reader nothing and cause conflicts. Passwords and keys must stay out for a stronger reason: once committed and pushed, they are public to everybody with access, and [deleting the file does not help](https://github.com/djeada/Git-Notes/blob/main/notes/03_making_changes.md#a-file-that-should-never-have-been-committed).

A file `.gitignore` lists what Git should not offer you. One pattern per line:

```console
$ cat > .gitignore <<'END'
> # files the editor leaves behind
> *.swp
> # printed book, made from the recipes
> print/
> END
$ git status --short --untracked-files=all
?? .gitignore
?? bread.txt
?? soup.txt
```

The file `.gitignore` itself is meant to be committed, so that everybody who works on the project ignores the same things.

Now a trap. `print/logo.svg` was drawn by hand and should be kept. A line that starts with `!` brings a file back, so this looks right:

```console
$ echo '!print/logo.svg' >> .gitignore
$ git status --short --untracked-files=all
?? .gitignore
?? bread.txt
?? soup.txt
```

Nothing happened. `print/` excludes the *directory*, and Git does not look inside an excluded directory, so it never gets to the exception. The pattern has to exclude the contents instead:

```console
$ sed -i 's|^print/$|print/*|' .gitignore
$ git status --short --untracked-files=all
?? .gitignore
?? bread.txt
?? print/logo.svg
?? soup.txt
```

When you cannot explain why a file is missing, ask. The answer names the file, the line and the pattern:

```console
$ git check-ignore -v print/book.pdf
.gitignore:4:print/*	print/book.pdf
```

The rules for patterns are few:

| Pattern | Matches |
| --- | --- |
| `*.log` | such files in every directory |
| `/TODO` | `TODO` beside the `.gitignore`, but not `src/TODO` |
| `build/` | directories called `build`, at any depth, but no files |
| `src/*.txt` | `src/a.txt`, but not `src/sub/a.txt` |
| `src/**/*.txt` | both |
| `!keep.log` | makes an exception to an earlier line |

A slash at the beginning or in the middle ties the pattern to the directory of the `.gitignore`. Without one it applies at every depth. If several lines match, the last one decides. A `#` starts a comment only at the beginning of a line, so `*.txt # text files` is one strange pattern that matches nothing you have.

Naming an ignored file explicitly does not add it either. Git asks whether you mean it:

```console
$ git add print/book.pdf
The following paths are ignored by one of your .gitignore files:
print/book.pdf
hint: Use -f if you really want to add them.
hint: Turn this message off by running
hint: "git config advice.addIgnoredFile false"
```

For patterns that concern only you, such as those of your own editor, there are two other places. `.git/info/exclude` works for one repository and is never committed. A file named by the setting `core.excludesFile` works for all your repositories.

One limit surprises nearly everybody: `.gitignore` is only about *untracked* files. We come to it after the first commit.

### The first commit

```console
$ git add .
$ git commit -m "Add bread and soup recipes"
[main (root-commit) 73e55b9] Add bread and soup recipes
 4 files changed, 8 insertions(+)
 create mode 100644 .gitignore
 create mode 100644 bread.txt
 create mode 100644 print/logo.svg
 create mode 100644 soup.txt
$ git status
On branch main
nothing to commit, working tree clean
$ ls .git/refs/heads
main
```

It is a `root-commit`, because it has no parent. Now `main` exists too. [Making Changes](https://github.com/djeada/Git-Notes/blob/main/notes/03_making_changes.md) goes on from here.

Git tracks files and not directories. An empty directory is therefore invisible to it:

```console
$ mkdir photos
$ git status --short
```

If a program needs the directory, people put an empty file into it, usually called `.gitkeep`. The name is a habit and means nothing to Git.

Now the limit of `.gitignore`. Suppose we had committed a file with private settings and add it to the list later:

```console
$ echo "printer=office" > settings.env
$ git add settings.env
$ git commit -qm "Add settings"
$ echo "settings.env" >> .gitignore
$ echo "printer=home" > settings.env
$ git status --short
 M .gitignore
 M settings.env
```

Git still reports it, because it is tracked already. It has to be taken out of the staging area first. `--cached` does this and leaves the file on the disk:

```console
$ git rm --cached settings.env
rm 'settings.env'
$ git commit -qam "Stop tracking settings"
$ git status --short
$ cat settings.env
printer=home
```

Two things to know before you do this in a team. When the others pull this commit, Git deletes *their* copy of the file. And the old version is still in the history.

### Cloning a repository that exists

More often the project is already somewhere, and you want a copy. `git clone` takes an address. On GitHub it looks like `https://github.com/<user>/<project>.git`. Here the "server" is another directory on the same machine, which works the same way:

```console
$ cd ~
$ git clone server.git cookbook
Cloning into 'cookbook'...
done.
$ cd cookbook
$ git log --oneline
12de230 Write soup recipe
1048b2f Add soup
35b1b47 Add bread
39e5c1b Add starter
$ ls
soup.txt
```

Without the second argument the new directory is named after the address, minus `.git`. It must not exist yet, or it must be empty:

```console
$ git clone ~/server.git ~/recipes
fatal: destination path '/home/ada/recipes' already exists and is not an empty directory.
```

A clone has all the commits, also those of other branches. But look at the branches themselves:

```console
$ git branch
* main
$ git branch --all
* main
  remotes/origin/HEAD -> origin/main
  remotes/origin/dev
  remotes/origin/main
$ git remote -v
origin	/home/ada/server.git (fetch)
origin	/home/ada/server.git (push)
```

You get one local branch, the default branch of the server. For the others you get only `origin/dev` and the like, which record where the server's branches were. `origin` is the name Git gives to the address you cloned from. `git switch dev` creates your own `dev` from `origin/dev` when you want to work on it.

![Left the server with the branches main and dev, right the clone with a local main and the remote-tracking branches origin/main and origin/dev](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/create_clone.svg)

A clone is not a copy of the directory, though. The server has an alias in its settings. The clone does not:

```console
$ git -C ~/server.git config alias.st
$ git config alias.st || echo "not set"
not set
```

Settings and hooks stay behind, and so does everything that was not committed. That is deliberate. A hook is a program, and cloning a stranger's repository should not install programs that run on your next commit.

### Smaller and other kinds of clones

A project with a long history may be slow to download. A *shallow* clone brings only the newest commits:

```console
$ git clone -q --depth 1 file://$HOME/server.git ~/shallow
$ git -C ~/shallow log --oneline
12de230 Write soup recipe
$ git log --oneline | wc -l
4
```

One commit instead of four. (With a plain local path Git ignores `--depth`, hence the `file://`.) This is right for a build server that compiles the latest state and throws it away. It is a poor choice for work, since `git log` and `git blame` end at the cut. `git fetch --unshallow` gets the rest later.

| Option | Effect |
| --- | --- |
| `-b dev` | check out `dev` instead of the default branch |
| `--depth 1` | only the newest commit, and only of one branch |
| `--single-branch` | the full history of one branch, the default one or that of `-b` |
| `--bare` | no working directory, for a server that people push to |
| `--mirror` | bare, with all refs copied one to one, for backups and moves |
| `--recurse-submodules` | also clone the submodules |

A bare repository has nobody editing in it, so there are no checked-out files that a push could make out of date. [Git Server](https://github.com/djeada/Git-Notes/blob/main/notes/12_git_server.md) builds one.

### SSH keys

Reading a public repository needs no login. For pushing, the server must know you. With an `https://` address you type a user name and a token. GitHub has not accepted account passwords for this since 2021. With an address like `git@github.com:<user>/<project>.git`, SSH proves who you are with a pair of keys. The private one never leaves your machine, and the server knows the public one.

```bash
ls ~/.ssh                                        # is there an id_ed25519 already?
ssh-keygen -t ed25519 -C "laptop"                # if not, create one, with a passphrase
eval "$(ssh-agent -s)" && ssh-add                # type the passphrase once per session
cat ~/.ssh/id_ed25519.pub                        # the public key, one line
ssh -T git@github.com                            # test, after adding the key on GitHub
```

The public key goes to GitHub under *Settings*, *SSH and GPG keys*. The test should answer "You've successfully authenticated, but GitHub does not provide shell access". Older guides use `-t rsa`. This still works, but Ed25519 keys are shorter, and every OpenSSH since 6.5 of 2014 supports them. `id_ed25519` without `.pub` is the private key. If you ever paste that one somewhere, delete the pair and create a new one.

### Am I in a repository?

`git status` answers it for people. From any subdirectory, Git looks upwards until it finds `.git`. A script asks like this:

```console
$ mkdir -p notes/2026 && cd notes/2026
$ git rev-parse --is-inside-work-tree
true
$ git rev-parse --show-toplevel
/home/ada/cookbook
$ cd /
$ git rev-parse --is-inside-work-tree
fatal: not a git repository (or any of the parent directories): .git
```

Outside a repository there is no `false`. The command fails, so a script should test the exit status. Looking for a directory `.git` instead is not reliable. It is missing in every subdirectory, and in submodules and additional worktrees `.git` is a file.

The same search upwards explains a common accident. Someone runs `git init` in the home directory by mistake, and from then on every folder below it that has no repository of its own seems to belong to one. `git rev-parse --show-toplevel` shows where the stray `.git` is.

### Questions

**1.** Your `~/.gitconfig` says `user.name = Ada`. Inside a repository you run `git config user.name "Ada L."` and commit. Then you clone this repository to another directory and commit there. Which names do the two commits carry?

<details>
<summary>Answer</summary>

The first carries "Ada L.", since the local setting wins. The second carries "Ada". The local setting is in `.git/config`, and a clone does not copy it.

</details>

**2.** A `.gitignore` contains `!debug.log` in the first line and `*.log` in the second. Is `debug.log` ignored?

<details>
<summary>Answer</summary>

Yes. The last matching line decides, and that is `*.log`. The exception has to come after the rule.

</details>

**3.** A colleague cloned your project and says that the hook that checks the code never runs for her. Why, and what can you do?

<details>
<summary>Answer</summary>

Hooks are in `.git/hooks` and are not cloned. Commit the hook to an ordinary directory, for example `hooks/`, and ask everybody to run `git config core.hooksPath hooks` once.

</details>

**4.** The server has the branches `main`, `dev` and `test`. How many branches do you have after `git clone`, and could you still read `test` if the server disappeared?

<details>
<summary>Answer</summary>

One local branch, `main`. The commits of all three are on your disk, under `origin/main`, `origin/dev` and `origin/test`, so nothing that was on the server when you cloned is lost.

</details>
