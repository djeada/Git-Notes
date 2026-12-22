## Strategies for Branching

A shop runs version 1.0 of its checkout program. The team is halfway through a discount feature when a customer reports that an order with zero items is accepted. Where does the fix go? How does it reach the shop without the half-finished discount? And who makes sure that the fix is not missing again in version 1.1?

A branching strategy is an agreement that answers such questions before they come up. Behind the many names there are two decisions. How long may work stay apart from the common branch? And how many versions of the program must be kept alive at once? The first should be as short as your tests allow. The second is not a matter of taste; it follows from how your users get the program. We look at the reason for the first claim, then at the common strategies, and then at the choice.

### What it costs to stay apart

Two people work on separate branches in a project of $N$ files. Each changes $k$ files before merging. How many files have both of them changed?

Suppose the files are picked at random. A file that the first person changed is among the second person's files with probability $k/N$. There are $k$ such files, so on average

$$\text{common files} = k \cdot \frac{k}{N} = \frac{k^2}{N}.$$

Take $N = 400$ and four changed files a day. After one day $k = 4$, and the average is $16/400 = 0.04$. After ten days $k = 40$, and it is $1600/400 = 4$. Ten times the time gives a hundred times the overlap. Merging every day for ten days gives $10 \cdot 0.04 = 0.4$ in total, a tenth of what the single late merge gives.

The probability that there is any common file at all is

$$P = 1 - \binom{N-k}{k} \Big/ \binom{N}{k} \approx 1 - \left(1 - \frac{k}{N}\right)^{k},$$

which is about 4 % after one day, 65 % after five and 99 % after ten.

![Common files and probability of any overlap against the age of the branches](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/strategies_cost_of_waiting.svg)

This is a model, not a measurement. Real changes gather in a few busy files, which makes the overlap larger. Many overlaps are resolved by Git without help, which makes it cheaper. But the square remains, because both sides grow. It is the reason why nearly every piece of advice about branches says: merge earlier.

### GitHub flow: one branch, and short ones beside it

There is one permanent branch, `main`, and it can be deployed at any time. Every change starts on a branch from `main`, is reviewed in a pull request, tested automatically, merged and deployed.

```console
$ git switch -qc reject-zero
$ sed -i '3i [ "$2" -gt 0 ] || { echo "nothing to pay"; exit 1; }' total.sh
$ git commit -qam "Reject empty orders"
$ git switch -q main
$ git merge --no-ff -m "Merge reject-zero (#1)" reject-zero
Merge made by the 'ort' strategy.
 total.sh | 1 +
 1 file changed, 1 insertion(+)
$ git branch -d reject-zero
Deleted branch reject-zero (was 09abf13).
$ sh total.sh 5 0
nothing to pay
```

On GitHub the button of the pull request does the merge. If the deployed change turns out to be bad, it is taken back as a whole. `-m 1` says that the first parent, the old `main`, is the side to return to.

```console
$ git revert -m 1 --no-edit HEAD
[main e81e208] Revert "Merge reject-zero (#1)"
 Date: Mon Mar 2 10:40:00 2026 +0000
 1 file changed, 1 deletion(-)
$ git reset -q --hard HEAD~1
```

(We did not mean it, so the second command removes the revert again. On a shared branch you would revert the revert.)

This is the right start for most teams. It is easy to explain, the pull request gives review and tests a fixed place, and there is nothing to maintain beside `main`. Its weak point is the pull request that lies around. A review that takes three days makes a branch three days older, and the calculation above applies. Small pull requests are reviewed sooner. If a branch must live longer, bring `main` into it often, by `git merge origin/main` or, while nobody else uses the branch, by `git rebase origin/main`.

