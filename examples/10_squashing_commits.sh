# A bill calculator. The branch vat adds the tax in four untidy commits.
git init -q bill
cd bill
echo 'net=100' > bill.sh
git add . && git commit -qm "Add net price"
echo "usage: bash bill.sh" > README
git add . && git commit -qm "Add README"
git switch -qc vat
echo 'vat=$((net * 19 / 10))' >> bill.sh
echo 'echo "VAT $vat"' >> bill.sh
git commit -qam "Add VAT"
echo 'echo "toatl $((net + vat))"' >> bill.sh
git commit -qam "wip"
sed -i 's/toatl/total/' bill.sh
git commit -qam "typo"
sed -i 's/ 10))/ 100))/' bill.sh
git commit -qam "fix, really"
