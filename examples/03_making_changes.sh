# A clean repository with two recipes and two commits.
git init -q recipes
cd recipes
printf '%s\n' "Leek soup" "" "3 leeks" "4 potatoes" "5 g salt" "" "Cut the leeks." "Peel the potatoes." "Cover with water." "Boil for 20 min." "Blend it." "" "Serve with bread." > soup.txt
git add . && git commit -qm "Add soup"
echo "flour, water, salt" > bread.txt
git add . && git commit -qm "Add bread"
