# A small program with a release and some files that customers should not get.
git init -q till
cd till
mkdir src notes
echo 'echo "total: $(($1 * $2))"' > src/till.sh
echo "# Till" > README.md
echo "call the bank on Friday" > notes/private.txt
git add . && git commit -qm "Add till"
echo "Usage: sh src/till.sh PRICE COUNT" >> README.md
git commit -qam "Explain usage"
git tag -a v1.0 -m "First release"
echo 'echo "thank you"' >> src/till.sh
git commit -qam "Print thanks"
git switch -qc euro
echo 'echo "all prices in euro"' >> src/till.sh
git commit -qam "Print currency"
git switch -q main
