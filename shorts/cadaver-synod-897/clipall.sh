# clipping check over the whole Short in 4 parallel parts, with baking off so set pieces are tested one by one: bash clipall.sh step min
sed -i 's#index.html?ao=0`#index.html?ao=0\&bake=0`#' clipcheck3.js; rm -f clip.*.txt; i=0
for r in "0 10.3" "10.4 20.7" "20.8 32.3" "32.4 43.5"; do i=$((i+1)); (sleep $i; timeout 280 node clipcheck3.js $r $1 $2 > clip.$i.txt 2>&1) & done; wait; tail -qn1 clip.?.txt; python3 clipsum.py clip.?.txt
