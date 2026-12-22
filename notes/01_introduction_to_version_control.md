## Introduction to Version Control

You keep recipes in a folder. Tonight the soup is far too salty, although it was good last month. What did the recipe say then? When did it change, and why?

A plain folder cannot answer. It knows only its present state. People help themselves with copies, `soup_old.txt`, `soup_final.txt`, `soup_final2.txt`, and after a while nobody can say how the copies differ, or which soup goes with which shopping list.

A version control system keeps the past for you. You tell it when the project is in a state worth remembering, and it stores that state with your name, the date and a sentence about the reason. Here is the same folder with Git:

```console
$ ls
bread.txt
shopping.txt
soup.txt
$ git log --oneline
885943f Buy yeast
cff6b7f Salt the soup for a dinner with 12 guests
7f9b8e3 Add yeast to bread
5c81409 Add bread, soup and shopping list
```

Four states are stored, the newest first. The second entry already looks suspicious:

```console
$ git show --format="%h %an, %as%n%s%n" HEAD~1
cff6b7f Ada, 2026-03-02
Salt the soup for a dinner with 12 guests


diff --git a/soup.txt b/soup.txt
index e319665..0bcd622 100644
--- a/soup.txt
+++ b/soup.txt
@@ -1 +1 @@
-3 leeks, 4 potatoes, 1 l stock, 5 g salt
+3 leeks, 4 potatoes, 1 l stock, 15 g salt
```

There is the answer. Ada tripled the salt for a dinner with many guests, and nobody set it back. The line with `-` is the old text and the line with `+` the new one. We can also read the file as it was before, without touching anything in the folder:

```console
$ git show HEAD~2:soup.txt
3 leeks, 4 potatoes, 1 l stock, 5 g salt
```

