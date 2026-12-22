## Tags

A user writes: "Version 1.1.0 says 126 minutes for 10 km with 600 m of climb. That cannot be right." You open the project and find that the script has changed since. Which of all the commits was version 1.1.0?

A branch does not help, because a branch moves with every commit. What you want is a name that stays where you put it. That is a *tag*.

```console
$ git log --oneline
987a7e7 Add README
09c1628 Take the climb first
fbd403f Add time for the climb
29cb36c Walking time from distance
$ git tag
v1.0.0
```

This is a small calculator for hikes. The first release has a tag, so `v1.0.0` is an exact answer to the question what was released. For 1.1.0 somebody forgot it.

### Making a tag

`git tag -a` makes a tag at the current commit, or at any commit you name. So we can still do it now. Version 1.1.0 was the one that added the climb:

```console
$ git tag -a v1.1.0 -m "Walking time includes the climb" HEAD~2
$ git log --oneline
987a7e7 Add README
09c1628 Take the climb first
fbd403f Add time for the climb
29cb36c Walking time from distance
$ git show v1.1.0
tag v1.1.0
Tagger: Ada <ada@example.com>
Date:   Mon Mar 2 11:30:00 2026 +0000

Walking time includes the climb

commit fbd403fcc9f58512469ffe5d51729ffdcab5bc07
Author: Ada <ada@example.com>
Date:   Mon Mar 2 09:50:00 2026 +0000

    Add time for the climb
...
```

`git show` prints two things. First comes the tag, with who made it, when, and the message. Below comes the commit, which has its own author and its own date. The release may be made by another person, days after the commit.

This works because `-a` makes an *annotated* tag, which is an object of its own in Git's store. Without `-a`, `-m` or `-s` you get a *lightweight* tag. It has no message and no date, and is only a name for the commit:

```console
$ git tag before-cleanup
$ git cat-file -t before-cleanup
commit
$ git cat-file -t v1.1.0
tag
$ git cat-file -p v1.1.0
object fbd403fcc9f58512469ffe5d51729ffdcab5bc07
type commit
tag v1.1.0
tagger Ada <ada@example.com> 1772451000 +0000

Walking time includes the climb
```

![A lightweight tag points directly to a commit, an annotated tag points to a tag object that points to the commit](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/tags_two_kinds.svg)

Commands such as `git log`, `git diff` and `git switch` follow the annotated tag to its commit, so in daily work you will not notice the extra step. A script that compares hashes will. `git rev-parse v1.1.0` gives the hash of the tag object, and `git rev-parse v1.1.0^{commit}` the hash of the commit.

Use annotated tags for releases, and lightweight ones as private bookmarks. Git itself makes this distinction, as we will see twice below. If `git show v1.1.0` shows no `Tagger` line, somebody made a lightweight tag.

### Working from a tag

Back to the user. We look at exactly what was released:

```console
$ git switch --detach v1.1.0
HEAD is now at fbd403f Add time for the climb
$ cat hike.sh
echo "$(($1 * 12 + $2 / 100)) min"
$ bash hike.sh 10 600
126 min
```

The usual rule for walkers is 12 minutes for each kilometre and one more minute for every 10 m of climb. That is 10 × 12 + 600 / 10 = 180 minutes. The script divides by 100, so it adds only 6 minutes and not 60.

