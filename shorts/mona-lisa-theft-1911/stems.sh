cat lib_head.py instr_extra.py body_lib.py body_main.py > mix.py
python3 - <<'P'
s=open('mix.py').read(); a="pk = np.abs(mix).max()"; assert s.count(a)==1
open('_stem.py','w').write(s.replace(a,"np.save('stems.npy', np.stack([voice*0.95, (music*music_g*(1-0.38*duckv)).mean(0), (fx.y*(1-0.42*duckv)).mean(0), (amb*(1-0.25*duckv)).mean(0)]))\n"+a))
P
python3 _stem.py; python3 levels.py