In an open project most contributors may not push at all. They work in a [fork](https://github.com/djeada/Git-Notes/blob/main/notes/09_synchronization.md) and open the pull request from there. That changes who has which rights, not the strategy. CI usually runs without the project's secrets for such pull requests, and it should, since it runs code of strangers.

### Trunk-based development: merge every day

Here everyone integrates into `main`, the *trunk*, at least once a day. Branches live for hours, or people commit to the trunk directly. Then a feature that takes two weeks has to be merged unfinished, ten times. How can `main` stay fit for release?

The unfinished part is merged but switched off. The switch is called a *feature flag*:

```console
$ sed -i '$i [ "$DISCOUNT" = on ] && total=$((total * 90 / 100))' total.sh
$ git commit -qam "Add discount behind a flag"
$ cat total.sh
#!/bin/sh
# usage: total.sh PRICE COUNT
[ "$2" -gt 0 ] || { echo "nothing to pay"; exit 1; }
total=$(($1 * $2))
[ "$DISCOUNT" = on ] && total=$((total * 90 / 100))
echo "total: $total"
$ sh total.sh 50 2
total: 100
$ DISCOUNT=on sh total.sh 50 2
total: 90
```

Customers see the old behaviour. The tests run both ways, and colleagues who change the same lines see the new code from the first day. Releasing the feature means turning the switch, and so does withdrawing it. Changes that no flag can cover, such as replacing a database column, are cut into steps that each leave the program working: add the new column, write to both, move the readers, remove the old one.

The flag is a cost. Each one doubles the number of possible states of the program, so three flags mean eight. Remove a flag as soon as the feature is settled.

This strategy keeps the overlap of the calculation near its minimum, and it works for very large teams as well as small ones. But it moves the safety from the branch to the tests. If the tests take two hours, or fail at random, or do not exist, then ten merges a day mean ten chances to break the program for everybody. In that case improve the tests first and stay with GitHub flow meanwhile. The difference between the two is small anyway: it is mostly the age of the branches.

### Release branches: when old versions stay alive

A website has one version, the one that is running. A program that is installed by customers, a library or a device has many. When 1.1 is out, somebody still uses 1.0 and needs the fix but not the discount.

For this, development goes on in `main`, and a branch starts at each version that is still maintained. Let us bring our fix to version 1.0:

```console
$ git log --oneline --first-parent
fa19684 Add discount behind a flag
5cc86bc Merge reject-zero (#1)
25b4715 Compute total
$ git switch -c release/1.0 v1.0
Switched to a new branch 'release/1.0'
$ git cherry-pick -x 'main~1^2'
[release/1.0 dd15e80] Reject empty orders
 Date: Mon Mar 2 10:00:00 2026 +0000
 1 file changed, 1 insertion(+)
$ git tag -a v1.0.1 -m "Release 1.0.1"
$ git log -1 --format=%B
Reject empty orders

(cherry picked from commit 09abf13060bbadfa7964a53c891d59c2d07bf1a3)
```

`main~1` is the merge of the pull request, and `^2` is the commit that it brought in. `-x` writes down where the copy comes from. That is worth having when somebody asks in a year whether 1.0 contains the fix.

The direction is important. The fix goes to `main` first and is copied from there to the older branches. If it is made on the release branch and the copy to `main` is forgotten, the bug returns in the next version, and customers forgive that less than the first bug. `git cherry` shows which commits of `main` have no copy on the release branch:

```console
$ git cherry -v release/1.0 main
- 09abf13060bbadfa7964a53c891d59c2d07bf1a3 Reject empty orders
+ fa1968403d75ac63c1c3196b8a537e97c46c145b Add discount behind a flag
```

A minus marks a change that is there already, a plus one that is not. The discount should be missing; the fix is present. The comparison is by content, so a copy that had to be adapted after a conflict appears with a plus.

Use release branches if you support more than one version, or if a version must be tested for weeks while development goes on. Only fixes are allowed on them, and they are never merged back as a whole. Each living branch costs work for every fix, so decide in public how long a version is supported.

![GitHub flow, trunk-based development and release branches as commit graphs](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/strategies_three_flows.svg)

In the picture F, G and H are features, X and Y are fixes, and X' and Y' their copies. In the middle graph each commit is one small step that was integrated on its day.

### Git flow: a branch for every role

Vincent Driessen described [Git flow](https://nvie.com/posts/a-successful-git-branching-model/) in 2010. It has two permanent branches. `main` holds only released versions, each with a tag. `develop` collects finished work for the next one. Three kinds of temporary branches connect them:

| Branch | Starts from | Ends in |
| --- | --- | --- |
| `feature/*` | `develop` | `develop` |
| `release/*` | `develop` | `main` (tag) and `develop` |
| `hotfix/*` | `main` | `main` (tag) and `develop` |

When the content of 1.1 is complete, `release/1.1` is cut from `develop`. From then on it gets only bug fixes and version numbers. A feature that is finished on the next day goes to `develop` and waits for 1.2.

Our reported bug would be a hotfix. It starts at `main`, where production is, and not at `develop`, which has unreleased features. Our repository has no `develop` yet, so we first bring it into the shape of Git flow: what `main` contains becomes `develop`, and `main` goes back to the released version.

```console
$ git switch -q main
$ git branch develop
$ git reset -q --hard v1.0
$ git switch -qc hotfix/1.0.1
$ git cherry-pick release/1.0 > /dev/null
$ git switch -q main
$ git merge -q --no-ff -m "Release 1.0.1 (hotfix)" hotfix/1.0.1
$ git switch -q develop
$ git merge -q --no-ff -m "Bring hotfix to develop" hotfix/1.0.1
Auto-merging total.sh
$ git branch --contains hotfix/1.0.1
* develop
  hotfix/1.0.1
  main
```

(The fix is copied here, to save us from typing it again.) The last command confirms that the hotfix is in both permanent branches. The merge into `develop` is the step that people forget. If a release branch is open at that moment, the hotfix is merged there instead, and reaches `develop` when the release is finished.

![Git flow with main, hotfix, release, develop and feature branches](https://github.com/djeada/Git-Notes/raw/refs/heads/main/notes/resources/plots/strategies_git_flow.svg)

Compare the picture with the three above. Two features and one fix take three merges with GitHub flow and six here, and every change travels through two or three branches before a customer sees it. In return, each stage has its place, and a version can be tested in peace.

Driessen himself added a note in 2020. For teams that deliver continuously he suggests a simpler workflow such as GitHub flow, and he sees Git flow as a fit for software that is explicitly versioned or supported in several versions. Even then, note what it lacks. `main` holds only the newest release, so if you must repair 1.0 while 1.1 is out, you need release branches that stay, as in the previous section. For most teams `main` with release branches does all that Git flow does, with one permanent branch less.

### A branch for each environment

Some teams keep the branches `qa`, `staging` and `production`, and promote a change by merging it from one to the next. It looks tidy, as each branch shows what runs where. But a merge makes a new commit. After a few hotfixes that were cherry-picked in one place and not in another, `staging` and `production` contain different code, and what was tested is not what is deployed.

The better way is to build once and to move the *same* build through all environments. What differs, such as addresses and passwords, belongs into the configuration of the environment and not into a branch. If you need to see what runs where, let the deployment write it down, or tag it.

The pattern is less harmful where the branch contains only deployment configuration and is updated by a tool, or where every promotion is a fast-forward, so that all environments stay on one line of commits.

### Choosing

Begin with the question how many versions are alive.

| Situation | Strategy |
| --- | --- |
| One running version, reviews by pull request | GitHub flow |
| One running version, fast and trusted tests | trunk-based, with flags |
| Several supported versions | either of these, plus release branches |
| Fixed releases with a long test phase | release branches, or Git flow if you want the roles spelled out |
| Contributors without write access | forks, with any of these |

If you hesitate between two, take the one with fewer permanent branches. Adding a release branch on the day you need it takes one command, because the tag is there. Getting rid of `develop` takes a discussion.

No strategy replaces the things it stands on. Protect `main` against forced pushes, run the tests before every merge, and write the agreement down in half a page. A simple strategy that everybody follows is better than a perfect one that three people understand.

### Questions

**1.** In the model above, the team doubles the size of its branches from 4 to 8 changed files, but merges half as often. How does the average total overlap over ten days change?

<details>
<summary>Answer</summary>

It doubles. One merge gives $8^2/400 = 0.16$ common files instead of $0.04$, four times as many, and there are five merges instead of ten. $5 \cdot 0.16 = 0.8$ against $0.4$.

</details>

**2.** A team with Git flow finishes a feature one day after `release/1.4` was cut. The feature is small and tested. Why should it still not go to the release branch?

<details>
<summary>Answer</summary>

The release branch exists so that what is being tested stops changing. Every feature that slips in starts the testing again, and there is always one more that is small and tested. It goes to `develop` and appears in 1.5.

</details>

**3.** Your company offers a web application, and one large customer runs his own copy, updated twice a year. Which strategy fits?

<details>
<summary>Answer</summary>

One permanent `main` with short branches for the web application, and a release branch for each version that the customer gets. Fixes go to `main` first and are cherry-picked with `-x` to the customer's branch. The customer is no reason to slow down the rest with a second permanent branch.

</details>

**4.** A flag for the new payment method is off in production. Name two ways in which merging this unfinished code can still do harm.

<details>
<summary>Answer</summary>

Not everything is behind the flag: a changed database table, a new dependency or a shared function that was modified works on all users at once. And somebody may turn the flag on by accident, for example because a test configuration was copied. So the state "off" needs its tests, and the flag needs an owner and an end date.

</details>
