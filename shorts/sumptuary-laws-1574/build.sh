python3 - <<'P'
b=open('nm/shots.js').read(); i=b.index("  // ================= SHOTS ================="); open('scene.js','w').write(open('nm/head2.js').read()+open('nm/body.js').read()+b[:i]+open('nm/stage.js').read()+'\n'+b[i:]+open('nm/tail.js').read())
P
node --check scene.js
