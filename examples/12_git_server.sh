# Ada's local project, not published yet, and a folder for the server's repositories.
git init -q site
cd site
echo "<h1>Bakery</h1>" > index.html
git add . && git commit -qm "Add front page"
mkdir -p ~/srv
