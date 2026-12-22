# A club newsletter: main is published, summer is being written, and four kinds of change wait.
git init -q news
cd news
printf 'Dear members,\n\nthe hut opens in Mai.\n' > letter.txt
printf '1 June: boat trip\n' > events.txt
echo "preview.html" > .gitignore
git add . && git commit -qm "Spring issue"
git switch -qc summer
printf 'Dear members,\n\nsummer is here.\n' > letter.txt
git commit -qam "Start summer issue"
printf 'Dear friends,\n\nsummer is here.\n' > letter.txt
git add letter.txt
printf '1 June: boat trip\n9 July: night walk\n' > events.txt
echo "the lake at dawn" > captions.txt
echo "<html>" > preview.html
