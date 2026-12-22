# Four commits of a recipe collection, pushed to a "server", which is a second directory.
git init -q recipes
cd recipes
echo "500 g flour, 10 g salt, 330 ml water" > bread.txt
echo "3 leeks, 4 potatoes, 1 l stock, 5 g salt" > soup.txt
echo "flour, salt, leeks, potatoes" > shopping.txt
git add . && git commit -qm "Add bread, soup and shopping list"
echo "7 g yeast" >> bread.txt
git commit -qam "Add yeast to bread"
echo "3 leeks, 4 potatoes, 1 l stock, 15 g salt" > soup.txt
git commit -qam "Salt the soup for a dinner with 12 guests"
echo "yeast" >> shopping.txt
git commit -qam "Buy yeast"
git clone -q --bare . ~/server.git
git remote add origin ~/server.git
