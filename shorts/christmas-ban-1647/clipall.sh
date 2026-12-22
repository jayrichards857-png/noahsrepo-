# clipping check over the whole Short in 4 parallel parts, with baking off so set pieces are tested one by one: bash clipall.sh step min
sed -i 's#index.html?ao=0`#index.html?ao=0\&bake=0`#' clipcheck3.js; rm -f clip.*.txt; i=0
for r in "0 5.3" "5.4 13.9" "14 20.3" "20.4 25.9" "26 31" "31.1 38.9" "39 47.9"; do i=$((i+1)); (sleep $i; timeout 280 node clipcheck3.js $r $1 $2 > clip.$i.txt 2>&1) & done; wait; tail -qn1 clip.?.txt; python3 clipsum.py clip.?.txt
