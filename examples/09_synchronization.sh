# Ada's repository, published to a bare repository that plays the server.
git init -q --bare server.git
git init -q start && cd start
echo "flour, water, salt" > bread.txt
git add . && git commit -qm "Add bread"
echo "yeast" >> bread.txt
git commit -qam "Add yeast"
git remote add origin ~/server.git
git push -q origin main
cd .. && rm -rf start

# Ben is a second clone with another name in its configuration.
git clone -q server.git ben
git -C ben config user.name "Ben"
git -C ben config user.email "ben@example.com"
