# The note starts from zero. The commits of these examples are dated in the past, and
# git gc would take their reflog entries for expired ones.
git config --global gc.reflogExpireUnreachable never
git config --global gc.reflogExpire never
