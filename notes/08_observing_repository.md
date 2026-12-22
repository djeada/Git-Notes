## Observing a Repository

A small shop keeps its prices in a text file, and a script adds them up and puts 19 % VAT on top. For 10 euros of tea the result should be 11.90:

```console
$ ls
prices.txt
total.sh
$ echo "tea 10.00" | ./total.sh
19.00
$ git rev-list --count v1.0..HEAD
38
```

Nineteen euros. At the release `v1.0` it was still right, and since then there have been 38 commits. Which one broke it, who wrote it, and what was it meant to do?

The answers are in the repository, and each question has its command. They only read, with one exception: `git bisect` moves `HEAD` around while it searches, and you bring it back at the end.

### What have I changed?

The first look is always at your own work. We make a change and stage it, make a second one, and create a file:

```console
$ sed -i 's/^tea 4.00/tea 4.20/' prices.txt
$ git add prices.txt
$ sed -i 's/^coffee 6.50/coffee 6.90/' prices.txt
$ echo "ask about oat prices" > todo.txt
$ git status
On branch main
Changes to be committed:
  (use "git restore --staged <file>..." to unstage)
	modified:   prices.txt

Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   prices.txt

Untracked files:
  (use "git add <file>..." to include in what will be committed)
	todo.txt
```

`git status` compares file names and states. The content comes from `git diff`, and here the question is always: which two versions? Without an argument it compares the working directory with the staging area. It shows what you could still add:

```console
$ git diff
diff --git a/prices.txt b/prices.txt
index f9b5555..06815d7 100644
--- a/prices.txt
+++ b/prices.txt
@@ -1,5 +1,5 @@
 tea 4.20
-coffee 6.50
+coffee 6.90
 milk 2.50
 sugar 3.50
 rice 4.50
```

A diff is read like this. `---` and `+++` name the old and the new version. `@@ -1,5 +1,5 @@` says that the block covers five lines from line 1, both before and after. Then `-` marks lines that exist only in the old version, `+` those only in the new one, and the rest is context.

The tea is not in this diff, since it is staged already. `--staged` (or `--cached`, the same) compares the staging area with the last commit. It is what `git commit` would record now, and the best last look before you do:

```console
$ git diff --staged
diff --git a/prices.txt b/prices.txt
index 98f0773..f9b5555 100644
--- a/prices.txt
+++ b/prices.txt
@@ -1,4 +1,4 @@
-tea 4.00
+tea 4.20
 coffee 6.50
 milk 2.50
 sugar 3.50
```

`git diff HEAD` compares the working directory with the last commit and so shows both changes. We ask only for the numbers:

```console
$ git diff --stat HEAD
 prices.txt | 4 ++--
 1 file changed, 2 insertions(+), 2 deletions(-)
```

![Which two of last commit, staging area and working directory each form of git diff compares](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/observing_diff_pairs.svg)

None of the three mentions `todo.txt`. Git has no older version of an untracked file to compare with. Only `git status` tells you that you forgot to add it. This is a frequent reason why something works for you and not for your colleagues.

All forms take file names at the end, as in `git diff HEAD -- prices.txt`. The `--` separates names of files from names of commits. In long lines, and in prose, a comparison by words is easier to read:

```console
$ git diff --word-diff HEAD -- prices.txt
diff --git a/prices.txt b/prices.txt
index 98f0773..06815d7 100644
--- a/prices.txt
+++ b/prices.txt
@@ -1,5 +1,5 @@
tea [-4.00-]{+4.20+}
coffee [-6.50-]{+6.90+}
milk 2.50
sugar 3.50
rice 4.50
```

`-w` ignores changes in spaces, which helps after somebody has indented a file. We put everything back and turn to the past:

```console
$ git restore --staged --worktree prices.txt
$ rm todo.txt
$ git status --short
```

### What has happened?

`git log` goes from `HEAD` to its parent, to the parent of that one, and so on to the first commit.

```console
$ git log -2
commit 96240250cf4ef30f28902fab1a2b8fc68e0a6cd2
Author: Bob <bob@example.com>
Date:   Tue Mar 3 04:40:00 2026 +0000

    Add cumin

commit e93e06cd4d4ff374d53a9b4ca94e6f525d2a8a19
Author: Ada <ada@example.com>
Date:   Tue Mar 3 04:10:00 2026 +0000

    Add dill
```

