# Frame-to-frame difference scan: flags sudden jumps (pops, teleports, flicker) that are not at shot changes.
import numpy as np, glob, sys
from PIL import Image
files = sorted(glob.glob('frames/*.jpg')); print(len(files), 'frames')
CUTS = [2.55, 4.05, 4.95, 6.4, 7.9, 10.6, 12.9, 15.3, 17.45, 19.25, 21.1, 22.95, 25.1, 27.3, 29.6, 31.6, 34.1, 38.9, 42.9, 44.95, 47.7, 51.85]   # shot changes
prev = None; d = []
for f in files:
    a = np.asarray(Image.open(f).convert('L').resize((135, 240)), dtype=np.float32)
    d.append(np.abs(a - prev).mean() if prev is not None else 0); prev = a
d = np.array(d); med = np.median(d[1:])
print(f'median diff {med:.2f}, p99 {np.percentile(d, 99):.2f}')
for i in [i for i in np.argsort(d)[::-1] ][:32]:
    t = i / 30; near = min(abs(t - c) for c in CUTS)
    print(f'frame {i+1:5d}  t={t:6.2f}  diff {d[i]:6.2f}  {"(shot change)" if near < 0.4 else "<-- check"}')
