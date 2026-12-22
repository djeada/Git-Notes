# Ada and Ben plan a trip. A second repository, tool, has a password in its history.
git init -q --bare server.git
git clone -q ~/server.git trip
cd trip
echo "train 8:05" > plan.txt
git add . && git commit -qm "Book train"
echo "hut for 4" >> plan.txt
git commit -qam "Book hut"
echo "map, lamp" > pack.txt
git add . && git commit -qm "Add packing list"
git push -q origin main
git clone -q ~/server.git ~/ben
git -C ~/ben config user.name Ben
git -C ~/ben config user.email ben@example.com
git init -q ~/tool
cd ~/tool
echo "v1" > tool.sh && git add . && git commit -qm "A: first version"
echo "v2" > tool.sh && git commit -qam "B: second version"
echo "v3" > tool.sh && echo "password=swordfish" > key.txt
git add . && git commit -qm "C: connect to database"
echo "v4" > tool.sh && git commit -qam "D: fourth version"
git rm -q key.txt && git commit -qm "E: remove password"
cd ~/trip
