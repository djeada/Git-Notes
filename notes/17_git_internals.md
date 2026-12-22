## Git Internals

What does `git commit` write to the disk? We will find out by making a commit without `git commit`, and without `git add` too. It takes five small commands, each of which does one thing. After that most of Git's behaviour stops being a matter of memorising. You can see why a branch costs nothing, why a rename is cheap, why an amended commit has a new hash, and why a "lost" commit is usually still there.

The idea behind all of it: Git is a store in which every piece of content is filed under a name computed from the content itself. Files, folders and commits are such pieces, called *objects*. An object can mention others by their names. Beside this store there are a few small files, the *refs*, which say what is current.

### The name of a piece of content

We start with an empty repository and hand Git a line of text.

```console
$ git init -q byhand
$ cd byhand
$ echo "hello world" | git hash-object -w --stdin
3b18e512dba79e4c8300dd08aeb37f8e728b8dad
$ find .git/objects -type f
.git/objects/3b/18e512dba79e4c8300dd08aeb37f8e728b8dad
```

Git has answered with a name of 40 hexadecimal digits, and one file has appeared. Its folder is the first two digits, its file name the other 38. (`-w` means write. Without it Git computes the name and stores nothing.)

Where does the name come from? It is the SHA-1 hash of the content, with a short header in front: the type, a space, the length in bytes and a zero byte. "hello world" and the newline are 12 bytes.

```console
$ printf 'blob 12\0hello world\n' | sha1sum
3b18e512dba79e4c8300dd08aeb37f8e728b8dad  -
```

It is the same. You will get this name on your computer too, today and in ten years, since nothing else goes into it: no date, no author, no file name. The file on the disk holds exactly these bytes, compressed with zlib:

```console
$ python3 -c "import sys, zlib; print(zlib.decompress(open(sys.argv[1], 'rb').read()))" .git/objects/3b/18e512dba79e4c8300dd08aeb37f8e728b8dad
b'blob 12\x00hello world\n'
```

![From the content to the header, the hash and the path of the object](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/internals_name_from_content.svg)

An object can therefore never be changed. Other content has another name and becomes another object. If a disk error changes a byte, the content no longer fits its name, and `git fsck` reports it.

`git cat-file` is the tool for looking at objects. `-t` prints the type, `-s` the size and `-p` the content. The beginning of the name is enough if it is unambiguous.

```console
$ git cat-file -t 3b18e512
blob
$ git cat-file -p 3b18e512
hello world
```

An object with the content of a file is a *blob*. Notice what is missing: the blob does not know that it is going to be called `hello.txt`.

### Names of files: the index and trees

File names enter in the next step. First the *index*, better known as the staging area. It is a single file, `.git/index`, and it lists what the next commit will contain: for each path a mode and a blob. We enter our blob, and a second one for a script in a folder.

```console
$ run=$(echo "echo hi" | git hash-object -w --stdin)
$ git update-index --add --cacheinfo 100644,3b18e512dba79e4c8300dd08aeb37f8e728b8dad,hello.txt
$ git update-index --add --cacheinfo 100755,$run,src/run.sh
$ git ls-files --stage
100644 3b18e512dba79e4c8300dd08aeb37f8e728b8dad 0	hello.txt
100755 8b2fe5434fec16870a71cd8b272c7fcf6d352536 0	src/run.sh
```

These are the two halves of `git add`: write the blob, note it in the index. So the content is in Git's store from the moment you stage it, long before the commit. The mode is `100644` for a normal file and `100755` for an executable one. Git records no other permissions. `120000` is a symbolic link, and `160000` a [submodule](https://github.com/djeada/Git-Notes/blob/main/notes/15_mono_and_multi_repo.md). The `0` before the path becomes interesting in a merge, further below.

`git write-tree` turns the index into objects of the second type, *trees*. A tree is one folder: a list of modes, names and hashes.

```console
$ tree=$(git write-tree)
$ git cat-file -p $tree
100644 blob 3b18e512dba79e4c8300dd08aeb37f8e728b8dad	hello.txt
040000 tree 6b75b981742a12fce47a2558e4ebdab91a1f2b53	src
$ git cat-file -p $tree:src
100755 blob 8b2fe5434fec16870a71cd8b272c7fcf6d352536	run.sh
```

The index was one flat list, and Git has made two trees from it, one for each folder. The upper one mentions the lower by its hash. A folder exists for Git only as such an entry. An empty folder has nothing to list, and this is why Git cannot store one.

### The commit

The tree is a complete picture of the project. What is missing is who made it, when, why, and what came before. This is the third type of object.

