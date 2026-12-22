## Mono and multirepo

Two applications, a shop and a bank, use the same small library, `money`. A function in the library gets a better name. In one arrangement this is a single commit. In the other it is a release of the library, two updates and a week in which both names must work. On the other hand, in the first arrangement the bank's auditors can read the source code of the shop.

A *monorepo* keeps all projects in one repository, a *multirepo* setup gives each its own. The amount of code hardly matters for the choice. What matters is which things have to change *together*, because a commit is the only thing in Git that is all or nothing, and a repository is the largest thing that a commit can cover. The second question is who may see what, because in Git the right to read ends at the border of the repository as well.

### The rename in a monorepo

```console
$ git ls-files
README.md
apps/bank/bank.sh
apps/shop/shop.sh
docs/guide.txt
libs/money/money.sh
$ grep -rl round_cents . --include=*.sh | sort
./apps/bank/bank.sh
./apps/shop/shop.sh
./libs/money/money.sh
$ sed -i 's/round_cents/to_euros/' $(git ls-files '*.sh')
$ git commit -qam "Rename round_cents to to_euros"
$ git show --stat --format=%s
Rename round_cents to to_euros

 apps/bank/bank.sh   | 2 +-
 apps/shop/shop.sh   | 2 +-
 libs/money/money.sh | 2 +-
 3 files changed, 3 insertions(+), 3 deletions(-)
```

There is no moment at which the library has the new name and an application the old one. If the tests of the bank fail, the commit is not merged. If the rename was a mistake, one `git revert` takes all of it back. The library also needs no version number, since its users always have the version that lies next to them.

The history of one part can still be read alone:

```console
$ git log --oneline -- apps/bank
94b769b Rename round_cents to to_euros
6074842 Add library and two apps
```

The other side of this is that nobody can postpone. If the new library breaks the bank, somebody has to repair the bank now. And the tests have to know what depends on what, or else each small change runs all tests of the company. Below some size that is no problem. Above it, build tools take over this knowledge: Bazel, Nx or Turborepo, for example, work out what a change affects and reuse earlier results for the rest.

### The rename across repositories

With separate repositories the same change needs an order. First the library offers both names. Then each application moves to the new library, whenever its team has time. When the last one is done, the old name is removed.

![The rename as one commit in a monorepo, and as four commits in three repositories](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/repos_rename.svg)

That is four commits instead of one, and somebody must know when the last user has moved. But look at it from the bank's side. The bank decides when it takes the new library, and until then it can release its own fixes without caring. For teams that hardly speak with each other, or for a library with users outside the company, there is no other way.

How does an application say *which* version of the library it uses? Usually by a package manager: the library is published with a version number, to npm, PyPI, Maven or an internal registry, and the application lists it. If your language has a good package manager, this is the first thing to try. Git itself offers two alternatives.

### Submodules: a pointer to a commit

A submodule is a repository inside another one. The outer repository stores only which commit of the inner one it wants.

```console
$ cd ~/shop
$ git submodule add ~/srv/money.git libs/money
Cloning into '/home/ada/shop/libs/money'...
done.
$ git commit -qm "Use money as a submodule"
$ cat .gitmodules
[submodule "libs/money"]
	path = libs/money
	url = /home/ada/srv/money.git
$ git ls-tree HEAD libs/
160000 commit cbbdaf7ba047953b96a7b9318a5bb67b4b0b9793	libs/money
$ git push -q
```

