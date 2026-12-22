# A folder with files but no Git, and a "server" with two branches and five commits.
git config --global --unset protocol.file.allow
git init -q work
cd work
for step in "Add starter" "Add bread" "Add soup"; do git commit -q --allow-empty -m "$step"; done
echo "leeks, potatoes" > soup.txt
git add . && git commit -qm "Write soup recipe"
git switch -qc dev
echo "apples" > cake.txt
git add . && git commit -qm "Try a cake"
git switch -q main
git config alias.st status
cd ..
git clone -q --bare work server.git
rm -rf work
mkdir recipes
cd recipes
echo "flour, water, salt" > bread.txt
echo "leeks, potatoes" > soup.txt
echo "half-written" > .soup.txt.swp
mkdir print
echo "page 1" > print/book.pdf
echo "logo" > print/logo.svg
