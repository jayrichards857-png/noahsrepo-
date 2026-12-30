set -e
python3 - <<'P'
b=open('nm/shots.js').read(); i=b.index("  // ================= SHOTS ================="); open('scene.js','w').write(open('nm/head2.js').read()+open('nm/body.js').read()+open('nm/lib.js').read()+b[:i]+open('nm/stage.js').read()+'\n'+b[i:]+open('nm/tail.js').read())
P
python3 impck.py scene.js cast.js owney.js mail.js rail.js albany.js station.js deco.js inside.js ports.js rooms27.js sets.js   # every import must exist
chk=$(mktemp -d); for f in *.js; do cp "$f" "$chk/${f%.js}.mjs"; done   # check every file as a module
cd "$chk"; bad=0; for f in scene cast dance g5 g6 pac owney mail rail albany station deco inside ports rooms27 bits sets ships tambora land kit overlay blocky; do node --check $f.mjs > err.txt 2>&1 || { bad=1; echo "BAD $f"; grep -m1 Error err.txt; } & done; wait
for f in scene cast dance g5 g6 pac owney mail rail albany station deco inside ports rooms27 bits sets ships tambora land kit overlay blocky; do node --check $f.mjs 2>/dev/null || exit 1; done
