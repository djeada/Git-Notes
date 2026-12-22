## Git Archive

A customer asks for the source code of version 1.0. A colleague without network access needs the repository on a USB stick. And a project has ended, and in five years somebody may want to look something up. All three want "the repository in one file", and they need three different things.

The customer needs one snapshot, without history. That is `git archive`. The colleague needs commits, branches and tags in a form that Git can read again. That is `git bundle`. The finished project needs a bundle too, and also a few decisions, because a file that nobody can find or open preserves nothing.

![What an archive, a bundle and a copy of the folder contain](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/archive_what_is_inside.svg)

### One snapshot: git archive

Our example is a small program for a cash register, with a tag `v1.0`, a newer commit on `main` and another branch.

```console
$ git log --oneline --graph --all
* 807c5b8 Print currency
* 2514c6b Print thanks
* a1ddba5 Explain usage
* 1464b34 Add till
$ git archive --prefix=till-1.0/ -o ~/till-1.0.tar.gz v1.0
$ tar -tzf ~/till-1.0.tar.gz
till-1.0/
till-1.0/README.md
till-1.0/notes/
till-1.0/notes/private.txt
till-1.0/src/
till-1.0/src/till.sh
```

The archive holds the files of the commit you name, and nothing else: no `.git`, no history. You can name a tag, a branch or a hash. The format follows from the name of the file, here `.tar.gz`; `.zip` and `.tar` work as well.

`--prefix` puts everything into a folder, so that unpacking does not scatter files over the current directory. Do not forget the slash. The prefix is simply put in front of every path, and `--prefix=till-1.0` would give files called `till-1.0README.md`.

Git takes the files from the commit and not from your working directory. Edits that you have not committed, untracked files and build results are left out:

```console
$ echo "half an idea" >> README.md
$ echo "test" > scratch.txt
$ git archive HEAD | tar -t
README.md
notes/
notes/private.txt
src/
src/till.sh
$ git archive HEAD README.md | tar -xO
# Till
Usage: sh src/till.sh PRICE COUNT
$ git restore README.md
$ rm scratch.txt
```

This is what you want from a release: the file can be traced to a commit. Git even writes the hash into the tar file.

```console
$ gunzip -c ~/till-1.0.tar.gz | git get-tar-commit-id
a1ddba5f6eeaeed57ed15aac8a1fc3864829d775
$ git rev-parse 'v1.0^{commit}'
a1ddba5f6eeaeed57ed15aac8a1fc3864829d775
```

It also means that a program which has to be compiled is not ready to run after unpacking. The archive has its sources only.