A stored state is called a *commit*, and the project folder together with all its commits is a *repository*. (`HEAD~1` means "one commit before the current one". [Understanding HEAD](https://github.com/djeada/Git-Notes/blob/main/notes/05_head.md) explains such names. The examples are real output. In your own repositories the hashes, those short codes like `cff6b7f`, will be different.)

### A commit is a snapshot

`git show` printed a difference, so it is natural to think that Git stores differences. It does not. A commit records the *whole project*, every tracked file with its complete content. The difference is calculated when you ask for it, by comparing two such records.

We can look at one directly:

```console
$ git cat-file -p HEAD
tree b412ac09323639b98efa1c28d36e2815a7b9aa07
parent cff6b7f76fe27d0f21a093a36b6d9eec57f450e9
author Ada <ada@example.com> 1772445600 +0000
committer Ada <ada@example.com> 1772445600 +0000

Buy yeast
```

This is the entire commit. `tree` names the list of files, `parent` names the commit before it, and the rest says who, when and why. (The large number is the time in seconds since 1970.) There is no diff in it. The list of files looks like this:

```console
$ git ls-tree --abbrev HEAD
100644 blob ec4270d	bread.txt
100644 blob d75c07d	shopping.txt
100644 blob 0bcd622	soup.txt
$ git ls-tree --abbrev HEAD~1
100644 blob ec4270d	bread.txt
100644 blob ad7b94f	shopping.txt
100644 blob 0bcd622	soup.txt
```

Each line gives a file name and the hash of its content. Only `shopping.txt` changed in the last commit, and only its hash is different. The other two lines are the same in both lists, so they point to the same stored content.

This is why complete snapshots cost so little. Our four commits list three files each, twelve entries together. How many different contents are behind them?

```console
$ for c in $(git rev-list HEAD); do git ls-tree $c; done | wc -l
12
$ for c in $(git rev-list HEAD); do git ls-tree $c; done | sort -u | wc -l
6
```

![Four commits as columns and three files as rows. Six cells hold new content, the other six point to content that is already stored](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/intro_snapshots.svg)

Two more things follow from the way a commit is built. Its hash is calculated from everything in it, including the hash of the parent. If one letter in an old commit changed, its hash would change, and then the hash of every commit after it. So a commit never changes. Commands that seem to edit history in truth write new commits beside the old ones.

And since every commit names its parent, the commits form a chain. Two people can start from the same commit and continue separately. That gives two chains with a common beginning, called *branches*, and a commit with two parents can join them again. [Working with Branches](https://github.com/djeada/Git-Notes/blob/main/notes/04_working_with_branches.md) is about this, and [Git Internals](https://github.com/djeada/Git-Notes/blob/main/notes/17_git_internals.md) opens the storage itself.

### Three places for a file

Git does not take a snapshot whenever you save a file. You decide when, and also what goes in. For this there is a place between your folder and the history:

- The *working directory* is the folder you see. You edit here.
- The *staging area*, also called the *index*, holds the content for the next commit.
- The *repository* holds the commits. It lives in the hidden directory `.git`.

`git add` copies a file from the first place to the second, and `git commit` makes a snapshot of the second. Let us repair the soup and also begin a new recipe that is not ready yet:

```console
$ echo "3 leeks, 4 potatoes, 1 l stock, 5 g salt" > soup.txt
$ echo "apples, ???" > cake.txt
$ git add soup.txt
$ git status --short
M  soup.txt
?? cake.txt
```

`M` means that `soup.txt` is modified, and its position in the first column means that the change is staged. `??` marks a file that Git does not track. Only the soup goes into the commit:

```console
$ git commit -m "Set salt in soup back to 5 g"
[main 097db7a] Set salt in soup back to 5 g
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git status --short
?? cake.txt
```

![The working directory, the staging area and the repository, with the commands that move content between them](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/intro_three_areas.svg)

The middle place looks like a detour at first. It lets you work on several things at once and still write a history in which each commit is about one thing. That history is what helped us with the salt. Had the change been one of thirty in a commit called "Updates", we would have found it later and learned nothing about the reason. [Making Changes](https://github.com/djeada/Git-Notes/blob/main/notes/03_making_changes.md) covers staging and committing in full.

### Every copy has the whole history

Older systems such as Subversion keep the history on a server. Your machine has the current files, and `log` or `commit` needs the network. Git is *distributed*. A clone contains all the commits, so you can read the history, compare versions and commit on a train. Only exchanging commits with others needs a connection.

Here is the extreme case. Bob clones the repository from the server, and then the server is lost:

```console
$ git clone -q ~/server.git ~/bob
$ rm -rf ~/server.git
$ git -C ~/bob log --oneline
885943f Buy yeast
cff6b7f Salt the soup for a dinner with 12 guests
7f9b8e3 Add yeast to bread
5c81409 Add bread, soup and shopping list
```

Bob has everything the server had, and `git clone --bare` from his copy makes a new server. He does not have our repair of the soup, though. We committed it but never pushed it, so it existed only on our machine. This is worth remembering when Git is called a backup. A commit protects you from your own mistakes. Only a commit that was *pushed* to another machine protects you from a broken disk, and a file that was never committed is not protected at all.

Git itself needs neither a server nor an account. GitHub and GitLab are services that host repositories and add things around them, such as reviews and issue lists. [Synchronization](https://github.com/djeada/Git-Notes/blob/main/notes/09_synchronization.md) explains how commits travel, and [Branching Strategies](https://github.com/djeada/Git-Notes/blob/main/notes/14_branching_strategies.md) how teams organize the work, including forks and pull requests.

### Where Git fits and where it does not

Linus Torvalds wrote Git in 2005 for the Linux kernel, which thousands of people develop together. Today it is the usual choice for software of every size, from the React library to a folder of scripts that only you use. It works as well for anything else made of text: LaTeX papers, notes, configuration. The textbook *Dive into Deep Learning* is written in a public Git repository, for example.

It fits badly where files are large and not text. Git can store any file, but for text it can do two things that fail for a video or a packed image. It can show a readable difference, and it can store similar versions together, because most of the content repeats. The figure shows a measurement. A text file and a file of random bytes, each about 1 MB, were changed and committed 20 times. The random file stands for a compressed format, in which a small edit changes nearly all the bytes.

![Size of the .git directory over 20 commits. It stays almost flat for the text file and grows by the full file size with every commit for the binary file](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/intro_repository_size.svg)

With the text file the repository stays at 0.06 MB, less than the file itself, since text also compresses well. With the binary file it reaches 20 MB, and everybody who clones the project downloads all of it. For such files there is Git LFS, an extension that keeps them on a server and puts only small text pointers into the commits. Files that a program can produce again, such as compiled output, do not belong in the repository at all.

The second limit is meaning. Git compares lines and knows nothing about what they say. It will tell you that 5 became 15. Why it did, only the commit message can tell.

### Questions

**1.** A project has 200 files. You change two of them and commit. How many files does the new commit record, and how many new file contents does Git store?

<details>
<summary>Answer</summary>

It records all 200. Only two contents are new. The other 198 entries carry the same hashes as in the commit before and point to content that is already stored.

</details>

**2.** You notice a typing error in a message ten commits ago and have it corrected. Why do the nine commits after it get new hashes too, although their files are the same?

<details>
<summary>Answer</summary>

The hash covers the message, so the corrected commit has a new one. The next commit contains the hash of its parent, so its content has changed as well, and so on up to the newest.

</details>

**3.** Your laptop is stolen. The project was on GitHub. What exactly have you lost?

<details>
<summary>Answer</summary>

All commits you had not pushed, on every branch, and everything that was never committed: edits, staged content, stashes, untracked and ignored files. The pushed commits come back with `git clone`.

</details>

**4.** In the example, what would the commit have contained if you had run `git add .` instead of `git add soup.txt`?

<details>
<summary>Answer</summary>

Both files, so the unfinished cake would have been in the history, under a message that speaks only of soup.

</details>