The entry has the type `commit` and the mode `160000`. In place of a folder with files, the [tree](https://github.com/djeada/Git-Notes/blob/main/notes/17_git_internals.md) contains the hash of a commit in another repository. The address is in `.gitmodules`.

![The shop's tree holds a pointer to one commit of the library, while the library's main has moved on](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/repos_submodule.svg)

The usual surprises follow from this pointer. The first: a colleague who clones finds an empty folder.

```console
$ git clone -q ~/srv/shop.git ~/colleague
$ cd ~/colleague
$ ls libs/money
$ git submodule status
-cbbdaf7ba047953b96a7b9318a5bb67b4b0b9793 libs/money
$ git submodule update --init
Submodule 'libs/money' (/home/ada/srv/money.git) registered for path 'libs/money'
Cloning into '/home/ada/colleague/libs/money'...
done.
Submodule path 'libs/money': checked out 'cbbdaf7ba047953b96a7b9318a5bb67b4b0b9793'
$ ls libs/money
money.sh
$ git -C libs/money status
HEAD detached at cbbdaf7
nothing to commit, working tree clean
```

The minus sign means "not fetched". `git clone --recurse-submodules` does both steps in one. After somebody else has moved the pointer, `git pull` alone does not change the files in the submodule; run `git submodule update` too, or set `submodule.recurse` to `true`.

The last command shows the second surprise. The pointer names a commit and not a branch, so the submodule is on a [detached HEAD](https://github.com/djeada/Git-Notes/blob/main/notes/05_head.md). Before you change anything in there, switch to a branch.

The third: a change of the library takes two commits and two pushes, and the order counts.

```console
$ cd libs/money
$ git switch -q main
$ sed -i 's/round_cents/to_euros/' money.sh
$ git commit -qam "Rename round_cents"
$ cd ../..
$ sed -i 's/round_cents/to_euros/' shop.sh
$ git status -s
 M libs/money
 M shop.sh
$ git commit -qam "Update money, use the new name"
$ git push --recurse-submodules=check
The following submodule paths contain changes that can
not be found on any remote:
  libs/money

Please try

	git push --recurse-submodules=on-demand

or cd to the path and use

	git push

to push them to a remote.

fatal: Aborting.
fatal: the remote end hung up unexpectedly
```

Git refuses, and rightly so. The shop would have pointed to a commit that exists only on this computer, and `git submodule update` would fail in every other clone. Without the option Git does not check this. `git config push.recurseSubmodules check` makes it permanent, and `on-demand` pushes the submodule first.

```console
$ git push -q --recurse-submodules=on-demand
Pushing submodule 'libs/money'
To /home/ada/srv/money.git
   cbbdaf7..d01a393  main -> main
```

So submodules are precise, and they are laborious. They fit when the inner project changes rarely, or when it is important to fix it to an exact commit, as with the source of a third-party library or a firmware. For code that changes with your own every week they are the wrong tool.

### Subtree: a copy with a memory

`git subtree` copies the files of the other project into yours and commits them.

```console
$ cd ~
$ git clone -q srv/bank.git bank
$ cd bank
$ git subtree add --prefix=libs/money ~/srv/money.git main --squash
git fetch /home/ada/srv/money.git main
From /home/ada/srv/money
 * branch            main       -> FETCH_HEAD
Added dir 'libs/money'
$ git log --oneline --graph
*   ca9a1a2 Merge commit '01ea44111f710225ab196a27a094badc8727c912' as 'libs/money'
|\
| * 01ea441 Squashed 'libs/money/' content from commit d01a393
* 5708f54 Add bank
$ git ls-tree HEAD libs/
040000 tree 1b56db82331eb632f30ecddd4d972b461c8d793a	libs/money
```

These are ordinary files. A colleague who clones needs no further command and does not even notice. With `--squash` the library's history comes as one commit, without it completely.

When the library gets something new, `pull` brings it in. `git subtree push` sends changes in the other direction, back to the library.

```console
$ git -C ~/money pull -q
$ echo 'add_tax() { echo $(($1 * 119 / 100)); }' >> ~/money/money.sh
$ git -C ~/money commit -qam "Add add_tax"
$ git -C ~/money push -q
$ git subtree pull --prefix=libs/money ~/srv/money.git main --squash
From /home/ada/srv/money
 * branch            main       -> FETCH_HEAD
Merge made by the 'ort' strategy.
 libs/money/money.sh | 1 +
 1 file changed, 1 insertion(+)
$ cat libs/money/money.sh
to_euros() { echo $((($1 + 50) / 100)); }
add_tax() { echo $(($1 * 119 / 100)); }
```

This moves the work from everybody to the one person who updates. The danger is that people change the copy because it is so convenient, never send the changes back, and after a year the copy is a project of its own. `git subtree` is a script that comes with Git, but some distributions put it in a package of its own.

### Large repositories: download less

A monorepo gets big, in the number of files and in history. Then you do not need all of it on your disk. Three options reduce different things, and they are easily mixed up.

For the experiment we have a repository on a server with 30 files and 100 commits, each of which changes one file. How many objects does each kind of clone fetch?

```console
$ cd ~
$ git clone -q file://$HOME/srv/big.git full
$ git clone -q --depth 1 file://$HOME/srv/big.git shallow
$ git clone -q --filter=blob:none file://$HOME/srv/big.git blobless
$ git -C full rev-list --objects --all | wc -l
430
$ git -C shallow rev-list --objects --all | wc -l
34
$ git -C blobless cat-file --batch-all-objects --batch-check='%(objecttype)' | sort | uniq -c
...
     30 blob
    100 commit
    201 tree
$ git -C blobless log --oneline | wc -l
100
$ git -C shallow log --oneline | wc -l
1
```

(`file://` is needed here because Git copies a plain local path directly and ignores such options, with a warning.)

![Which commits, trees and file contents a full, a shallow, a blobless and a sparse clone hold](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/repos_clone_kinds.svg)

We can check the numbers. The first commit writes 1 commit, 3 trees (the root, `apps`, `libs`) and 30 blobs, which is 34. Each of the other 99 commits writes 1 commit, 2 trees and 1 blob, so 4. Together $34 + 99 \cdot 4 = 430$. The shallow clone has the newest state only: 34 again.

The *shallow* clone is cheap, but without history there is no useful `git log`, `git blame` or merge base. It is right for a CI job that builds once and throws the folder away. `git fetch --unshallow` gets the rest later.

The *blobless* clone, a *partial* clone, has all 100 commits and $3 + 99 \cdot 2 = 201$ trees, and only the 30 blobs that the current files need. The log is complete. If you look at an old version, Git fetches its contents at that moment, which needs the network. For daily work on a big repository this is usually the better choice.

The third option concerns the working directory and not the download. *Sparse checkout* writes only the folders you name:

```console
$ cd ~/mono
$ git sparse-checkout set apps/bank libs
$ ls
README.md
apps
libs
$ ls apps
bank
$ git status
On branch main
You are in a sparse checkout with 60% of tracked files present.

nothing to commit, working tree clean
$ git sparse-checkout disable
```

`docs` and `apps/shop` are gone from the disk but not from the repository, and a commit does not delete them. Files at the top level, such as the README, always stay. Together, `git clone --filter=blob:none --sparse <url>` downloads only the contents of the folders you then choose. The program `scalar`, part of Git since version 2.38, sets this up in one go, along with a few other settings for large repositories.

None of this removes what is slow because of its nature. A binary file of 200 MB that changes daily makes any repository heavy. Such files belong into Git LFS or outside of Git.

### Moving code between the two

The decision is not for ever, and history can come along. To bring a repository into a monorepo, use `git subtree add` without `--squash`. To take a folder out as a repository, `git subtree split` writes a branch that contains only the history of this folder:

```console
$ git subtree split --prefix=apps/bank -b only-bank
...
Created branch 'only-bank'
951d5156639ecbc046056484c3bde5c8a8c0981d
$ git log --oneline only-bank
951d515 Rename round_cents to to_euros
2750c3d Add library and two apps
$ git ls-tree --name-only only-bank
bank.sh
```

This branch can be pushed to a new, empty repository. For large histories the separate tool `git filter-repo` is much faster.

### Which one

Put things into one repository if they change together. A backend and its only frontend, or an application and the libraries that nobody else uses, gain nothing from a border between them. If you find yourself opening pairs of pull requests that must be merged at the same moment, the border is in the wrong place.

Separate them if they have different readers, different owners or a different rhythm. Git has no right to read *part* of a repository. A hosting service can demand certain reviewers for a folder, but whoever can clone gets everything. So code for a customer, code to be published and code under audit need repositories of their own.

A small team should begin with one repository. Splitting later is easy, as shown above. Joining ten repositories with ten release processes is a project. A very large monorepo, on the other hand, works only with people who look after its build system, and the examples of big companies that are often quoted have such teams.

In both arrangements the hard part is the same: to know who uses what. The monorepo lets you search for the answer, and the multirepo makes you write it down.

### Questions

**1.** Your shop has `money` as a submodule. The library's `main` gets three new commits. What does the shop get at the next `git pull` and `git submodule update`?

<details>
<summary>Answer</summary>

Nothing new. The shop's tree still names the old commit, and `update` checks out exactly that. Somebody has to move the pointer, for example with `git submodule update --remote libs/money`, test, and commit the change in the shop.

</details>

**2.** A CI job makes a shallow clone with `--depth 1` and computes the version with `git describe`. It fails with "No names found". Why, and what are two ways out?

<details>
<summary>Answer</summary>

`git describe` walks back from `HEAD` to the nearest tag, and the clone contains one commit and usually no tags. Fetch the history (`git fetch --unshallow --tags`), or clone with `--filter=blob:none` instead, which has all commits and tags without the old file contents.

</details>

**3.** In the experiment, how many objects would a full clone have if each of the 99 commits had changed one file in `apps` and one in `libs`?

<details>
<summary>Answer</summary>

Each commit then writes 1 commit, 3 trees (root, `apps`, `libs`) and 2 blobs, so 6. Together $34 + 99 \cdot 6 = 628$.

</details>

**4.** The bank must not see the shop's code, but both use `money`. Someone proposes a monorepo with a sparse checkout for the bank's team. What is wrong with that?

<details>
<summary>Answer</summary>

Sparse checkout is chosen by the person who clones and can be switched off by that person. Everything is still in the repository or can be fetched. It saves space and protects nothing. The bank's code needs its own repository, and `money` one that both can read.

</details>
