# A small recipe collection with three commits on main and one on a side branch.
git init -q recipes
cd recipes
echo "flour, water, salt" > bread.txt
git add . && git commit -qm "Add bread"
echo "yeast" >> bread.txt
git commit -qam "Add yeast to bread"
git switch -qc soup
echo "leeks, potatoes" > soup.txt
git add . && git commit -qm "Add soup"
git switch -q main
echo "bake 40 min" >> bread.txt
git commit -qam "Add baking time"
