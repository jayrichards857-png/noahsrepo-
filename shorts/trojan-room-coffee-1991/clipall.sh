# clipping check over the whole Short in 4 parallel parts, with baking off so set pieces are tested one by one: bash clipall.sh step min
sed -i 's#index.html?ao=0`#index.html?ao=0\&bake=0`#' clipcheck3.js; rm -f clip.*.txt; i=0
for r in "0.1 10.7" "10.8 21.2" "21.3 31.9" "32.1 41.6"; do i=$((i+1)); (sleep $i; timeout 560 node clipcheck3.js $r $1 $2 > clip.$i.txt 2>&1) & done; wait; tail -qn1 clip.?.txt; python3 clipsum.py clip.?.txt
