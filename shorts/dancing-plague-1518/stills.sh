#!/bin/bash
# parallel stills: ps.sh out.jpg t... (3 browsers, then one contact sheet)
out=$1; shift; T=("$@"); mkdir -p stills
for w in 0 1 2; do L=(); for ((i=w;i<${#T[@]};i+=3)); do L+=("${T[$i]}"); done; [ ${#L[@]} -gt 0 ] && PORT=$((8300+w)) node render.js stills "${L[@]}" 2>&1 | grep -v "GL Driver\|^still" & done; wait
F=(); for t in "${T[@]}"; do F+=("stills/t_$t.jpg"); done
python3 - "$out" "${F[@]}" <<'P'
import sys
from PIL import Image, ImageDraw
o,*f=sys.argv[1:]; w,h=360,640; n=len(f); c=4; r=(n+c-1)//c; S=Image.new('RGB',(w*c,h*r))
for i,p in enumerate(f):
    m=Image.open(p).convert('RGB').resize((w,h),Image.LANCZOS); ImageDraw.Draw(m).text((6,300),p[9:-4],fill='yellow'); S.paste(m,(i%c*w,i//c*h))
S.save(o,quality=90)
P
