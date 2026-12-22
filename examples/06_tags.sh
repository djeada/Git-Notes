# A walking-time calculator with one tagged release, a server, and a signing key.
git init -q hike
cd hike
echo 'echo "$(($1 * 12)) min"' > hike.sh
git add . && git commit -qm "Walking time from distance"
git tag -a v1.0.0 -m "First release"
echo 'echo "$(($1 * 12 + $2 / 100)) min"' > hike.sh
git commit -qam "Add time for the climb"
echo 'echo "$(($2 * 12 + $1 / 100)) min"' > hike.sh
git commit -qam "Take the climb first"
echo "usage: hike.sh CLIMB KM" > README
git add . && git commit -qm "Add README"
git init -q --bare ~/server.git
git remote add origin ~/server.git
git push -q origin HEAD~1:refs/heads/main
git clone -q ~/server.git ~/ben
mkdir -p ~/.ssh
ssh-keygen -q -t ed25519 -N "" -C ada@example.com -f ~/.ssh/id_ed25519
