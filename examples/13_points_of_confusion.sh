# One folder per experiment, so that they do not disturb each other.
start() { cd ~ && git init -q "$1" && cd "$1"; }

start shop
echo "19" > rate.txt
echo 'awk -v r="$(cat rate.txt)" "BEGIN { printf \"total %.2f\n\", 10 * (1 + r / 100) }"' > total.sh
git add . && git commit -qm "Add rate in percent"
git switch -qc receipt
echo 'awk -v r="$(cat rate.txt)" "BEGIN { printf \"VAT %.2f\n\", 10 * r / 100 }"' > receipt.sh
git add . && git commit -qm "Add receipt"
git switch -q main
echo "0.19" > rate.txt
sed -i 's|r / 100|r|' total.sh
git commit -qam "Store rate as a fraction"

start salt
echo "salt: 5 g" > soup.txt
git add . && git commit -qm "Add soup"
git switch -qc topic
echo "salt: 3 g" > soup.txt
git commit -qam "Less salt"
git switch -q main
echo "salt: 8 g" > soup.txt
git commit -qam "More salt"
git switch -q topic

start undo
for name in bread soup cake; do
    echo "$name" > $name.txt
    git add . && git commit -qm "Add $name"
done

git clone -q --bare . ~/server.git
git clone -q ~/server.git ~/bob
git clone -q ~/server.git ~/mine
git -C ~/bob config user.name Bob

start recipes
echo "flour, water, salt" > bread.txt
git add . && git commit -qm "Add bread"
echo "leeks" > soup.txt
git add . && git commit -qm "Add soup"
