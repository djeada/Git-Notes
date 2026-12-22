# The same code twice: once as a monorepo, once as separate repositories.
mkdir srv
git init -q mono && cd mono
mkdir -p libs/money apps/shop apps/bank docs
echo 'round_cents() { echo $((($1 + 50) / 100)); }' > libs/money/money.sh
echo 'round_cents 1999' > apps/shop/shop.sh
echo 'round_cents 5050' > apps/bank/bank.sh
echo "# Everything" > README.md
echo "notes" > docs/guide.txt
git add . && git commit -qm "Add library and two apps"
cd ..
for part in libs/money apps/shop apps/bank; do
    name=$(basename $part)
    git init -q seed && cp mono/$part/* seed/
    git -C seed add . && git -C seed commit -qm "Add $name"
    git clone -q --bare seed srv/$name.git && rm -rf seed
done
git clone -q srv/money.git money
git clone -q srv/shop.git shop
# A larger history for the clone experiments: 30 files, 100 commits of one file each.
git init -q big && cd big
mkdir apps libs
for i in $(seq 15); do echo "app $i" > apps/$i.txt; echo "lib $i" > libs/$i.txt; done
git add . && git commit -qm "Start"
for i in $(seq 99); do
    echo "change $i" >> apps/$((i % 15 + 1)).txt
    git commit -qam "Change $i"
done
cd ..
git clone -q --bare big srv/big.git
git -C srv/big.git config uploadpack.allowFilter true
rm -rf big
cd mono