The output soon becomes too long, and the art is in leaving things out. Options for the form: `--oneline` for one line per commit, `--stat` for the files and numbers of lines, `-p` for the complete diff of every commit. And `--format` for your own layout:

```console
$ git log -4 --format="%h  %as  %<(4)%an %s"
9624025  2026-03-03  Bob  Add cumin
e93e06c  2026-03-03  Ada  Add dill
a95002c  2026-03-03  Ada  Add sage
a4a4af7  2026-03-03  Bob  Add mint
```

Options for the choice are more useful still. They can be combined:

```console
$ git log --oneline --author=Bob --grep=total
a3bee95 Indent total.sh
$ git log --oneline -- total.sh
b1b426c Explain the input of total.sh
a3bee95 Indent total.sh
631f206 Add price list and total
$ git log --oneline --since=2026-03-03T04:00
9624025 Add cumin
e93e06c Add dill
```

The second one, with a file name, is the one to remember. Of 39 commits only three touched the script, and only two of them came after `v1.0`. One of these must be the culprit. In a real project it is rarely this easy, and we will need better tools. If the file was renamed at some time, the list ends there, because the old name was a different path. `git log --follow -- total.sh` goes on across renames, for one file at a time.

Who has contributed? `shortlog` counts commits by author:

```console
$ git shortlog -sn HEAD
    26	Ada
    13	Bob
```

(In a script, name the commit, here `HEAD`. Without one and without a terminal, `shortlog` waits for a log on its standard input.) The numbers count commits and nothing else. They say little about who did how much.

### Comparing branches

`git log` on its own shows the history of the current branch only. `--all` adds the others, and `--graph` draws how they are connected. Here we name the two branches and stop after five lines:

```console
$ git log --oneline --graph -5 main discount
* 1245926 Add loyalty discount
* ff87375 Add discounts
| * 9624025 Add cumin
| * e93e06c Add dill
| * a95002c Add sage
```

What is on `discount` that `main` does not have? Two dots mean "reachable from the right one but not from the left one":

```console
$ git log --oneline main..discount
1245926 Add loyalty discount
ff87375 Add discounts
$ git log --oneline main..discount | wc -l
2
$ git log --oneline discount..main | wc -l
38
```

`git diff` knows dots as well, but they mean something else there, which confuses everybody once. `git diff main discount`, and equally `main..discount`, compares the two *end states*. `git diff main...discount`, with three dots, compares `discount` with the point where the branches separated:

```console
$ git diff --stat main discount
 discounts.txt |  2 ++
 prices.txt    | 36 ------------------------------------
 total.sh      | 12 ++++++------
 3 files changed, 8 insertions(+), 42 deletions(-)
$ git diff --stat main...discount
 discounts.txt | 2 ++
 1 file changed, 2 insertions(+)
```

The first says that `discount` removes 36 products. It never did. They were added to `main` later, and `discount` does not have them yet. The second shows what was done on `discount`, and this is also what a pull request on GitHub shows.

![The branches main and discount with their common commit. Two dots compare the ends, three dots compare discount with the common commit](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/observing_dots.svg)

`git log origin/main` or `main..origin/main` work in the same way. But `origin/main` is only what your last `git fetch` saw. If you want to know what is on the server now, fetch first.

### What is in this commit?

`git show` prints one commit with its diff. With a colon and a path it prints a file as it was at that commit, and changes nothing on your disk:

```console
$ git show v1.0:total.sh
#!/bin/sh
# Add up "name price" lines and add VAT.
awk '
{ sum += $2 }
END {
vat = 1.19
printf "%.2f\n", sum * vat
}
'
$ git show v1.0:total.sh > ~/old_total.sh
$ echo "tea 10.00" | sh ~/old_total.sh
11.90
```

The old version works, and we did not have to switch to it. This comparison of two states of one file is direct as well:

```console
$ git diff v1.0 HEAD -- total.sh
diff --git a/total.sh b/total.sh
index 955891c..1e3eb2c 100755
--- a/total.sh
+++ b/total.sh
@@ -1,9 +1,9 @@
 #!/bin/sh
-# Add up "name price" lines and add VAT.
+# Add up lines of the price list and add VAT.
 awk '
-{ sum += $2 }
-END {
-vat = 1.19
-printf "%.2f\n", sum * vat
-}
+  { sum += $2 }
+  END {
+    vat = 1.9
+    printf "%.2f\n", sum * vat
+  }
 '
```

