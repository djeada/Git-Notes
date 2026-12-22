# The price script of a mountain hut, and a server that also has a branch "menu".
git init -q hut
cd hut
cat > price.sh <<'END'
adult=40
child=20

# a family: two adults and one child
total=$((2 * adult + child))

echo "family: $total EUR"
END
git add . && git commit -qm "Add price script"
echo "June to October" > season.txt
git add . && git commit -qm "Add season"
git clone -q --bare . ~/server.git
git clone -q ~/server.git ~/tmp
cd ~/tmp
git switch -qc menu
echo "soup, dumplings" > menu.txt
git add . && git commit -qm "Add menu"
git push -q origin menu
cd ~/hut
rm -rf ~/tmp
