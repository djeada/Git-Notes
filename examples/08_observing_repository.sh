# A price list and a small script, written by Ada and Bob. One of Bob's commits after
# the tag v1.0 contains a wrong VAT rate.
git init -q shop
cd shop
as() { git config user.name "$1"; git config user.email "$2@example.com"; }
cat > total.sh <<'END'
#!/bin/sh
# Add up "name price" lines and add VAT.
awk '
{ sum += $2 }
END {
vat = 1.19
printf "%.2f\n", sum * vat
}
'
END
chmod +x total.sh
printf 'tea 4.00\ncoffee 6.50\n' > prices.txt
git add . && git commit -qm "Add price list and total"
git tag v1.0
i=0
for item in milk sugar rice beans pasta flour salt pepper honey jam butter eggs \
    cheese bread apples pears plums lemons carrots onions leeks beets cocoa oats \
    nuts dates figs peas corn lentils basil thyme mint sage dill cumin; do
    i=$((i + 1))
    if [ $((i % 3)) = 0 ]; then as Bob bob; else as Ada ada; fi
    echo "$item $((i % 7 + 1)).50" >> prices.txt
    git commit -qam "Add $item"
    if [ $i = 13 ]; then
        as Bob bob
        sed -i '/^#/!s/^\([{}E]\)/  \1/; s/^vat = 1.19/    vat = 1.9/; s/^printf/    printf/' total.sh
        git commit -qam "Indent total.sh"
    fi
    if [ $i = 25 ]; then
        as Ada ada
        sed -i 's/"name price" lines/lines of the price list/' total.sh
        git commit -qam "Explain the input of total.sh"
    fi
done
as Ada ada
git switch -qc discount v1.0
echo "gift-card -10.00" > discounts.txt
git add . && git commit -qm "Add discounts"
echo "loyalty -2.00" >> discounts.txt
git commit -qam "Add loyalty discount"
git switch -q main
git clone -q --bare . ~/server.git