Every line of the script seems to have changed. Somebody indented it, and the real change is hidden among the others. Try `-w`:

```console
$ git diff -w v1.0 HEAD -- total.sh
diff --git a/total.sh b/total.sh
index 955891c..1e3eb2c 100755
--- a/total.sh
+++ b/total.sh
@@ -1,9 +1,9 @@
 #!/bin/sh
-# Add up "name price" lines and add VAT.
+# Add up lines of the price list and add VAT.
 awk '
   { sum += $2 }
   END {
-vat = 1.19
+    vat = 1.9
     printf "%.2f\n", sum * vat
   }
 '
```

There it is: 1.9 instead of 1.19. With a small file we could stop here. With a thousand files, or when the reason is not visible in the diff, we need to know which commit to look at.

### Who changed this line, and why?

`git blame` prints for every line the commit that last changed it:

```console
$ git blame -s -L 6,8 total.sh
a3bee952 6)     vat = 1.9
a3bee952 7)     printf "%.2f\n", sum * vat
a3bee952 8)   }
$ git blame -L 6,6 total.sh
a3bee952 (Bob 2026-03-02 16:40:00 +0000 6)     vat = 1.9
```

(`-L 6,8` limits it to these lines. `-s` leaves out author and date.) Despite its name, blame is best used to find the *commit*, since there you find the message and everything else that changed with this line. `git show` with this hash gives you the reason.

Blame reports the last change and not the author. Whoever indents a file becomes the last one on every line. Here is line 7, first plain, then with `-w`, which looks through changes of spaces:

```console
$ git blame -L 7,7 total.sh
a3bee952 (Bob 2026-03-02 16:40:00 +0000 7)     printf "%.2f\n", sum * vat
$ git blame -w -L 7,7 total.sh
^631f206 (Ada 2026-03-02 09:30:00 +0000 7)     printf "%.2f\n", sum * vat
```

Bob only moved the line, Ada wrote it. The `^` marks the first commit of the repository, where the search had to stop. If a project reformats all its files, it can put the hash of that commit into a file and name it with `git config blame.ignoreRevsFile <file>`. Then blame skips it for everybody who has this setting.

Blame also has nothing to say about deleted lines. For those you need the next command.

### When did this text appear or disappear?

`git log -S` searches the history for commits that changed the *number of occurrences* of a text. So it finds the commits where it came in and where it went out:

```console
$ git log --oneline -S "1.19"
a3bee95 Indent total.sh
631f206 Add price list and total
```

It was there from the first commit on and vanished in "Indent total.sh". A commit that only moves the text within a file is not listed. `-G` takes a regular expression and lists every commit whose diff has a matching line. `git log -L 6,6:total.sh` shows the full history of a range of lines.

To search the present files, there is `git grep`. It looks at tracked files only, so it skips build output and is fast. It can also search an old state:

```console
$ git grep -n "vat"
total.sh:6:    vat = 1.9
total.sh:7:    printf "%.2f\n", sum * vat
$ git grep -n "vat = " v1.0
v1.0:total.sh:6:vat = 1.19
```

`git grep` searches the content of files. To ask whether a *file* ever existed, use `git log --all -- <path>`.

### Which commit broke it?

So far we could guess where to look. Suppose we could not. We only know that `v1.0` is good and `HEAD` is bad, with 38 commits in between. We could test them one after the other. It is better to test the one in the middle. If it is good, the mistake came later, otherwise it was there already, and either way half of the candidates are gone. With $n$ commits this takes about $\log_2 n$ tests, for our 38 five or six. For 1000 commits it would be ten.

`git bisect` does the bookkeeping. You tell it one bad and one good commit, and it checks out the middle:

```console
$ git bisect start
status: waiting for both good and bad commits
$ git bisect bad
status: waiting for good commit(s), bad commit known
$ git bisect good v1.0
Bisecting: 18 revisions left to test after this (roughly 4 steps)
[8b920be2c4933399326e343a48ac2f2565161767] Add lemons
$ echo "tea 10.00" | ./total.sh
19.00
$ git bisect bad
Bisecting: 9 revisions left to test after this (roughly 3 steps)
[a999bba63cbc520d0a7cab7cf6d1c9974a8049f8] Add honey
```