The last example named a path, and only that was packed. In a [large repository](https://github.com/djeada/Git-Notes/blob/main/notes/15_mono_and_multi_repo.md) you can hand over a single part in this way, for example `git archive -o payments.zip HEAD services/payments`. Patterns work too, in quotes: `':(glob)src/**/*.sh'`.

The executable bit of a file is kept, other permissions and owners are not.

Without `-o` the archive goes to standard output, so it can be sent on without a temporary file:

```bash
git archive --format=tar.gz --prefix=till-1.0/ v1.0 | ssh user@server 'tar -xz -C /srv/releases'
```

The option `--remote` asks a server to do the packing, so you need no clone. This works with your own server over SSH. Many hosting services do not allow it. GitHub does not, and offers its archives as downloads instead.

### What the customer should not see

The list above contained `notes/private.txt`. Which files are left out is written in `.gitattributes`:

```console
$ echo "notes export-ignore" > .gitattributes
$ echo ".gitattributes export-ignore" >> .gitattributes
$ echo "VERSION export-subst" >> .gitattributes
$ echo 'till $Format:%h, %cs$' > VERSION
$ git add .gitattributes VERSION
$ git archive HEAD | tar -t
README.md
notes/
notes/private.txt
src/
src/till.sh
```

The private note is still there. `git archive` reads the attributes, like everything else, from the commit, and we have not committed them yet.

```console
$ git commit -qm "Prepare archives"
$ git archive HEAD | tar -t
README.md
VERSION
src/
src/till.sh
$ git archive HEAD VERSION | tar -xO
till 60e15ad, 2026-03-02
```

Now it is gone. The second attribute, `export-subst`, fills in the placeholder in `VERSION` with the commit's hash and date, in the notation of `git log --format`. So an unpacked copy can still say what it is.

Old tags are not repaired by this. The commit of `v1.0` has no attributes, so an archive of it contains the note as before. `--worktree-attributes` makes Git use the file in your working directory instead. And `export-ignore` is a convenience for tidy packages, not a protection: whoever can clone the repository gets the file.

Two kinds of content are missing without a warning. A submodule becomes an empty folder, because the repository holds only a hash for it. With Git LFS, the large files may be replaced by their small pointer files if the LFS filter is not installed. Unpack an archive once and build from it before you send it.

### Is the archive the same every time?

If you publish a checksum, the same commit should give the same bytes. For a tar file of a commit it does, since Git uses the date of the commit as the date of every file.

```console
$ git archive --format=tar v1.0 | sha256sum > ~/first
$ git archive --format=tar v1.0 | sha256sum > ~/second
$ cmp ~/first ~/second && echo same
same
```

The compressed file is less certain. Its bytes depend on the compressor, and Git 2.38 changed from the program `gzip` to a built-in one. So keep the file you have published, and do not count on making the identical one again years later.

### The whole history: git bundle

A bundle is one file with commits, trees, blobs and refs, which is everything that a fetch would transfer. Git treats it like a remote.

```console
$ git bundle create ~/till.bundle --all
$ git bundle verify ~/till.bundle
/home/ada/till.bundle is okay
The bundle contains these 4 refs:
807c5b8abcb1347c32ef6820f7c9048848d5de8f refs/heads/euro
60e15ad8872c643ac4a865c2a4a3b783d1e8d27a refs/heads/main
c15212749a36fb189578834e1d48d3fbfd7c18a3 refs/tags/v1.0
60e15ad8872c643ac4a865c2a4a3b783d1e8d27a HEAD
The bundle records a complete history.
The bundle uses this hash algorithm: sha1
$ git clone ~/till.bundle ~/till-copy
Cloning into '/home/ada/till-copy'...
$ git -C ~/till-copy log --oneline --graph --all
* 60e15ad Prepare archives
| * 807c5b8 Print currency
|/
* 2514c6b Print thanks
* a1ddba5 Explain usage
* 1464b34 Add till
```

`--all` means all branches and tags, and `HEAD`. If you bundle only `main`, the file has no `HEAD`, and a clone does not know which branch to check out. Write `git bundle create till.bundle HEAD main` then.

A second bundle needs to contain only what is new. We remember with a tag how far the first one went, commit once more, and leave out everything up to the tag.

```console
$ git tag sent
$ echo 'echo "come again"' >> src/till.sh
$ git commit -qam "Print goodbye"
$ git bundle create ~/update.bundle sent..main
$ git bundle verify ~/update.bundle
/home/ada/update.bundle is okay
The bundle contains this ref:
fcf23ef253c7440ae5fdaf6a702ba04b30d7c804 refs/heads/main
The bundle requires this ref:
60e15ad8872c643ac4a865c2a4a3b783d1e8d27a
The bundle uses this hash algorithm: sha1
```

The receiver must already have the commit under "requires". Your colleague has it from the first bundle, and fetches from the file:

```console
$ cd ~/till-copy
$ git fetch ~/update.bundle main:refs/remotes/origin/main
From /home/ada/update.bundle
   60e15ad..fcf23ef  main       -> origin/main
$ git merge origin/main
Updating 60e15ad..fcf23ef
Fast-forward
 src/till.sh | 1 +
 1 file changed, 1 insertion(+)
$ cd ~/till
```

![The first bundle with all commits, the second with only the commit after the tag](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/archive_bundles.svg)

A bundle holds what refs lead to. Configuration, hooks, the reflog, untracked files and uncommitted changes stay behind. Of the stash, `--all` takes only the newest entry. Issues, pull requests and CI settings are not in the Git repository at all; the hosting service has its own export for them.

### Retiring a branch

Some branches were never merged but should not be forgotten. A tag keeps the commits as well as a branch does, and it does not clutter the list of branches.

```console
$ git tag -a archive/euro -m "Euro prices, stopped in March 2026" euro
$ git branch -D euro
Deleted branch euro (was 807c5b8).
$ git branch
* main
$ git log -1 --format=%s archive/euro
Print currency
```

Push the tag before you delete the branch on the server. `git switch -c euro archive/euro` brings the branch back.

### Retiring a repository

An old repository rarely suffers from missing tools. It suffers because nobody knows whether it is still in use, or how the thing was built. So the last commit should be to the README: that the project has ended, when and why, what replaces it, and with which versions of which tools it was last built. Also decide what happens to open branches, as above.

Then make the copy, and test it by restoring it. The test is to clone the bundle and compare all refs, and to let Git check every object:

```console
$ git tag -a retired -m "Last state, March 2026"
$ git bundle create ~/till-final.bundle --all
$ git clone -q --mirror ~/till-final.bundle ~/restored.git
$ git show-ref > ~/before
$ git -C ~/restored.git show-ref > ~/after
$ cmp ~/before ~/after && echo "all refs are there"
all refs are there
$ git -C ~/restored.git fsck
```

`fsck` printed no complaint, so every object is present and its content fits its hash. Keep a checksum beside the bundle, and store the pair in two places. If the project depends on packages from the internet or on LFS files, save those as well; the bundle cannot.

Finally close the original for writing. On GitHub this is "Archive this repository" in the settings, or `gh repo archive`: everybody can still read and clone, and nobody can push. On [your own server](https://github.com/djeada/Git-Notes/blob/main/notes/12_git_server.md) a hook that refuses every push does it. Here is the effect with a local server:

```console
$ printf '#!/bin/sh\necho "This repository is retired, see README."\nexit 1\n' > ~/restored.git/hooks/pre-receive
$ chmod +x ~/restored.git/hooks/pre-receive
$ git commit -q --allow-empty -m "One more thing"
$ git push ~/restored.git main
remote: This repository is retired, see README.
To /home/ada/restored.git
 ! [remote rejected] main -> main (pre-receive hook declined)
error: failed to push some refs to '/home/ada/restored.git'
```

Closing is better than deleting. Links in old issues still work, and the decision can be taken back.

### Questions

**1.** You send the customer `git archive` of `v1.0`, and a month later a patch that applies to version 1.0. Can the customer run `git log` or `git am` in the unpacked folder?

<details>
<summary>Answer</summary>

No, the folder is not a repository. `git apply` or `patch` can apply the changes to the files, as they do not need the history. A customer who should receive commits needs a clone or a bundle.

</details>

**2.** You added `secret.txt export-ignore` to `.gitattributes` and the file is still in the archive. Name two possible reasons.

<details>
<summary>Answer</summary>

The change to `.gitattributes` is not committed, or you archive an older commit or tag which does not have it. In both cases the tree being archived contains no such rule. If the file is really secret, the rule is the wrong tool anyway: it is in the history.

</details>

**3.** You make a bundle with `sent..main` and send it to someone who has never had the repository. What happens?

<details>
<summary>Answer</summary>

It cannot be cloned or fetched from, because the bundle says that it requires the commit `sent`, and the receiver does not have it. Git refuses and names the missing commit. The first bundle always has to be a complete one.

</details>

**4.** Why not simply copy the project folder, `.git` included, to the USB stick?

<details>
<summary>Answer</summary>

It works if nobody uses the repository while you copy. The copy also takes your local configuration, hooks, reflogs and untracked files, perhaps with passwords or private notes. And a folder with thousands of files is easier to damage unnoticed than one file that `git bundle verify` and a checksum can test.

</details>