```console
$ commit=$(git commit-tree -m "First, by hand" $tree)
$ git cat-file -p $commit
tree 9c64e72ddeb6127e9ec0e2dc832e6df54215df16
author Ada <ada@example.com> 1772448600 +0000
committer Ada <ada@example.com> 1772448600 +0000

First, by hand
$ git log
fatal: your current branch 'main' does not have any commits yet
```

A commit is a few lines of text. It names *one* tree and has no list of changes. When `git show` prints a diff, it computes it at that moment, by comparing the tree with the tree of the parent. Our first commit has no parent; a merge has two or more. Time is given in seconds since 1970, with the time zone.

But `git log` finds nothing. The commit exists, and nobody knows that it is the newest one. The last step writes its hash into the branch:

```console
$ git update-ref refs/heads/main $commit
$ git log --oneline
bbd2a48 First, by hand
$ cat .git/refs/heads/main
bbd2a48ae2a1464d32a5221bafe99653230a0f91
$ git status --short
 D hello.txt
 D src/run.sh
$ git restore .
$ sh src/run.sh
hi
```

That is the whole commit. The status shows two deletions, because we have never created the files in the working directory; `git restore .` writes them from the index.

A branch is a file with one hash in it, 41 bytes. Creating a branch means writing such a file, however large the project is. The step from `HEAD` to the branch is told in [Understanding HEAD](https://github.com/djeada/Git-Notes/blob/main/notes/05_head.md).

### What the second commit costs

From here on we use the normal commands. We change one of the two files.

```console
$ find .git/objects -type f | wc -l
5
$ echo "echo bye" >> src/run.sh
$ git commit -qam "Say bye"
$ find .git/objects -type f | wc -l
9
$ git ls-tree HEAD~1
100644 blob 3b18e512dba79e4c8300dd08aeb37f8e728b8dad	hello.txt
040000 tree 6b75b981742a12fce47a2558e4ebdab91a1f2b53	src
$ git ls-tree HEAD
100644 blob 3b18e512dba79e4c8300dd08aeb37f8e728b8dad	hello.txt
040000 tree 31751a5f1268ff56ff5d28eeca17c3e91b5b8e48	src
```

The first commit made 5 objects: 2 blobs, 2 trees, 1 commit. The second added 4: a blob for the new content, a tree for `src`, a tree for the root and the commit. `src` needs a new tree because the blob in it has a new name, and for the same reason the root needs one. `hello.txt` did not change, so both root trees mention the same blob.

![The objects of two commits; the second one shares the unchanged blob with the first](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/internals_two_commits.svg)

In general, a change to one file that lies $d$ folders deep writes 1 blob, $d + 1$ trees and 1 commit, so $d + 3$ objects. In a project with 10 000 files, three folders deep, that is 6 new objects. The others are used again. So Git can store a complete snapshot with every commit, and still need little space.

A comparison is just as cheap. If two trees have the same name, everything below them is the same, and Git does not have to look. This is why `git diff` between two commits of a huge project is fast.

### Copies, renames, permissions

What is not in the blob does not cost a blob. Let us copy, rename and change permissions.

```console
$ cp hello.txt copy.txt
$ git add copy.txt
$ git ls-files --stage
100644 3b18e512dba79e4c8300dd08aeb37f8e728b8dad 0	copy.txt
100644 3b18e512dba79e4c8300dd08aeb37f8e728b8dad 0	hello.txt
100755 67729c725781cc2ba5137fc904327990c88e6644 0	src/run.sh
$ find .git/objects -type f | wc -l
9
```

Two paths, one blob, and no new object. The copy will need only a new root tree.

```console
$ git rm -q --cached copy.txt
$ rm copy.txt
$ git mv hello.txt greeting.txt
$ git commit -qm "Rename hello"
$ find .git/objects -type f | wc -l
11
$ git show --stat --format=%s
Rename hello

 hello.txt => greeting.txt | 0
 1 file changed, 0 insertions(+), 0 deletions(-)
```

Two new objects, the root tree and the commit. Git has not stored anywhere that this was a rename. `git show` guesses it afterwards, from the fact that one path is gone and another has the same content. If you also change the file a lot in the same commit, the guess fails, and you see a deletion and a new file. Therefore rename first and edit in a second commit. In the same way `chmod +x` changes the mode in a tree and leaves the blob alone.

### Why a change goes through the whole history after it

The commit contains the hash of its tree and of its parent. So its own hash depends on the complete content and the complete history before it. If you alter anything in an old commit, be it only the message, it gets a new hash. Then its child has to mention the new hash and becomes a new commit too, and so on to the tip.

```console
$ git log --oneline
c365dd1 Rename hello
6b094a9 Say bye
bbd2a48 First, by hand
$ git commit -q --amend -m "Rename hello to greeting"
$ git log --oneline
8a551dc Rename hello to greeting
6b094a9 Say bye
bbd2a48 First, by hand
$ git rev-parse 'HEAD^{tree}' 'HEAD@{1}^{tree}'
e9af2a16f27c4176145ef3c45b79447d24638b36
e9af2a16f27c4176145ef3c45b79447d24638b36
```

The message is new, so the commit is new, though the tree is the same. The old commit has not been overwritten. It is still in the store, and only the branch has moved on. This is what "rewriting history" means, and it is why a rewritten branch [cannot simply be pushed](https://github.com/djeada/Git-Notes/blob/main/notes/09_synchronization.md).

It also has a good side. Whoever has the hash of a commit can check everything behind it. For this the hash must be hard to forge, and SHA-1 no longer is in general. Git uses a variant that detects the known attacks, and it can create repositories with SHA-256 (`git init --object-format=sha256`). They cannot yet exchange commits with SHA-1 repositories, and not every hosting service takes them, so SHA-1 is still the usual choice.

### The index during a conflict

The number before the path in the index is normally 0. If a merge cannot decide, the index holds up to three versions of the file at once.

```console
$ git switch -qc loud
$ echo "HELLO WORLD" > greeting.txt
$ git commit -qam "Louder"
$ git switch -q main
$ echo "good morning" > greeting.txt
$ git commit -qam "Friendlier"
$ git merge loud
Auto-merging greeting.txt
CONFLICT (content): Merge conflict in greeting.txt
Automatic merge failed; fix conflicts and then commit the result.
$ git ls-files --unmerged
100644 3b18e512dba79e4c8300dd08aeb37f8e728b8dad 1	greeting.txt
100644 b1eb87387a92aa01e2bd12ddf8a7fab28dda14e1 2	greeting.txt
100644 4e3dffe834ac70600a7cb71fbc1f6a694c9d041f 3	greeting.txt
$ git cat-file -p :3:greeting.txt
HELLO WORLD
```

Stage 1 is the common ancestor, 2 is ours (the branch we are on), 3 is theirs. Number 1 is the blob from the beginning of this note. The file with the markers `<<<<<<<` exists only in the working directory. `git add` replaces the three entries by one with stage 0, and that is all that "marking as resolved" means.

```console
$ git merge --abort
```

### Refs and the fourth type of object

Branches are files under `.git/refs/heads`, tags under `refs/tags`, and the copies of remote branches under `refs/remotes`. A simple tag contains the hash of the commit. An annotated tag has an author, a date and a message of its own, and needs a place for them. This is the fourth and last type of object:

```console
$ git tag light
$ git tag -a v1.0 -m "First release"
$ git cat-file -t light
commit
$ git cat-file -t v1.0
tag
$ git cat-file -p v1.0
object fb4eebd89aa1dc492cca20295ac835c72a93fa22
type commit
tag v1.0
tagger Ada <ada@example.com> 1772465400 +0000

First release
$ git rev-parse 'v1.0^{commit}'
fb4eebd89aa1dc492cca20295ac835c72a93fa22
```

`^{commit}` goes from the tag to the commit it describes. More in [Tags](https://github.com/djeada/Git-Notes/blob/main/notes/06_tags.md).

Do not read these files in scripts. After some time Git collects the refs in one file, `.git/packed-refs`, and the single files disappear. `git rev-parse main` finds the hash in both cases, and `git symbolic-ref HEAD` gives the name of the current branch.

### Packfiles: where the differences are after all

Every version of a file is a complete blob. If you change one line in a file of 100 kB, a second blob of 100 kB is written (compressed, but complete). Does that not waste space?

For a while, yes. Then `git gc` puts the objects into a *packfile*. Git starts it by itself when many loose objects have gathered, and it also packs before each push. In a pack, similar objects are stored as *deltas*: "take that object, but replace these bytes".

```console
$ seq 20000 > numbers.txt
$ git add numbers.txt
$ git commit -qm "Add numbers"
$ sed -i 's/^10000$/ten thousand/' numbers.txt
$ git commit -qam "Spell out a number"
$ git gc -q
$ git count-objects -v | grep '^count:'
count: 0
$ ls .git/refs/heads
$ git cat-file --batch-check='%(objectname) %(objectsize) %(deltabase)' <<< HEAD:numbers.txt
ed22da45bb6ea192d95fabd8d48a4d77ce25f3f0 108901 0000000000000000000000000000000000000000
$ git cat-file --batch-check='%(objectname) %(objectsize) %(deltabase)' <<< HEAD~1:numbers.txt
7599e0c9615053f4425667d889c445b2634f1cf9 108894 ed22da45bb6ea192d95fabd8d48a4d77ce25f3f0
```

There are no loose objects any more (`count: 0`), and the files of the branches have gone to `packed-refs` as well. The last two lines show the two versions of the file. Zeros at the end mean that an object is stored in full, and a hash names the object it is a delta of. The newest version is stored in full, since it is needed most often, and the older one is described by its difference.

![Size of the store against the number of versions, loose and packed](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/internals_packing.svg)

The measurement repeats this for 60 versions of the same file. Loose, each version costs as much as the first, and together they take 2.4 MB. Packed they take 58 kB, against 44 kB for a single version. This was packed with one thread. With several threads, as Git does by default, it was 146 kB, because the threads divide the objects among themselves and miss some similar pairs.

Deltas are only a way of saving space. They can be made between any two objects that are similar, whatever commits they belong to, and `git cat-file` always shows you the complete object. The saying "Git stores snapshots, not differences" is right about what a commit *means*, and wrong about the bytes in a pack.

It works badly for files that are compressed already, such as photos, videos and zip files. A small change alters nearly all of their bytes, no delta fits, and every version is paid in full. This is why such files make repositories heavy.

### What nobody mentions any more

An object to which no ref leads is *unreachable*. The amended commit above is one, apart from the reflog, which also counts as a way to reach it. A blob that was staged and then replaced is a simpler case:

```console
$ echo "draft" > note.txt
$ git add note.txt
$ echo "final" > note.txt
$ git add note.txt
$ git fsck | grep blob
dangling blob f3d43775e65ac68c0589a8961c9e665ee8436944
$ git cat-file -p $(echo "draft" | git hash-object --stdin)
draft
```

The draft is still there, although no commit ever contained it. That has saved work for people who staged something and then lost the file. `git gc` deletes unreachable objects when they are older than two weeks. If something must go at once, such as a password that was never pushed, the reflog has to be emptied first; [Dangerous Commands](https://github.com/djeada/Git-Notes/blob/main/notes/16_dangerous_commands.md) covers that.

### Commands for looking inside

| Question | Command |
| --- | --- |
| What is this object? | `git cat-file -t`, `-s`, `-p` |
| Which hash does this name mean? | `git rev-parse main~2` |
| Which blob is this file in this commit? | `git rev-parse HEAD:src/run.sh` |
| What did this file contain then? | `git show HEAD~1:src/run.sh` |
| What is in the snapshot? | `git ls-tree -r --long HEAD` |
| What will the next commit contain? | `git ls-files --stage` |
| How many objects, how much space? | `git count-objects -vH` |
| Is everything intact? | `git fsck` |

They only read, so you can try them in any repository. The writing ones, `update-index`, `commit-tree` and `update-ref`, are made for scripts. They check little and ask nothing. For daily work use the ordinary commands, and `git switch` or `git symbolic-ref` instead of editing `.git/HEAD` by hand.

### Questions

**1.** You change one line in `a/b/c/main.py` and commit. How many objects are written, and which?

<details>
<summary>Answer</summary>

Six: a blob, four trees (`c`, `b`, `a` and the root) and a commit. The file lies $d = 3$ folders deep, and $d + 3 = 6$.

</details>

**2.** Two people who have never met commit an empty `__init__.py` in different projects. Do the blobs have the same hash? And the commits?

<details>
<summary>Answer</summary>

The blobs do: the content is the same, zero bytes, so the hash is `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` everywhere. The commits do not, as they contain names, times, messages and different trees.

</details>

**3.** You edit a file, stage it, and edit it again. How many versions of the file does Git's store have now, and which one would `git commit` take?

<details>
<summary>Answer</summary>

The store has the staged version, besides those of earlier commits. The second edit is only in the working directory. `git commit` builds the tree from the index, so it takes the staged version.

</details>

**4.** Somebody proposes to save space by deleting the old versions of a 100 kB text file from the history. The file was changed 500 times. What do you answer?

<details>
<summary>Answer</summary>

Look at the size first, with `git count-objects -vH` after a `git gc`. As deltas the 500 versions probably need no more space than a few complete ones. Removing them would give every commit since the first change a new hash, and everybody would have to replace their clones. For a video changed 500 times the answer might be different.

</details>