You go on answering `good` or `bad` until one commit is left. If a program can do the test, let it do the answering too. The exit status 0 means good, and 1 to 127 means bad, with one exception, 125, which means "cannot be tested", for example because this commit does not compile. Git then tries a neighbour.

```console
$ cat > ~/check.sh <<'END'
> test "$(echo 'tea 10.00' | ./total.sh)" = 11.90
> END
$ git bisect run sh ~/check.sh
running 'sh' '/home/ada/check.sh'
Bisecting: 4 revisions left to test after this (roughly 2 steps)
[a3bee952e69b6c8ae146559a27effb5c94ec8c1b] Indent total.sh
running 'sh' '/home/ada/check.sh'
Bisecting: 2 revisions left to test after this (roughly 1 step)
[7a399d14e5771829ac7f2fa584d2be72005a5877] Add butter
running 'sh' '/home/ada/check.sh'
Bisecting: 0 revisions left to test after this (roughly 1 step)
[b57086ee61f1ee1770033bf1efde3a16ce6df761] Add cheese
running 'sh' '/home/ada/check.sh'
a3bee952e69b6c8ae146559a27effb5c94ec8c1b is the first bad commit
commit a3bee952e69b6c8ae146559a27effb5c94ec8c1b
Author: Bob <bob@example.com>
Date:   Mon Mar 2 16:40:00 2026 +0000

    Indent total.sh

 total.sh | 10 +++++-----
 1 file changed, 5 insertions(+), 5 deletions(-)
bisect found first bad commit
$ git bisect reset
Previous HEAD position was b57086e Add cheese
Switched to branch 'main'
```

![The number of candidates after each test of the bisection, and the commits it tested](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/observing_bisect.svg)

"Indent total.sh", a commit that was not supposed to change anything. The case is closed, and it also shows why the commits themselves should be small. Bisect tells you the commit, not the line. In a commit of three lines the search is over, in one of three thousand it begins again. `git bisect reset` brings you back to where you started.

The method relies on one thing: once the mistake is there, it stays. If a test fails only sometimes, or if the mistake was repaired and made again in between, one wrong answer sends the search into the wrong half, and Git does not notice. Repeat an unreliable test several times inside the script. The check script should also be outside the repository, as here, or untracked, because bisect exchanges the tracked files at every step.

### What have I done?

One history is still missing, your own. `git reflog` lists every position `HEAD` has had, including the steps of the bisection:

```console
$ git reflog -3
9624025 HEAD@{0}: checkout: moving from b57086ee61f1ee1770033bf1efde3a16ce6df761 to main
b57086e HEAD@{1}: checkout: moving from 7a399d14e5771829ac7f2fa584d2be72005a5877 to b57086ee61f1ee1770033bf1efde3a16ce6df761
7a399d1 HEAD@{2}: checkout: moving from a3bee952e69b6c8ae146559a27effb5c94ec8c1b to 7a399d14e5771829ac7f2fa584d2be72005a5877
```

Every branch has such a list too. `git reflog main` shows it, and `main@{1}` is where `main` was before its last move. This is how you find commits that no branch leads to any more. [Understanding HEAD](https://github.com/djeada/Git-Notes/blob/main/notes/05_head.md#getting-the-commit-back) shows the rescue.

### Questions

**1.** `git diff` prints nothing, but you are sure you changed something. Name three explanations.

<details>
<summary>Answer</summary>

The change is staged (`git diff --staged` shows it). The file is new and untracked, or ignored (`git status`, `git status --ignored`). Or it is committed already (`git log -1 -p`). If it is none of these, you probably did not save the file in the editor.

</details>

**2.** You want to review what a colleague did on `feature`, while `main` has moved on. `git diff main feature` or `git diff main...feature`?

<details>
<summary>Answer</summary>

Three dots. With the first form everything that is new on `main` would appear as removed by your colleague.

</details>

**3.** A function was deleted some time ago, and you want it back. Which command finds the commit, and how do you print the old file?

<details>
<summary>Answer</summary>

`git log --oneline -S "function_name"`. The newest result is the commit that deleted it. The function still exists in its parent: `git show <hash>~1:path/to/file`.

</details>

**4.** A bisection over 500 commits takes 3 minutes per test. How long does it take, and how long would testing every commit from the newest backwards take on average?

<details>
<summary>Answer</summary>

$\log_2 500 \approx 9$, so 9 tests and 27 minutes. One by one it would be 250 tests on average, or 12.5 hours.

</details>
