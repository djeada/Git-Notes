# A shop's checkout script, released once as v1.0.
git init -q shop
cd shop
cat > total.sh <<'S'
#!/bin/sh
# usage: total.sh PRICE COUNT
total=$(($1 * $2))
echo "total: $total"
S
git add . && git commit -qm "Compute total"
git tag -a v1.0 -m "Release 1.0"
