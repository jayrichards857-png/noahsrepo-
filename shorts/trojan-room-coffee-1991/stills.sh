# renders the given times on 3 pages at once, then a contact sheet: bash stills.sh out.jpg t...
o=$1; shift; rm -f _l.*; i=0; for t in "$@"; do echo $t >> _l.$((i%3)); i=$((i+1)); done
for k in 0 1 2; do [ -f _l.$k ] && (sleep $k; AO=0 PORT=$((8171+k)) node render.js stills $(cat _l.$k) 2>&1 | grep -v "GL Driver\|^still") & done; wait
python3 sheet.py $o $(for t in "$@"; do echo stills/t_$t.jpg; done)