A fix needs a commit, and a commit needs a branch. A tag will not do as one, since tags do not move when you commit. This is why `git switch` wanted `--detach` above, and why commits made in that state are easy to lose ([Understanding HEAD](https://github.com/djeada/Git-Notes/blob/main/notes/05_head.md) explains the state and the way back). We start a branch at the tag:

```console
$ git switch -q -c fix-climb v1.1.0
$ sed -i 's/100/10/' hike.sh
$ bash hike.sh 10 600
180 min
$ git commit -qam "Fix time for the climb"
$ git tag -a v1.1.1 -m "Climb was counted ten times too low"
$ git log --oneline --graph --all
* 1c772f2 Fix time for the climb
| * 987a7e7 Add README
| * 09c1628 Take the climb first
|/
* fbd403f Add time for the climb
* 29cb36c Walking time from distance
```

The user gets 1.1.1, which is 1.1.0 plus this fix and nothing else. The unfinished work on `main` stays out. But `main` still has the bug, and the next release would bring it back. The fix must go there as well, by a merge or by `git cherry-pick`:

```console
$ git switch -q main
$ git cherry-pick fix-climb 2>&1 | grep CONFLICT
CONFLICT (content): Merge conflict in hike.sh
$ sed -i -e '/^[<=>]\{7\}/d' -e '/\$1 \* 12/d' -e 's/100/10/' hike.sh
$ cat hike.sh
echo "$(($2 * 12 + $1 / 10)) min"
$ git add hike.sh
$ git cherry-pick --continue
[main 7ccd820] Fix time for the climb
 Date: Mon Mar 2 13:00:00 2026 +0000
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git branch -D fix-climb
Deleted branch fix-climb (was 1c772f2).
```

The branch can go. The tag `v1.1.1` keeps its commit alive, because Git never deletes what a tag can reach.

### What the numbers say

Git accepts nearly any name. Most projects use `v` and three numbers, and many follow [semantic versioning](https://semver.org), where the numbers are a promise to the users. From 1.1.0 to 1.1.1 only bugs were fixed. From 1.0.0 to 1.1.0 there was something new, and old uses still work. The commit "Take the climb first" changes the order of the arguments. After it, `hike.sh 10 600` means something else, so the next release has to be 2.0.0. A test version before that gets a suffix, as in `v2.0.0-rc.1`.

If nobody builds on your project, such a promise has no receiver. A web site that is released twice a day may be better served by dates, as in `2026-03-02.1`.

### Finding tags

`git tag -n` adds the first line of the messages, and `-l` takes a pattern:

```console
$ git tag -n -l "v1.*"
v1.0.0          First release
v1.1.0          Walking time includes the climb
v1.1.1          Climb was counted ten times too low
```

The names are sorted as text. This goes wrong as soon as a number has two digits. A few throwaway tags show it:

```console
$ for v in 1.9.0 1.10.0 2.0.0-rc.1 2.0.0; do git tag x$v; done
$ git tag -l "x*"
x1.10.0
x1.9.0
x2.0.0
x2.0.0-rc.1
$ git tag -l "x*" --sort=v:refname
x1.9.0
x1.10.0
x2.0.0
x2.0.0-rc.1
```

With `--sort=v:refname` Git compares the numbers, and 1.9.0 comes before 1.10.0. (A minus sign, `--sort=-v:refname`, puts the newest first.) But the test version 2.0.0-rc.1 stands after 2.0.0, although it was there before. A script that takes the last line as the newest version is right here only by luck. One more setting tells Git what `-rc` means:

```console
$ git config versionsort.suffix -rc
$ git tag -l "x*" --sort=v:refname
x1.9.0
x1.10.0
x2.0.0-rc.1
x2.0.0
$ git tag -l "x*" | xargs git tag -d
Deleted tag 'x1.10.0' (was 7ccd820)
Deleted tag 'x1.9.0' (was 7ccd820)
Deleted tag 'x2.0.0' (was 7ccd820)
Deleted tag 'x2.0.0-rc.1' (was 7ccd820)
```

You can also ask from the other direction. In which releases is a certain commit?

```console
$ git tag --contains v1.1.0^{commit}
before-cleanup
v1.1.0
v1.1.1
$ git tag --merged main
before-cleanup
v1.0.0
v1.1.0
```

The first command answers "which versions have this bug?" It listed `v1.1.1` too, which contains the faulty commit and also its fix, so you still have to think. The second lists the tags that `main` can reach. `v1.1.1` is not among them, since it was made on the side.

What changed between two releases? A tag works wherever a commit does:

```console
$ git log --oneline v1.0.0..v1.1.1
1c772f2 Fix time for the climb
fbd403f Add time for the climb
$ git diff --stat v1.0.0 v1.1.1
 hike.sh | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
```

### A name for every commit

Most commits have no tag, and yet a program should be able to say which version it is. `git describe` builds a name from the nearest tag:

```console
$ git describe
v1.1.0-3-g7ccd820
```

It reads: start at `v1.1.0`, go 3 commits further, and you are at the commit whose hash begins with what follows the `g`. (The `g` stands for Git and is not part of the hash.) On the tagged commit itself, the name is simply the tag. Many build scripts put this string into the program, and then every bug report tells you the exact commit. `git describe --dirty` adds `-dirty` if there are uncommitted changes.

![A small history with the output of git describe under each commit](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/tags_describe.svg)

Our lightweight tag `before-cleanup` was nearer, only one commit back. `git describe` ignored it. By default only annotated tags count, and if there are none it fails with "No names found" or "No annotated tags can describe". `--tags` includes the others:

```console
$ git describe --tags
before-cleanup-1-g7ccd820
$ git describe --tags --abbrev=0
before-cleanup
```

Build servers often clone only the newest commit, without tags. Then `git describe` fails there, although it works on your machine.

### Publishing a tag

You push the branch. Are the tags on the server?

```console
$ git push -q origin main
$ git ls-remote --tags origin
```

No, nothing is listed. A push sends only what you name, and tags are not named by accident. This is the most common reason why a release build, which waits for a new tag, does not start.

```console
$ git push origin v1.1.0
To /home/ada/server.git
 * [new tag]         v1.1.0 -> v1.1.0
$ git ls-remote --tags origin
f4d4d227a22cc6eddbea754dd7f189c8cfdeafd9	refs/tags/v1.1.0
fbd403fcc9f58512469ffe5d51729ffdcab5bc07	refs/tags/v1.1.0^{}
```

The server now has the tag. The second line, with `^{}`, is the commit behind the tag object.

Two options send several tags. `git push --tags` sends all of them, including your private bookmarks. `git push --follow-tags` pushes the branch and with it those *annotated* tags that the branch can reach and the server lacks. That is almost always what you want:

```console
$ git push --follow-tags origin main
To /home/ada/server.git
 * [new tag]         v1.0.0 -> v1.0.0
$ git push origin v1.1.1
To /home/ada/server.git
 * [new tag]         v1.1.1 -> v1.1.1
```

`v1.0.0` went along. `before-cleanup` did not, because it is lightweight, and `v1.1.1` did not, because `main` cannot reach it. So we had to name it.

In the other direction it is easier. `git fetch` and `git pull` bring all tags that point into the history they download. For tags elsewhere, such as `v1.1.1`, you need `git fetch --tags`.

### Moving a published tag

You release 1.1.1 and find a mistake one minute later. Can you not just move the tag? On your own machine, yes, with `-f`. The server objects:

```console
$ git -C ~/ben fetch -q --tags
$ git tag -f -a v1.1.1 -m "Climb was counted ten times too low" main
Updated tag 'v1.1.1' (was 8d5a677)
$ git push origin v1.1.1 2>&1 | grep rejected
 ! [rejected]        v1.1.1 -> v1.1.1 (already exists)
hint: Updates were rejected because the tag already exists in the remote.
```

You could force this as well, with `git push -f origin v1.1.1`. See what happens to Ben, who had already fetched:

```console
$ git push -q -f origin v1.1.1
$ git -C ~/ben fetch --tags 2>&1 | grep rejected
 ! [rejected]        v1.1.1     -> v1.1.1  (would clobber existing tag)
$ git -C ~/ben log --oneline -1 v1.1.1
1c772f2 Fix time for the climb
$ git log --oneline -1 v1.1.1
7ccd820 Fix time for the climb
```

Ben still has the old commit, and Git will not replace it unless he forces the fetch. A plain `git fetch` would not even tell him. From now on, "version 1.1.1" means two different things, and nobody can see from the name which one is meant. Finding out what was released was the whole point.

So a published tag stays where it is, and the correction gets the next number, 1.1.2. Numbers cost nothing. Git does not enforce this. Many servers can, for example by a rule that protects all tags beginning with `v`.

Deleting has the same problem. `git tag -d` removes a tag from your repository and `git push origin --delete` from the server, but not from the clones of others.

```console
$ git tag -d v1.1.1
Deleted tag 'v1.1.1' (was b8f0f8e)
$ git push origin --delete v1.1.1
To /home/ada/server.git
 - [deleted]         v1.1.1
$ git -C ~/ben tag -l "v1.1.*"
v1.1.0
v1.1.1
```

There is no command for renaming. You make a new tag at the same commit and delete the old one. Write `git tag -a <new> <old>^{}` for this, with `^{}` at the end. Without it, the new tag points to the old tag object and not to the commit, and the old name lives on inside.

### Signed tags

Anybody can write any name into `user.name`. The line `Tagger: Ada` therefore proves nothing. With a signature it does. Whoever has your public key can check that you made this tag and that nobody changed it.

Git can sign with GPG and, since version 2.34, also with an ordinary SSH key. If you already have one for your server, three settings are enough. The last names a file that says whose key is whose.

```console
$ git config gpg.format ssh
$ git config user.signingKey ~/.ssh/id_ed25519.pub
$ git config gpg.ssh.allowedSignersFile ~/.ssh/allowed_signers
$ echo "ada@example.com $(cat ~/.ssh/id_ed25519.pub)" > ~/.ssh/allowed_signers
$ git tag -s v2.0.0 -m "Climb comes first"
$ git tag -v v2.0.0 2>&1 | grep -o "Good.*with"
Good "git" signature for ada@example.com with
```

The signature covers the tag object. That contains the hash of the commit, the commit contains the hash of all files and of its parent, and so on. One signature therefore protects the whole content of the release and its history.

What does it not prove? It does not say that the code is good, or that a program you download was built from it. It also says nothing if you got the public key from the same place as the tag. And `git tag -v` is the check. If nobody runs it, the signature protects nobody.

### Questions

**1.** You run `git tag v3.0.0`, commit twice, and push with `git push --follow-tags`. What does `git describe` print on your machine, and is the tag on the server?

<details>
<summary>Answer</summary>

The tag is lightweight. `git describe` ignores it and starts from the nearest annotated tag. `--follow-tags` ignores it too, so the server does not have it. `git tag -a v3.0.0 -m "..."` would have avoided both.

</details>

**2.** `git describe` prints `v1.4.0-12-g3f9a1c2`. You want to look at that commit in another clone. What do you type?

<details>
<summary>Answer</summary>

`git switch --detach v1.4.0-12-g3f9a1c2`. Git understands the whole string, and takes the hash at its end. `git switch --detach 3f9a1c2` is the same, without the `g`. The 12 alone would not be enough, since several branches can have a commit that is 12 steps after the tag.

</details>

**3.** Version 1.1.0 has a security hole. `main` is already far into version 2. Which commit do you start from, which number does the fix get, and where else does it have to go?

<details>
<summary>Answer</summary>

From the last release of the 1.1 series, for example `git switch -c fix v1.1.1`. The release gets the next number, 1.1.2. And the fix has to go to `main`, or 2.0.0 brings the hole back.

</details>

**4.** Two people run `git rev-parse v1.0.0` and get the same hash. Can the files of the release still differ between them?

<details>
<summary>Answer</summary>

No. For an annotated tag it is the hash of the tag object, which contains the hash of the commit, which covers every file. For a lightweight tag it is the hash of the commit directly. The name alone would not be enough, since a tag can be moved.

</details>
